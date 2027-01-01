"""Advisory counts must use the same sources and never hide analyzer failures."""

import importlib.util
import json
from pathlib import Path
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


def test_committed_snapshot_excludes_working_changes(tmp_path):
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
                "core.hooksPath=/dev/null",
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
    revision = git("rev-parse", "HEAD")
    source.write_bytes(b"value = 2\n")
    git("commit", "-qam", "Later change")
    config.write_bytes(b"broken")
    (package / "untracked.py").write_bytes(b"value = 3\n")
    target = tmp_path / "snapshot"
    metadata, paths = health.snapshot(repo, revision, target)
    assert metadata == {
        "revision": revision,
        "source_tree": git("rev-parse", revision + ":src/attune_harness"),
    }
    assert paths == ["src/attune_harness/a.py"]
    assert (target / paths[0]).read_bytes() == b"# first line\nvalue = 1\n"
    assert (target / "pyproject.toml").read_bytes() == b"[tool.ruff]\n"
    with pytest.raises(FileExistsError):
        health.snapshot(repo, "HEAD", target)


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
