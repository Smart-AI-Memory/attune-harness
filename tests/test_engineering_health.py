"""Advisory counts must use the same sources and never hide analyzer failures."""

import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

script = Path(__file__).resolve().parents[1] / "scripts" / "engineering_health.py"
spec = importlib.util.spec_from_file_location("engineering_health", script)
health = importlib.util.module_from_spec(spec)
spec.loader.exec_module(health)


def test_counts_statements_once_and_separates_eager_and_deferred_edges():
    report = health.analyze(
        {
            "__init__": "_secret = 1",
            "a": """\
from . import b, _secret
from .b import _one, _two
if False:
    import attune_harness.b

def outer():
    async def inner():
        import os
        from attune_harness.b import name
        fields({}, ())
        other.fields()
""",
            "b": "def lazy():\n    from . import a",
        }
    )
    assert report["files"] == 3
    assert report["function_imports"] == 3
    assert report["internal_function_imports"] == 2
    assert report["private_names"] == 3
    assert report["relative_private_names"] == 3
    assert report["fields_calls"] == 1
    assert report["all_imports"]["edges"] == 3
    assert report["all_imports"]["cyclic_groups"] == [["a", "b"]]
    assert report["outside_functions"]["edges"] == 2
    assert report["outside_functions"]["cyclic_groups"] == []


def test_package_resolution_cycles_and_duplicate_edges():
    report = health.analyze(
        {
            "__init__": "",
            "review_contract": "from . import sub",
            "sub.__init__": "from . import item",
            "sub.item": "from .. import review_contract\nimport attune_harness.review_contract",
            "a": "if False:\n    from . import b\nfrom . import a",
            "b": "from attune_harness import a, review_contract",
        }
    )
    expected = {
        "cyclic_groups": [["review_contract", "sub.__init__", "sub.item"], ["a", "b"]],
        "edges": 6,
        "review_contract_consumers": 2,
    }
    assert report["all_imports"] == report["outside_functions"] == expected


def test_import_from_named_package_points_to_package_even_if_child_exists():
    report = health.analyze(
        {
            "x.__init__": "from .. import a",
            "x.y": "",
            "a": "from .x import y\nfrom attune_harness.x import y",
        }
    )
    assert report["all_imports"]["cyclic_groups"] == [["a", "x.__init__"]]
    assert report["all_imports"]["edges"] == 2


def test_private_child_module_is_not_an_imported_private_symbol():
    report = health.analyze(
        {
            "__init__": "",
            "p.__init__": "from .. import a",
            "p._helper": "",
            "a": "from .p import _helper\nfrom attune_harness.p import _helper",
        }
    )
    assert report["all_imports"]["cyclic_groups"] == [["a", "p.__init__"]]
    assert report["private_names"] == report["relative_private_names"] == 0


def test_duplicate_module_name_is_incomplete():
    with pytest.raises(ValueError, match="Duplicate module"):
        health.analyze({"x": "", "x.__init__": ""})


def test_blank_version_is_incomplete(tmp_path, monkeypatch):
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **kw: b"\n")
    with pytest.raises(ValueError, match="Missing Ruff version"):
        health.versions(tmp_path)


def test_unresolved_internal_dependency_is_incomplete():
    with pytest.raises(ValueError, match="Unresolved internal import"):
        health.analyze({"one": "from .missing import thing"})


@pytest.fixture
def checkout(tmp_path):
    repo = tmp_path / "checkout"
    package = repo / health.PACKAGE
    package.mkdir(parents=True)
    source = package / "a.py"
    source.write_bytes(b"# first line\nvalue = 1\n")
    config = repo / "pyproject.toml"
    config.write_bytes(b"[tool.ruff]\n")

    def git(*args):
        return (
            health.git(
                repo,
                "-c",
                "core.autocrlf=false",
                "-c",
                f"core.hooksPath={tmp_path / 'empty-hooks'}",
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=test@example.invalid",
                "-c",
                "commit.gpgsign=false",
                *args,
            )
            .decode()
            .strip()
        )

    git("init", "-q")
    git("add", ".")
    git("commit", "-qm", "Reference")
    return repo, git


def test_committed_snapshot_excludes_working_changes(checkout, tmp_path):
    repo, git = checkout
    package = repo / health.PACKAGE
    revision = git("rev-parse", "HEAD")
    (package / "a.py").write_bytes(b"value = 2\n")
    git("commit", "-qam", "Later change")
    (repo / "pyproject.toml").write_bytes(b"broken")
    (package / "untracked.py").write_bytes(b"value = 3\n")
    target = tmp_path / "snapshot"
    metadata, paths = health.snapshot(repo, revision, target)
    assert metadata == {
        "revision": revision,
        "source_tree": git("rev-parse", revision + ":src/attune_harness"),
        "package": "src/attune_harness",
        "config_path": "pyproject.toml",
        "config_blob": git("rev-parse", revision + ":pyproject.toml"),
    }
    assert paths == ["src/attune_harness/a.py"]
    assert (target / paths[0]).read_bytes() == b"# first line\nvalue = 1\n"
    assert (target / "pyproject.toml").read_bytes() == b"[tool.ruff]\n"
    with pytest.raises(FileExistsError):
        health.snapshot(repo, "HEAD", target)


@pytest.mark.parametrize("name", ["pyproject.toml", "src/attune_harness/a.py"])
def test_symlink_blob_is_never_analyzed_as_file_contents(checkout, tmp_path, name):
    repo, git = checkout
    # Use a real Git symlink entry without requiring OS symlink privileges.
    oid = git("rev-parse", "HEAD:" + name)
    git("update-index", "--cacheinfo", f"120000,{oid},{name}")
    git("commit", "-qm", "Link")
    with pytest.raises(ValueError, match="regular file"):
        health.snapshot(repo, "HEAD", tmp_path / "snapshot")


@pytest.mark.parametrize(
    "name", ["ruff.toml", "src/.ruff.toml", "src/attune_harness/ruff.toml"]
)
def test_standalone_ruff_config_is_never_silently_ignored(checkout, tmp_path, name):
    repo, git = checkout
    (repo / name).write_bytes(b"line-length = 90\n")
    git("add", name)
    git("commit", "-qm", "Additional Ruff configuration")
    with pytest.raises(ValueError, match="configuration"):
        health.snapshot(repo, "HEAD", tmp_path / "snapshot")


@pytest.mark.parametrize("setting", ["force-exclude = true", 'extend = "other.toml"'])
def test_unsupported_source_selection_or_config_refuses_measurement(
    checkout, tmp_path, setting
):
    repo, git = checkout
    (repo / "pyproject.toml").write_text(
        "[tool.ruff]\n" + setting + "\n", encoding="utf-8"
    )
    git("commit", "-qam", "Change Ruff scope")
    with pytest.raises(ValueError, match="configuration"):
        health.snapshot(repo, "HEAD", tmp_path / "snapshot")


@pytest.mark.parametrize("selection", [[], ["other.py"], ["a.py", "other.py"]])
def test_mismatched_ruff_selection_stops_before_reporting(
    checkout, monkeypatch, selection
):
    repo, _ = checkout
    original = subprocess.check_output

    def output(command, *, cwd):
        if command[0] == "git":
            return original(command, cwd=cwd)
        if command == ["ruff", "--version"]:
            return b"ruff 0.14.4"
        assert "--show-files" in command and command[-1] == health.PACKAGE
        return "".join(
            f"{cwd / health.PACKAGE / path}\n" for path in selection
        ).encode()

    monkeypatch.setattr(subprocess, "check_output", output)
    monkeypatch.setattr(health, "lint", lambda *a, **kw: pytest.fail("partial scope"))
    with pytest.raises(ValueError, match="Ruff file selection"):
        health.measure(repo, "HEAD")


@pytest.mark.skipif(shutil.which("ruff") is None, reason="Local report requires Ruff")
@pytest.mark.parametrize("setting", ["exclude", "extend-exclude"])
def test_ruff_exclusions_cannot_hide_scope_drift(checkout, setting):
    repo, git = checkout
    package = repo / health.PACKAGE
    (package / "ignored.py").write_bytes(b"import os\n")
    config = repo / "pyproject.toml"
    config.write_text(f'[tool.ruff]\n{setting} = ["ignored.py"]\n', encoding="utf-8")
    git("add", ".")
    git("commit", "-qm", "Exclude one package source")
    with pytest.raises(ValueError, match="Ruff file selection"):
        health.measure(repo, "HEAD")

    config.write_text(f'[tool.ruff]\n{setting} = ["other.py"]\n', encoding="utf-8")
    git("commit", "-qam", "Exclude only unrelated files")
    report = health.measure(repo, "HEAD")
    assert report["source"]["files"] == 2
    assert (
        report["configured"]["by_rule"] == report["advisory"]["by_rule"] == {"F401": 1}
    )


def test_lint_findings_are_advisory_and_paths_are_relative(tmp_path, monkeypatch):
    def run(command, *, cwd, stdout):
        assert "--no-fix" in command
        assert command[-1] == "a.py"
        if "--select" not in command:
            return subprocess.CompletedProcess(command, 0, b"[]")
        issue = {
            "filename": str(cwd / "a.py"),
            "location": {"row": 7},
            "code": "C901",
            "message": "`read` is too complex (13 > 10)",
        }
        return subprocess.CompletedProcess(
            command, 1, json.dumps([issue, {"code": "F401"}])
        )

    monkeypatch.setattr(subprocess, "run", run)
    assert health.lint(tmp_path, ["a.py"])["total"] == 0
    assert health.lint(tmp_path, ["a.py"], expanded=True) == {
        "total": 2,
        "by_rule": {"C901": 1, "F401": 1},
        "complexity": {"a.py:7:read": 13},
    }


@pytest.mark.parametrize(
    "code,output",
    [
        (2, "[]"),
        (1, "[]"),
        (0, ""),
        (0, "{}"),
        (1, '[{"code":"E902","message":"read failed"}]'),
    ],
)
def test_ruff_failure_cannot_look_clean(code, output, tmp_path, monkeypatch):
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *a, **kw: subprocess.CompletedProcess([], code, output),
    )
    with pytest.raises(ValueError):
        health.lint(tmp_path, ["a.py"])


def test_missing_analyzer_exits_without_partial_output(monkeypatch, capsys):
    def missing(*args):
        raise FileNotFoundError("ruff")

    monkeypatch.setattr(health, "git", lambda *args: b".")
    monkeypatch.setattr(health, "measure", missing)
    monkeypatch.setattr(sys, "argv", ["engineering_health.py"])
    assert health.main() == 2
    captured = capsys.readouterr()
    assert (
        not captured.out
        and "Measurement incomplete" in captured.err
        and "ruff" in captured.err
    )
