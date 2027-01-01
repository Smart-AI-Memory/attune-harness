"""# qualify: platform — captured-change tasks use real disposable repositories."""

import json
import subprocess
import sys

import pytest

from attune_harness import test_change
from attune_harness.cli import main
from attune_harness.review_store import PersistenceError, RunStore, read_record
from attune_harness.task_contract import read_task
from attune_harness.task_policies import control_task, execute_task, inspect_task


def put(root, path, text):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)
    return target


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    put(root, ".gitignore", "__pycache__/\n.pytest_cache/\n")
    put(root, "src/demo/logic.py", "def answer():\n    return 42\n")
    put(
        root,
        "tests/test_logic.py",
        "from demo.logic import answer\ndef test_answer():\n    assert answer() == 42\n",
    )
    subprocess.run(["git", "-C", str(root), "add", "."], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "-c",
            "core.hooksPath=/dev/null",
            "commit",
            "-qm",
            "fixture",
        ],
        check=True,
    )
    put(
        root,
        "src/demo/logic.py",
        "# working-tree change\ndef answer():\n    return 42\n",
    )
    return root


def create(project, tmp_path, **kwargs):
    directory = tmp_path / "task"
    task = test_change.create_test_task(
        project,
        directory,
        scope=["src/demo/logic.py"],
        interpreter=sys.executable,
        **kwargs,
    )
    return directory, task


def test_status_distinguishes_wrong_directory_from_bad_profile(project, tmp_path, capsys):
    directory, task = create(project, tmp_path)
    record = directory / "record.json"
    original = record.read_bytes()
    moved = directory.rename(tmp_path / "moved")
    assert main(["status", str(moved)]) == 2
    result = json.loads(capsys.readouterr().out)
    assert result["error"]["type"] == "ValueError"
    assert "original task directory" in result["next_action"]
    assert str(directory) not in json.dumps(result)
    assert (moved / "record.json").read_bytes() == original
    moved.rename(directory)
    assert main(["status", str(directory)]) == 0
    assert json.loads(capsys.readouterr().out)["checkpoint_digest"] == task["checkpoint_digest"]

    task["recovery"]["profile"]["kind"] = "invalid"
    store = RunStore(directory, existing=True)
    with store.lease():
        store.save(task)
    assert main(["status", str(directory)]) == 2
    assert "original task directory" not in json.loads(capsys.readouterr().out)["next_action"]
    record.rename(directory / "held")
    assert main(["status", str(directory)]) == 2
    assert "record.json" in json.loads(capsys.readouterr().out)["next_action"]


def accept(project, tmp_path, **kwargs):
    directory, task = create(project, tmp_path, **kwargs)
    test_change.accept_test_task(directory, task["checkpoint_digest"])
    return directory


def outcome(task):
    return task["presentation"]["current_result"]["outcome"]


def test_complete_preview_accept_status_resume_and_dirty_preservation(
    project, tmp_path
):
    put(project, "unrelated.txt", "valuable dirty work")
    directory, preview = create(project, tmp_path)
    shown = test_change.present_test_task(preview)
    assert outcome(shown) == "draft"
    assert "broader" in shown["presentation"]["markdown"]
    assert not (directory / "inputs").exists()
    assert (
        preview["request"]["selection"]["associations"]["tests/test_logic.py"]
        == "import relationship"
    )
    test_change.accept_test_task(directory, preview["checkpoint_digest"])
    result = execute_task(directory)
    assert outcome(result) == "passed"
    assert result["execution"]["result"]["pytest"]["passed"] == 1
    assert len(result["execution"]["events"]) == 1
    assert (project / "unrelated.txt").read_text() == "valuable dirty work"
    before = (directory / "record.json").read_bytes()
    assert outcome(inspect_task(directory)) == "passed"
    assert outcome(execute_task(directory)) == "passed"
    assert (directory / "record.json").read_bytes() == before
    assert not (project / "__pycache__").exists()


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ("def test_failure():\n    assert False\n", "failed"),
        (
            'import pytest\ndef test_skip():\n    pytest.skip("not executed")\n',
            "no_tests",
        ),
        (
            'import pytest\n@pytest.mark.skip(reason="not executed")\ndef test_skip():\n    assert False\n',
            "no_tests",
        ),
        ("import missing_dependency_for_fixture\n", "blocked"),
        (
            'import pytest\n@pytest.fixture\ndef broken():\n    raise RuntimeError("setup")\ndef test_setup(broken):\n    pass\n',
            "blocked",
        ),
        ("def unrelated_function():\n    return 1\n", "no_tests"),
    ],
)
def test_real_pytest_outcomes(project, tmp_path, body, expected):
    put(project, "tests/test_logic.py", body)
    directory = accept(project, tmp_path)
    result = execute_task(directory)
    assert result["status"] == "completed"
    assert outcome(result) == expected
    assert result["presentation"]["next_action"]


def test_collection_only_is_not_passed_execution(project, tmp_path):
    directory = accept(project, tmp_path, pytest_args=["--collect-only", "-q"])
    result = execute_task(directory)
    assert outcome(result) == "blocked"
    assert result["execution"]["result"]["process"]["returncode"] == 0
    assert result["execution"]["result"]["pytest"]["calls"] == 0


@pytest.mark.parametrize(
    ("targets", "selected"),
    [
        (None, ["test_root.py", "tests/test_logic.py"]),
        (["test_root.py"], ["test_root.py"]),
        (["tests"], ["tests/test_logic.py"]),
    ],
)
def test_repository_root_discovery(project, tmp_path, targets, selected):
    put(project, "test_root.py", "def test_root(): assert True")
    _, preview = create(project, tmp_path, test_root=".", tests=targets)
    assert preview["request"]["selection"]["selected"] == selected


def test_empty_selection_cannot_discover_unrelated_tests(project, tmp_path):
    (project / "tests/test_logic.py").unlink()
    put(
        project,
        "elsewhere/test_surprise.py",
        "def test_surprise():\n    assert False\n",
    )
    directory = accept(project, tmp_path)
    result = execute_task(directory)
    assert outcome(result) == "no_tests"
    assert result["execution"]["result"]["pytest"]["collected"] == []


def test_scope_associations_indirect_consumers_ambiguous_names_and_config(
    project, tmp_path
):
    put(project, "src/demo/caller.py", "from demo.logic import answer\n")
    put(project, "src/other/logic.py", "def answer():\n    return 9\n")
    put(
        project,
        "tests/test_caller.py",
        "from demo.caller import answer\ndef test_it():\n    assert answer() == 42\n",
    )
    put(project, "tests/other/test_logic.py", "def test_other():\n    assert True\n")
    put(project, "pytest.ini", "[pytest]\n")
    _, task = create(project, tmp_path)
    selected = task["request"]["selection"]
    assert selected["mode"] == "broader_fallback"
    assert len(selected["selected"]) == 3
    assert selected["associations"]["tests/test_caller.py"] == "import relationship"
    second = test_change.create_test_task(
        project,
        tmp_path / "config-task",
        scope=["pytest.ini"],
        interpreter=sys.executable,
    )
    assert second["request"]["selection"]["selected"] == selected["selected"]


def test_explicit_narrowing_discloses_excluded_checks(project, tmp_path):
    put(project, "tests/test_other.py", "def test_other():\n    assert True\n")
    _, task = create(project, tmp_path, tests=["tests/test_logic.py"])
    assert task["request"]["selection"]["excluded"] == ["tests/test_other.py"]
    assert task["request"]["selection"]["mode"] == "explicit"


def test_explicit_test_directory_includes_support_files_without_selecting_them(
    project, tmp_path
):
    put(project, "tests/conftest.py", "# fixture support\n")
    put(project, "tests/__init__.py", "")
    put(project, "tests/data.json", "{}")
    _, task = create(project, tmp_path, tests=["tests"])
    assert task["request"]["selection"]["selected"] == ["tests/test_logic.py"]
    with pytest.raises(ValueError, match="candidate"):
        test_change.create_test_task(
            project,
            tmp_path / "bad",
            scope=["src"],
            tests=["tests/conftest.py"],
            interpreter=sys.executable,
        )


@pytest.mark.parametrize(
    "path", ["src/demo/logic.py", "tests/test_logic.py", "pytest.ini"]
)
def test_stale_input_cannot_be_accepted(project, tmp_path, path):
    directory, task = create(project, tmp_path)
    put(project, path, "# new input\n")
    with pytest.raises(ValueError, match="Stale"):
        test_change.accept_test_task(directory, task["checkpoint_digest"])
    assert not (directory / "inputs").exists()


def test_stale_result_and_missing_output_are_visible_without_dispatch(
    project, tmp_path
):
    directory = accept(project, tmp_path)
    assert outcome(execute_task(directory)) == "passed"
    (directory / "stdout.txt").unlink()
    assert outcome(inspect_task(directory)) == "blocked"
    assert read_record(directory)["execution"]["result"]["outcome"] == "passed"
    with pytest.raises(ValueError):
        execute_task(directory)


def test_source_changes_after_execution_invalidate_reuse(project, tmp_path):
    directory = accept(project, tmp_path)
    execute_task(directory)
    put(project, "src/demo/logic.py", "changed = True\n")
    assert outcome(inspect_task(directory)) == "blocked"
    with pytest.raises(ValueError, match="Stale"):
        execute_task(directory)


@pytest.mark.parametrize("damage", ["foreign", "count", "origin", "malformed"])
def test_inconsistent_worker_evidence_never_passes(
    project, tmp_path, monkeypatch, damage
):
    from attune_harness import test_execution

    directory = accept(project, tmp_path)
    invoke = test_execution.process.invoke

    def alter(*args, **kwargs):
        result = invoke(*args, **kwargs)
        output = directory / "pytest.json"
        data = json.loads(output.read_text())
        if damage == "foreign":
            data["token"] = "another request"
        elif damage == "count":
            data["calls"] = -1
        elif damage == "origin":
            data["module_origins"]["demo.logic"] = "/installed/old/logic.py"
        output.write_text("{" if damage == "malformed" else json.dumps(data))
        return result

    monkeypatch.setattr(test_execution.process, "invoke", alter)
    result = execute_task(directory)
    assert result["execution"]["result"]["process"]["returncode"] == 0
    assert outcome(result) == "blocked"


def test_saved_artifact_and_worker_changes_invalidate_success(
    project, tmp_path, monkeypatch
):
    directory = accept(project, tmp_path)
    execute_task(directory)
    (directory / "stdout.txt").write_text("forged output")
    assert outcome(inspect_task(directory)) == "blocked"
    worker = put(tmp_path, "different_worker.py", "# replaced observer\n")
    monkeypatch.setattr(test_change, "WORKER", worker)
    with pytest.raises(ValueError, match="observer identity"):
        execute_task(directory)


def test_test_writes_stay_in_copy_and_cannot_manufacture_pass(project, tmp_path):
    put(
        project,
        "tests/test_logic.py",
        'from pathlib import Path\ndef test_write():\n    Path("src/demo/logic.py").write_text("changed = True")\n',
    )
    original = (project / "src/demo/logic.py").read_bytes()
    directory = accept(project, tmp_path)
    assert outcome(execute_task(directory)) == "blocked"
    assert (project / "src/demo/logic.py").read_bytes() == original


def test_full_output_beyond_old_limit_and_overflow(project, tmp_path):
    put(
        project,
        "tests/test_logic.py",
        'def test_output():\n    print("x" * 18000 + "END_MARKER")\n',
    )
    directory = accept(project, tmp_path, pytest_args=["-q", "-s"])
    result = execute_task(directory)
    assert outcome(result) == "passed"
    assert "END_MARKER" in (directory / "stdout.txt").read_text()
    assert (directory / "stdout.txt").stat().st_size > 10240
    task = test_change.create_test_task(
        project,
        tmp_path / "limited",
        scope=["src/demo/logic.py"],
        interpreter=sys.executable,
        pytest_args=["-q", "-s"],
        max_output_bytes=1024,
    )
    test_change.accept_test_task(tmp_path / "limited", task["checkpoint_digest"])
    limited = execute_task(tmp_path / "limited")
    assert outcome(limited) == "blocked"
    assert limited["execution"]["result"]["output_complete"] is False


def test_timeout_is_retained_and_never_repeated(project, tmp_path):
    put(
        project,
        "tests/test_logic.py",
        "import time\ndef test_wait():\n    time.sleep(30)\n",
    )
    directory = accept(project, tmp_path, timeout=0.15)
    assert outcome(execute_task(directory)) == "interrupted"
    before = (directory / "record.json").read_bytes()
    assert outcome(execute_task(directory)) == "interrupted"
    assert (directory / "record.json").read_bytes() == before


def test_pause_resume_reuses_completed_operation(project, tmp_path):
    marker = tmp_path / "count.txt"
    put(
        project,
        "tests/test_logic.py",
        f'from pathlib import Path\ndef test_count():\n    p=Path({str(marker)!r})\n    p.write_text(p.read_text()+"x" if p.exists() else "x")\n',
    )
    directory = accept(project, tmp_path)
    paused = execute_task(directory, max_operations=1)
    assert outcome(paused) == "paused"
    shown = paused["presentation"]
    assert shown["current_result"]["pytest"]["passed"] == 1
    assert "pytest.json" in shown["markdown"]
    assert "resume TASK_DIR" in shown["next_action"]
    assert marker.read_text() == "x"
    assert outcome(execute_task(directory)) == "passed"
    assert marker.read_text() == "x"


def test_crash_after_dispatch_never_uses_read_only_retry(
    project, tmp_path, monkeypatch
):
    from attune_harness import test_execution

    directory = accept(project, tmp_path)

    def crash(*args, **kwargs):
        raise RuntimeError("host crashed after durable dispatch")

    monkeypatch.setattr(test_execution.process, "invoke", crash)
    with pytest.raises(RuntimeError):
        execute_task(directory)
    task = read_task(directory)
    assert task["execution"]["events"][0]["phase"] == "dispatching"
    displayed = test_change.present_test_task(task)
    assert displayed["status"] == "running"
    assert outcome(displayed) == "interrupted"
    assert displayed["presentation"]["definition"]["summary"].startswith(
        "Execution state unconfirmed:"
    )
    assert outcome(execute_task(directory)) == "interrupted"
    with pytest.raises(ValueError, match="may have effects"):
        control_task(directory, "reconcile", retry_read_only=True)
    cancelled = control_task(directory, "cancel", reason="inspect before new task")
    assert cancelled["status"] == "cancelled"
    assert "effects remain unresolved" in cancelled["presentation"]["markdown"]


def test_failed_dispatch_persistence_prevents_execution(project, tmp_path, monkeypatch):
    directory = accept(project, tmp_path)
    original = RunStore.save

    def reject(self, record):
        events = record.get("execution", {}).get("events", [])
        if events and events[0]["phase"] == "dispatching":
            raise PersistenceError("disk unavailable")
        return original(self, record)

    monkeypatch.setattr(RunStore, "save", reject)
    with pytest.raises(PersistenceError):
        execute_task(directory)
    assert not (directory / "inputs").exists()


def test_storage_and_scope_rejected_before_any_effect(project, tmp_path):
    with pytest.raises(ValueError, match="outside"):
        test_change.create_test_task(
            project, project / "task", scope=["src"], interpreter=sys.executable
        )
    with pytest.raises(ValueError, match="relative"):
        test_change.create_test_task(
            project, tmp_path / "task", scope=["../secret"], interpreter=sys.executable
        )
    assert not (tmp_path / "task").exists()


def test_symlink_parent_rejected_before_creating_task(project, tmp_path):
    target = tmp_path / "real"
    target.mkdir()
    alias = tmp_path / "alias"
    alias.symlink_to(target, target_is_directory=True)
    with pytest.raises(ValueError, match="symlink"):
        test_change.create_test_task(
            project, alias / "task", scope=["src"], interpreter=sys.executable
        )
    assert not (target / "task").exists()


@pytest.mark.parametrize("component", ["directory", "parent"])
def test_status_refuses_task_shortcut_and_points_to_original(project, tmp_path, capsys, component):
    directory, task = create(project, tmp_path)
    record = directory / "record.json"
    saved = record.read_bytes()
    link = tmp_path / "shortcut"
    target = directory if component == "directory" else directory.parent
    try:
        link.symlink_to(target, target_is_directory=True)
    except OSError as error:
        if getattr(error, "winerror", None) == 1314:
            pytest.skip("Creating symlinks requires Windows privileges")
        raise
    shortcut = link if component == "directory" else link / directory.name

    assert main(["status", str(shortcut)]) == 2
    refusal = json.loads(capsys.readouterr().out)
    assert refusal["status"] == "failed"
    assert refusal["error"]["type"] == "ValueError"
    assert "cannot traverse a symlink" in refusal["error"]["detail"]
    assert "original task directory in your saved receipt" in refusal["next_action"]
    assert str(shortcut) not in refusal["next_action"]
    assert "checkpoint_digest" not in refusal

    assert main(["status", str(directory)]) == 0
    assert json.loads(capsys.readouterr().out)["checkpoint_digest"] == task["checkpoint_digest"]
    assert record.read_bytes() == saved


def test_change_scope_distinguishes_clean_files_and_staged_deletions(project, tmp_path):
    put(project, "src/demo/clean.py", "value = 1\n")
    subprocess.run(["git", "-C", str(project), "add", "."], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(project),
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "-c",
            "core.hooksPath=/dev/null",
            "commit",
            "-qm",
            "clean",
        ],
        check=True,
    )
    with pytest.raises(ValueError, match="working-tree change"):
        create(project, tmp_path)
    assert not (tmp_path / "task").exists()
    subprocess.run(
        ["git", "-C", str(project), "rm", "src/demo/logic.py"],
        check=True,
        capture_output=True,
    )
    task = test_change.create_test_task(
        project, tmp_path / "deleted", scope=["src"], interpreter=sys.executable
    )
    assert task["request"]["selection"]["changed_files"] == ["src/demo/logic.py"]
    assert task["request"]["snapshot"]["files"]["src/demo/logic.py"] is None


def test_custom_discovery_is_explicitly_outside_first_profile(project, tmp_path):
    put(project, "pytest.ini", "[pytest]\npython_files = check_*.py\n")
    put(project, "tests/check_missing.py", "def test_fail():\n    assert False\n")
    directory = accept(project, tmp_path)
    result = execute_task(directory)
    assert outcome(result) == "blocked"
    assert result["execution"]["result"]["pytest"]["calls"] == 0
    assert "Custom pytest file discovery" in (directory / "stderr.txt").read_text()


@pytest.mark.parametrize("config", ["ini", "toml", "precedence"])
def test_explicit_default_discovery_config_executes_normally(project, tmp_path, config):
    if config in ("ini", "precedence"):
        put(project, "pytest.ini", "[pytest]\npython_files = test_*.py *_test.py\n")
    if config == "toml":
        put(
            project,
            "pyproject.toml",
            '[tool.pytest.ini_options]\npython_files = ["test_*.py", "*_test.py"]\n',
        )
    if config == "precedence":
        put(
            project,
            "pyproject.toml",
            '[tool.pytest.ini_options]\npython_files = ["check_*.py"]\n',
        )
    directory = accept(project, tmp_path)
    assert outcome(execute_task(directory)) == "passed"


def test_capture_race_and_symlink_input_prevent_intake(project, tmp_path, monkeypatch):
    real = test_change.select

    def race(*args):
        result = real(*args)
        put(project, "pytest.ini", "[pytest]\n")
        return result

    monkeypatch.setattr(test_change, "select", race)
    with pytest.raises(ValueError, match="changed while capturing"):
        create(project, tmp_path)
    assert not (tmp_path / "task").exists()
    (project / "alias").symlink_to(project / "src/demo/logic.py")
    with pytest.raises(ValueError, match="Symlink"):
        create(project, tmp_path)


def test_saved_acceptance_rejects_overrides(project, tmp_path, capsys):
    directory, task = create(project, tmp_path)
    assert (
        main(
            [
                "test",
                "--task-dir",
                str(directory),
                "--accept",
                "--checkpoint",
                task["checkpoint_digest"],
                "--timeout",
                "5",
            ]
        )
        == 2
    )
    assert "no input overrides" in capsys.readouterr().out
    assert read_task(directory)["status"] == "draft"


def test_cli_full_journey_and_nonzero_failure_exit(project, tmp_path, capsys):
    directory = tmp_path / "cli-task"
    args = [
        "test",
        "--project",
        str(project),
        "--task-dir",
        str(directory),
        "--scope",
        "src/demo/logic.py",
        "--interpreter",
        sys.executable,
    ]
    assert main(args) == 1
    preview = json.loads(capsys.readouterr().out)
    assert (
        main(
            [
                "test",
                "--task-dir",
                str(directory),
                "--accept",
                "--checkpoint",
                preview["checkpoint_digest"],
            ]
        )
        == 0
    )
    executed = json.loads(capsys.readouterr().out)
    assert outcome(executed) == "passed"
    assert main(["status", str(directory)]) == 0
    assert outcome(json.loads(capsys.readouterr().out)) == "passed"
    assert main(["resume", str(directory)]) == 0
    capsys.readouterr()
    put(project, "tests/test_logic.py", "def test_fail():\n    assert False\n")
    args[args.index(str(directory))] = str(tmp_path / "failure-task")
    assert main([*args, "--accept"]) == 1
    assert outcome(json.loads(capsys.readouterr().out)) == "failed"


def test_parent_relative_interpreter_preserves_venv(project, tmp_path, monkeypatch):
    from pathlib import Path

    executable = Path(sys.executable)
    monkeypatch.chdir(executable.parent)
    directory = tmp_path / "parent-relative"
    preview = test_change.create_test_task(
        project, directory, scope=["src/demo/logic.py"],
        interpreter=str(Path("..") / executable.parent.name / executable.name),
    )
    assert preview["request"]["runner"]["interpreter"] == str(executable)
    test_change.accept_test_task(directory, preview["checkpoint_digest"])
    assert outcome(execute_task(directory)) == "passed"


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX symlink traversal before ..")
def test_parent_path_cannot_redirect_interpreter(project, tmp_path):
    from pathlib import Path

    target = tmp_path / "target"
    (target / "child").mkdir(parents=True)
    link = tmp_path / "link"
    try:
        link.symlink_to(target / "child", target_is_directory=True)
        (target / "python").symlink_to(Path(sys.executable))
    except (NotImplementedError, OSError):
        pytest.skip("Directory or file symlinks unavailable")
    with pytest.raises(ValueError, match="unambiguous"):
        test_change.create_test_task(
            project, tmp_path / "ambiguous", scope=["src/demo/logic.py"],
            interpreter=str(link / ".." / "python"),
        )

@pytest.mark.parametrize("fails", [False, True])
def test_cancel_after_pause_keeps_observed_tests(project, tmp_path, fails):
    if fails:
        put(project, "tests/test_logic.py", "def test_example():\n    assert False\n")
    directory = accept(project, tmp_path)
    assert outcome(execute_task(directory, max_operations=1)) == "paused"
    cancelled = control_task(directory, "cancel", reason="stop after the test")
    before = (directory / "record.json").read_bytes()
    for task in (cancelled, inspect_task(directory), execute_task(directory)):
        shown = task["presentation"]
        assert task["status"] == outcome(task) == "cancelled"
        assert "No completed execution receipt" not in shown["markdown"]
        assert "pytest.json" in shown["markdown"]
        assert shown["current_result"]["pytest"]["failed" if fails else "passed"] == 1
        assert shown["next_action"] is None
    assert (directory / "record.json").read_bytes() == before
    put(project, "src/demo/logic.py", "changed = True\n")
    assert outcome(inspect_task(directory)) == "blocked"


def test_cancel_before_dispatch_has_no_observed_tests(project, tmp_path):
    directory = accept(project, tmp_path)
    cancelled = control_task(directory, "cancel", reason="stop before the test")
    assert outcome(cancelled) == "cancelled"
    assert "pytest" not in cancelled["presentation"]["current_result"]
    assert "pytest.json" not in cancelled["presentation"]["markdown"]


@pytest.fixture
def import_project(tmp_path):
    """Small captured tree for cases that only vary the worker's import behavior."""
    return (tmp_path / "inputs").resolve()


def check_worker(project, source, expected, *, interpreter=sys.executable, plugins=()):
    """Run an isolated real pytest worker, then check fresh and retained evidence."""
    from attune_harness import test_execution
    from attune_harness.review_contract import digest

    directory = project.parent
    path = directory / "pytest.json"
    files = {p.relative_to(project).as_posix(): {} for p in project.rglob("*") if p.is_file()}
    request = {
        "snapshot": {"files": files},
        "runner": {"interpreter": str(interpreter),
                   "import_observer_sha256": test_execution.file_hash(test_execution.IMPORT_OBSERVER)},
        "selection": {"changed_files": [source], "selected": ["tests/test_logic.py"]},
        "task_id": "import",
    }
    argv = [
        str(interpreter), "-B", str(test_execution.IMPORT_OBSERVER), str(test_execution.WORKER),
        str(project), str(path), digest(request), digest(request["snapshot"]), "import:pytest:1",
        "--rootdir", str(project), "-p", "no:cacheprovider",
        *(arg for plugin in plugins for arg in ("-p", plugin)), "-q", "tests/test_logic.py",
    ]
    subprocess.run(argv, cwd=project, env=test_execution.execution_environment(), check=True, timeout=60)
    evidence = path.read_bytes()
    report = json.loads(evidence)
    assert report["passed"] == report["calls"] == 1 and report["exit_code"] == 0
    # Model a saved pass, including the exact artifact binding. A conflicting
    # import must invalidate both the live observation and that saved pass.
    saved = {
        "artifacts": [{"path": path.name, "bytes": len(evidence), "sha256": test_execution.file_hash(path)}],
        "pytest": {k: v for k, v in report.items() if k != "module_origins"},
        "process": {"argv": argv, "returncode": 0},
    }
    if expected == "blocked":
        with pytest.raises(ValueError, match="outside captured inputs") as error:
            test_execution.observe(path, request, project)
        assert source in str(error.value)
        with pytest.raises(ValueError, match="outside captured inputs"):
            test_execution.verify_saved_pass(directory, request, saved)
    else:
        assert test_execution.observe(path, request, project) == report
        assert expected in test_execution.verify_saved_pass(directory, request, saved)
    assert path.read_bytes() == evidence
    return report


@pytest.fixture
def origin_environment(tmp_path):
    import os
    from pathlib import Path
    import venv

    # A regular installed package takes precedence over a local namespace
    # portion, even with the captured project first on sys.path.
    env = tmp_path / "env"
    venv.EnvBuilder(with_pip=False, symlinks=os.name != "nt").create(env)
    interpreter = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    packages = Path(subprocess.check_output(
        [str(interpreter), "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"],
        text=True,
    ).strip())
    assert packages.is_relative_to(env)
    put(packages, "pytest-libraries.pth", str(Path(pytest.__file__).parent.parent) + "\n")
    put(packages, "origin_demo/__init__.py", "")
    return interpreter, packages


@pytest.mark.parametrize(
    "prefix", ["", "src/", "lib/", "tests/", "temporary/"]
)
@pytest.mark.parametrize("external", [True, False])
def test_import_origin_with_same_named_installed_package(
    request, tmp_path, prefix, external, origin_environment
):
    from pathlib import Path

    # Keep both flat and src layouts end to end with a real Git repository.
    project = request.getfixturevalue("project" if prefix in ("", "src/") else "import_project")
    interpreter, packages = origin_environment
    installed = put(packages, "origin_demo/logic.py", "value = 'installed'\n")
    if prefix == "lib/":
        put(project, "pytest.ini", "[pytest]\npythonpath = lib\n")
    source = prefix + "origin_demo/logic.py"
    put(project, source, "value = 'captured'\n")
    if not external:
        put(project, prefix + "origin_demo/__init__.py", "")
    if prefix == "temporary/":
        put(project, "tests/test_logic.py",
            "import sys\nfrom pathlib import Path\n"
            "def test_value():\n"
            "    sys.path.insert(0, str(Path('temporary').resolve()))\n"
            "    try:\n"
            "        from origin_demo.logic import value\n"
            "        assert value in ('installed', 'captured')\n"
            "    finally:\n"
            "        sys.path.pop(0)\n")
    else:
        put(project, "tests/test_logic.py",
            "from origin_demo.logic import value\n"
            "def test_value():\n    assert value in ('installed', 'captured')\n")
    if prefix not in ("", "src/"):
        report = check_worker(project, source, "blocked" if external else "1 matched", interpreter=interpreter)
        expected = installed if external else project / source
        assert Path(report["module_origins"]["origin_demo.logic"]) == expected.resolve()
        if prefix == "temporary/":
            assert "temporary" in report["import_roots"]
        return
    directory = tmp_path / "check"
    draft = test_change.create_test_task(
        project, directory, scope=[source], interpreter=str(interpreter)
    )
    test_change.accept_test_task(directory, draft["checkpoint_digest"])
    result = execute_task(directory)
    report = json.loads((directory / "pytest.json").read_bytes())
    assert report["passed"] == 1 and report["exit_code"] == 0
    expected = installed if external else directory / "inputs" / source
    assert Path(report["module_origins"]["origin_demo.logic"]) == expected.resolve()
    assert outcome(result) == ("blocked" if external else "passed")
    assert test_change.exit_code(result) == (2 if external else 0)
    assert outcome(inspect_task(directory)) == outcome(result)
    assert outcome(execute_task(directory)) == outcome(result)


@pytest.mark.parametrize("cleanup", ["remove", "replace", "captured"])
def test_import_origin_after_cache_cleanup(project, tmp_path, origin_environment, cleanup):
    interpreter, packages = origin_environment
    source = "src/origin_demo/logic.py"
    installed = put(packages, "origin_demo/logic.py", "value = 'installed'\n")
    put(project, source, "value = 'captured'\n")
    if cleanup == "captured":
        put(project, "src/origin_demo/__init__.py", "")
    expected = "captured" if cleanup == "captured" else "installed"
    body = (
        "import importlib, sys\nfrom pathlib import Path\n"
        "def test_value():\n"
        "    from origin_demo.logic import value\n"
        f"    assert value == {expected!r}\n"
        "    sys.modules.pop('origin_demo.logic')\n"
    )
    if cleanup == "replace":
        body += (
            "    import origin_demo\n"
            "    origin_demo.__path__.insert(0, str(Path('src/origin_demo').resolve()))\n"
            "    assert importlib.import_module('origin_demo.logic').value == 'captured'\n"
        )
    put(project, "tests/test_logic.py", body)
    directory = tmp_path / "check"
    draft = test_change.create_test_task(project, directory, scope=[source], interpreter=str(interpreter))
    test_change.accept_test_task(directory, draft["checkpoint_digest"])
    result = execute_task(directory)
    path = directory / "pytest.json"
    evidence = path.read_bytes()
    report = json.loads(evidence)
    assert report["passed"] == 1 and report["exit_code"] == 0
    captured = (directory / "inputs" / source).resolve()
    final = report["module_origins"].get("origin_demo.logic")
    assert final == (str(captured) if cleanup == "replace" else None)
    checkpoint = (directory / "record.json").read_bytes()
    for task in (result, inspect_task(directory), execute_task(directory)):
        current = task["presentation"]["current_result"]
        if cleanup == "captured":
            assert current["outcome"] == "passed"
            assert "1 matched" in current["detail"]
        else:
            assert current["outcome"] == "blocked"
            assert "outside captured inputs" in current["detail"]
    origin = captured if cleanup == "captured" else installed.resolve()
    assert report["earlier_origins"]["origin_demo.logic"] == [str(origin)]
    assert (directory / "record.json").read_bytes() == checkpoint
    assert path.read_bytes() == evidence


@pytest.mark.parametrize(("source", "delegated"), [
    pytest.param("src/origin_demo/logic.py", False, id="src/origin_demo/logic.py"),
    pytest.param("json.py", False, id="json.py"),
    pytest.param("json.py", True, id="delegated"),
])
def test_import_origin_explicit_plugin(import_project, origin_environment, source, delegated):
    project = import_project
    interpreter, packages = origin_environment
    load = "    import json\n    return json.loads('42')\n"
    if delegated:
        put(packages, "origin_demo/helper.py", "def load():\n" + load)
        load = "    from .helper import load\n    return load()\n"
    put(packages, "origin_demo/logic.py",
        "import pytest\n@pytest.fixture\ndef plugin_value():\n" + load)
    put(project, source, "value = 1\n")
    put(project, "tests/test_logic.py", "def test_value(plugin_value): assert plugin_value == 42\n")
    check_worker(project, source, "blocked", interpreter=interpreter, plugins=["origin_demo.logic"])


@pytest.mark.parametrize("wrapper", ["callable", "lru_cache"])
@pytest.mark.parametrize("cleanup", [True, False])
def test_import_origin_wrapped_fixture(import_project, origin_environment, wrapper, cleanup):
    interpreter, packages = origin_environment
    if cleanup:
        source = "src/origin_demo/logic.py"
        put(packages, "origin_demo/logic.py", "value = 42\n")
        load = "import sys\nfrom origin_demo.logic import value\nsys.modules.pop('origin_demo.logic')\nreturn value"
    else:
        source = "json.py"
        load = "import json\nreturn json.loads('42')"
    if wrapper == "lru_cache":
        helper = "from functools import lru_cache\n@lru_cache(None)\ndef read():\n    "
        helper += load.replace("\n", "\n    ") + "\n"
    else:
        # Pytest accepts callable fixtures even if they cannot be hashed.
        helper = "class Reader:\n    __name__ = 'read'\n    __hash__ = None\n    def __call__(self):\n        "
        helper += load.replace("\n", "\n        ") + "\nread = Reader()\n"
    put(packages, "origin_demo/helper.py", helper)
    put(packages, "origin_demo/plugin.py",
        "import pytest\nfrom .helper import read\nplugin_value = pytest.fixture(name='plugin_value')(read)\n")
    put(import_project, source, "value = 1\n")
    put(import_project, "tests/test_logic.py", "def test_ok(plugin_value): assert plugin_value == 42\n")
    report = check_worker(
        import_project, source, "blocked", interpreter=interpreter, plugins=["origin_demo.plugin"]
    )
    if cleanup:
        assert "origin_demo.logic" not in report["module_origins"]
        assert report["earlier_origins"]["origin_demo.logic"] == [str((packages / "origin_demo/logic.py").resolve())]
    else:
        assert "json" not in report["startup_only"]


@pytest.mark.parametrize("registration", ["hook", "addopts", "conftest", "partial"])
def test_import_origin_registered_plugin(import_project, origin_environment, registration):
    project = import_project
    interpreter, packages = origin_environment
    put(project, "json.py", "value = 1\n")
    plugins = []
    if registration == "partial":
        plugins.append("origin_demo.logic")
        put(packages, "origin_demo/helper.py", "def load():\n    import json\n    return json.loads('42')\n")
        put(packages, "origin_demo/logic.py",
            "import pytest\nfrom functools import partial\nfrom .helper import load\n"
            "callback = partial(load)\ncallback.__name__ = 'plugin_value'\n"
            "plugin_value = pytest.fixture(callback)\n")
        put(project, "tests/test_logic.py", "def test_ok(plugin_value): assert plugin_value == 42\n")
    elif registration == "hook":
        plugins.append("origin_demo.logic")
        put(packages, "origin_demo/helper.py",
            "def pytest_runtest_setup(item):\n    import json\n    assert json.loads('42') == 42\n")
        put(packages, "origin_demo/logic.py", "from .helper import pytest_runtest_setup\n")
        put(project, "tests/test_logic.py", "def test_ok(): assert True\n")
    else:
        if registration == "addopts":
            put(project, "pytest.ini", "[pytest]\naddopts = -p origin_demo.logic\n")
        else:
            put(project, "conftest.py", "pytest_plugins = ['origin_demo.logic']\n")
        put(packages, "origin_demo/logic.py",
            "import pytest, json\n@pytest.fixture\ndef plugin_value(): return json.loads('42')\n")
        put(project, "tests/test_logic.py", "def test_ok(plugin_value): assert plugin_value == 42\n")
    check_worker(project, "json.py", "blocked", interpreter=interpreter, plugins=plugins)


@pytest.mark.parametrize("prefix", ["", "src/"])
@pytest.mark.parametrize(
    "use", ["unrelated", "collection", "helper", "dynamic", "importorskip", "exec", "exec_dict", "run_path", "dunder"]
)
def test_import_origin_preloaded_json(import_project, prefix, use):
    project = import_project
    source = prefix + "json.py"
    put(project, source, "value = 42\n")
    put(project, "helper.py", "from json import loads\n")
    body = {
        "unrelated": "def test_ok(): assert 2 + 2 == 4\n",
        "dunder": "import importlib\ndef test_ok(): assert importlib.__import__('json').loads('42') == 42\n",
        "importorskip": "import pytest\ndef test_ok(): assert pytest.importorskip('json').loads('42') == 42\n",
        "exec": "def test_ok(): exec('import json')\n",
        "exec_dict": "def test_ok(): exec('import json', {})\n",
        "run_path": "import runpy\ndef test_ok(): assert runpy.run_path('helper.py')['loads']('42') == 42\n",
        "collection": "import json\ndef test_ok(): assert json.loads('42') == 42\n",
        "helper": "def test_ok():\n    import helper\n    assert helper.loads('42') == 42\n",
        "dynamic": "def test_ok():\n    from importlib import import_module\n"
                   "    assert import_module('json').loads('42') == 42\n",
    }
    put(project, "tests/test_logic.py", body[use])
    report = check_worker(project, source, "1 not observed" if use == "unrelated" else "blocked")
    assert report["module_origins"]["json"].endswith("__init__.py")
    assert ("json" in report["startup_only"]) == (use == "unrelated")


@pytest.mark.parametrize("used", [False, True, "wildcard", "builtins", "importlib"])
def test_import_origin_default_pytest_plugins(import_project, used):
    project = import_project
    source = "src/xml/etree/ElementTree.py"
    put(project, source, "# namespace shadowed by the standard library\n")
    body = "def test_ok(): assert 2 + 2 == 4\n"
    if used in ("builtins", "importlib"):
        body = (
            f"import {used}\n"
            "def test_ok():\n"
            f"    mod = {used}.__import__('etree.ElementTree', {{'__package__': 'xml'}}, level=1)\n"
            "    assert mod.ElementTree.fromstring('<x/>').tag == 'x'\n"
        )
    elif used:
        target = "*" if used == "wildcard" else "ElementTree"
        body = f"from xml.etree import {target}\ndef test_ok(): assert ElementTree\n"
    put(project, "tests/test_logic.py", body)
    check_worker(project, source, "blocked" if used else "1 not observed")


def test_import_origin_absolute_pythonpath(project, tmp_path):
    source = "lib/demo_original/logic.py"
    put(project, source, "value = 42\n")
    put(project, "lib/demo_original/__init__.py", "")
    put(project, "pytest.ini", f"[pytest]\npythonpath = {(project / 'lib').as_posix()!r}\n")
    put(project, "tests/test_logic.py",
        "from demo_original.logic import value\ndef test_ok(): assert value == 42\n")
    directory = tmp_path / "check"
    draft = test_change.create_test_task(
        project, directory, scope=[source], interpreter=sys.executable
    )
    test_change.accept_test_task(directory, draft["checkpoint_digest"])
    result = execute_task(directory)
    for task in (result, inspect_task(directory), execute_task(directory)):
        assert outcome(task) == "blocked"
        assert "pythonpath" in task["presentation"]["current_result"]["detail"]


def test_import_origin_original_checkout_at_runtime(project, tmp_path):
    source = "lib/origin_probe/logic.py"
    put(project, source, "value = 42\n")
    put(project, "tests/test_logic.py",
        "import sys\ndef test_ok():\n"
        f"    sys.path.insert(0, {str(project / 'lib')!r})\n"
        "    try:\n"
        "        from origin_probe.logic import value\n"
        "        assert value == 42\n"
        "    finally:\n"
        "        sys.path.pop(0)\n")
    directory = tmp_path / "check"
    draft = test_change.create_test_task(
        project, directory, scope=[source], interpreter=sys.executable
    )
    test_change.accept_test_task(directory, draft["checkpoint_digest"])
    result = execute_task(directory)
    report = json.loads((directory / "pytest.json").read_bytes())
    assert report["passed"] == 1 and report["exit_code"] == 0
    assert report["module_origins"]["origin_probe.logic"] == str((project / source).resolve())
    for task in (result, inspect_task(directory), execute_task(directory)):
        assert outcome(task) == "blocked"
        assert source in task["presentation"]["current_result"]["detail"]


def test_import_origin_nested_conftest(import_project):
    project = import_project
    put(project, "conftest.py", "# root\n")
    put(project, "tests/conftest.py", "# nested\n")
    put(project, "tests/test_logic.py", "def test_ok(): assert True\n")
    report = check_worker(project, "conftest.py", "1 ambiguous")
    assert report["module_origins"]["conftest"] == str((project / "tests/conftest.py").resolve())


def _verify_fresh_and_saved(
    project, report, changed_files, expected, *, interpreter=sys.executable, original_root=None
):
    """Exercise both fresh observe() and saved verify_saved_pass() without extra subprocesses."""
    from attune_harness import test_execution
    from attune_harness.review_contract import digest

    directory = project.parent
    files = {p.relative_to(project).as_posix(): {} for p in project.rglob("*") if p.is_file()}
    snapshot = {"files": files}
    if original_root is not None:
        snapshot["root"] = str(original_root)
    req = {
        "snapshot": snapshot,
        "runner": {
            "interpreter": str(interpreter),
            "import_observer_sha256": test_execution.file_hash(test_execution.IMPORT_OBSERVER),
        },
        "selection": {"changed_files": list(changed_files), "selected": ["tests/test_logic.py"]},
        "task_id": "import",
    }
    bound = {
        **report,
        "token": digest(req),
        "manifest": digest(req["snapshot"]),
        "cwd": str(project),
        "operation": "import:pytest:1",
    }
    path = directory / "pytest.json"
    evidence = json.dumps(bound).encode("utf-8")
    path.write_bytes(evidence)
    saved = {
        "artifacts": [{"path": path.name, "bytes": len(evidence), "sha256": test_execution.file_hash(path)}],
        "pytest": {k: v for k, v in bound.items() if k != "module_origins"},
        "process": {"argv": [str(interpreter)], "returncode": 0},
    }
    if expected == "blocked":
        with pytest.raises(ValueError, match="outside captured inputs") as err:
            test_execution.observe(path, req, project)
        assert changed_files[0] in str(err.value)
        with pytest.raises(ValueError, match="outside captured inputs"):
            test_execution.verify_saved_pass(directory, req, saved)
    else:
        assert test_execution.observe(path, req, project) == bound
        assert expected in test_execution.verify_saved_pass(directory, req, saved)


def test_import_origin_runtime_external_package_under_nondefault_root(import_project, tmp_path):
    project = import_project
    checkout = (tmp_path / "checkout").resolve()
    site = (tmp_path / "runtime-site").resolve()
    put(site, "runtime_probe/__init__.py", "")
    put(site, "runtime_flat.py", "value = 42\n")
    put(site, "runtime_probe/logic.py", "value = 'installed'\n")
    put(site, "runtime_probe/nested/__init__.py", "value = 'installed'\n")
    source = "lib/runtime_probe/logic.py"
    package = "components/python/runtime_probe/nested/__init__.py"
    unrelated = "lib/other/logic.py"
    rival = "src/runtime_probe/logic.py"
    initializer = "lib/runtime_probe/__init__.py"
    flat = "lib/runtime_flat.py"
    sibling = "lib/runtime_probe/runtime_flat.py"
    deeper = "app/sub/runtime_flat.py"
    put(project, "app/__init__.py", "")
    put(project, deeper, "value = 1\n")
    for name in (source, package, unrelated, rival, initializer, flat, sibling):
        put(project, name, "value = 'captured'\n")
    put(
        project, "tests/test_logic.py",
        "import sys\n"
        "def test_value():\n"
        f"    sys.path.insert(0, {str(site)!r})\n"
        "    try:\n"
        "        import runtime_flat\n"
        "        assert runtime_flat.value == 42\n"
        "        from runtime_probe import logic, nested\n"
        "        assert logic.value == nested.value == 'installed'\n"
        "        sys.modules.pop('runtime_probe.nested')\n"
        "    finally:\n"
        "        sys.path.pop(0)\n",
    )
    report = check_worker(project, unrelated, "1 not observed")
    assert str(site) in report["external_roots"]
    assert "lib" not in report["import_roots"]
    assert report["module_origins"]["runtime_probe.logic"] == str(site / "runtime_probe/logic.py")
    assert report["earlier_origins"]["runtime_probe.nested"] == [
        str(site / "runtime_probe/nested/__init__.py")
    ]
    assert report["module_origins"]["runtime_probe"] == str(site / "runtime_probe/__init__.py")
    assert report["module_origins"]["runtime_flat"] == str(site / "runtime_flat.py")
    for changed in (source, package, initializer, flat):
        _verify_fresh_and_saved(project, report, [changed], "blocked", original_root=checkout)

    # Do not confuse the package member with the separate top-level module.
    for changed in (sibling, deeper):
        _verify_fresh_and_saved(project, report, [changed], "1 not observed")
    # Require the complete qualified name and its exact path under a recorded root.
    origins = report["module_origins"]
    for alternate in (
        {"external_roots": [str(site.parent)]},
        {"startup_only": [*report["startup_only"], "runtime_probe.logic"]},
        {"module_origins": {**origins, "runtime_probe.logic": str(project / rival)}},
        {"module_origins": {**origins, "runtime_probe.logic": str(site / "other/logic.py")}},
    ):
        _verify_fresh_and_saved(project, {**report, **alternate}, [source], "1 not observed")


def test_import_origin_thread_pool_executor_and_missing_optional(import_project, tmp_path):
    project = import_project
    missing_data = (tmp_path / "missing_data.txt").resolve()
    put(project, "json.py", "value = 42\n")
    put(project, "src/unrelated.py", "value = 1\n")
    put(project, "src/data_loader.py", f"open({str(missing_data)!r}).read()\n")
    put(
        project,
        "tests/test_logic.py",
        "from concurrent.futures import ThreadPoolExecutor\n"
        "import importlib\n"
        "def test_ok():\n"
        "    try:\n"
        "        import definitely_missing_optional_dep_xyz\n"
        "    except ModuleNotFoundError:\n"
        "        pass\n"
        "    try:\n"
        "        import data_loader\n"
        "    except FileNotFoundError:\n"
        "        pass\n"
        "    with ThreadPoolExecutor(max_workers=1) as pool:\n"
        "        mod = pool.submit(importlib.import_module, 'json').result()\n"
        "    assert mod.loads('42') == 42\n",
    )
    report = check_worker(project, "json.py", "blocked")
    assert "json" not in report["startup_only"]
    assert "definitely_missing_optional_dep_xyz" not in report["earlier_origins"]
    # A missing data file FileNotFoundError during import must record only the
    # captured module itself, never the missing external data filename.
    assert report["earlier_origins"]["data_loader"] == [
        str((project / "src/data_loader.py").resolve())
    ]
    _verify_fresh_and_saved(project, report, ["src/data_loader.py"], "1 matched")
    # The genuinely missing optional dependency must not false-block an unrelated changed file.
    _verify_fresh_and_saved(project, report, ["src/unrelated.py"], "1 not observed")


def test_import_origin_early_startup_external_root_before_addoption(import_project, tmp_path):
    from attune_harness._pytest_imports import ImportObserver

    project = import_project
    checkout = (tmp_path / "checkout").resolve()
    early_lib = checkout / "early_lib"
    (early_lib / "origin_probe").mkdir(parents=True)
    (early_lib / "origin_probe/logic.py").write_text("value = 1\n", encoding="utf-8")
    put(project, "early_lib/origin_probe/logic.py", "value = 1\n")
    put(project, "tests/test_logic.py", "def test_ok(): assert True\n")
    installed_logic = (tmp_path / "site/origin_probe/logic.py").resolve()
    installed_logic.parent.mkdir(parents=True)
    installed_logic.write_text("value = 42\n", encoding="utf-8")

    observer = ImportObserver(project, [])

    def fake_worker():
        # Simulate a captured module mutating and restoring sys.path before
        # pytest_addoption runs.
        sys.path.insert(0, str(early_lib))
        try:
            __import__("sys")
        finally:
            sys.path.pop(0)
        observer.pytest_addoption(None)
        observer.observe_roots()
        return 0

    assert observer.run(fake_worker) == 0
    report = {
        "collected": ["tests/test_logic.py::test_ok"],
        "deselected": 0,
        "calls": 1,
        "passed": 1,
        "failed": 0,
        "skipped": 0,
        "setup_errors": 0,
        "collection_errors": 0,
        "collect_only": False,
        "session_started": True,
        "pytest_version": pytest.__version__,
        "python": sys.version,
        "interpreter": str(sys.executable),
        "exit_code": 0,
        "module_origins": {"origin_probe.logic": str(installed_logic)},
    }
    observer.annotate(report)
    assert str(early_lib.resolve()) in report["external_roots"]
    _verify_fresh_and_saved(
        project,
        report,
        ["early_lib/origin_probe/logic.py"],
        "blocked",
        original_root=checkout,
    )


def test_import_origin_caught_exceptions_and_dynamic_original_root(
    import_project, tmp_path, origin_environment
):
    project = import_project
    interpreter, packages = origin_environment
    checkout = (tmp_path / "checkout").resolve()
    (checkout / "lib/origin_probe").mkdir(parents=True)
    (checkout / "lib/origin_probe/logic.py").write_text("value = 1\n", encoding="utf-8")

    # Python loads editable .pth entries before the observer starts.
    editable = "editable/origin_probe/installed.py"
    put(checkout, editable, "value = 1\n")
    put(project, editable, "value = 1\n")
    put(packages, "editable.pth", str(checkout / "editable") + "\n")
    put(packages, "origin_probe/installed.py", "value = 42\n")

    put(packages, "origin_probe/__init__.py", "")
    put(packages, "origin_probe/logic.py", "value = 42\n")
    put(packages, "origin_probe/bad_syntax.py", "def broken(:\n")
    put(packages, "origin_probe/first.py", "value = 42\n")
    for child in ("view", "iterator"):
        put(packages, f"origin_probe/{child}.py", "value = 42\n")
        put(project, f"src/origin_probe/{child}.py", "value = 1\n")
    put(packages, "origin_probe/sub/overlap.py", "def broken(:\n")
    put(project, "src/origin_probe/overlap.py", "value = 1\n")
    put(packages, "origin_probe/sub/__init__.py", "")
    put(packages, "origin_probe/sub/bad_nested.py", "def broken(:\n")
    put(project, "src/origin_probe/sub/bad_nested.py", "value = 1\n")
    put(packages, "origin_probe/bad_lazy.py", "def broken(:\n")
    put(project, "src/origin_probe/bad_lazy.py", "value = 1\n")
    put(packages, "origin_probe/bad_star.py", "def broken(:\n")
    put(project, "src/origin_probe/bad_star.py", "value = 1\n")
    put(packages, "origin_probe/bad_view.py", "def broken(:\n")
    put(project, "src/origin_probe/bad_view.py", "value = 1\n")
    put(packages, "origin_probe/broken.py", "raise RuntimeError('second import failed')\n")
    put(project, "src/origin_probe/first.py", "value = 1\n")
    put(project, "lib/origin_probe/logic.py", "value = 1\n")
    put(project, "src/origin_probe/bad_syntax.py", "value = 1\n")

    put(packages, "importlib_probe/__init__.py", "")
    put(packages, "importlib_probe/logic.py", "raise RuntimeError('importlib_probe exploded')\n")
    put(project, "src/importlib_probe/logic.py", "value = 42\n")

    put(
        packages,
        "origin_demo/direct_plugin.py",
        "from functools import partial\n"
        "import importlib\n"
        "import pytest\n"
        "callback = partial(importlib.import_module, 'json')\n"
        "callback.__name__ = 'direct_json'\n"
        "direct_json = pytest.fixture(callback)\n",
    )
    put(project, "json.py", "value = 1\n")

    api_cases = (
        ("stmt", "import origin_demo.stmt"),
        ("bi", "__import__('origin_demo.bi')"),
        ("il", "import importlib; importlib.__import__('origin_demo.il')"),
        ("im", "import importlib; importlib.import_module('origin_demo.im')"),
    )
    for mod, _ in api_cases:
        put(packages, f"origin_demo/{mod}.py", f"raise RuntimeError('{mod} exploded')\n")
        put(project, f"src/origin_demo/{mod}.py", "value = 42\n")

    lines = [
        "import sys",
        "def test_ok(direct_json):",
        "    assert direct_json.loads('42') == 42",
        f"    assert {str(checkout / 'editable')!r} in sys.path",
        "    from origin_probe.installed import value",
        "    assert value == 42",
    ]
    for _, stmt in api_cases:
        lines.extend([
            "    try:",
            f"        {stmt}",
            "    except RuntimeError:",
            "        pass",
        ])
    lines.extend([
        "    try:",
        "        import importlib_probe.logic",
        "    except RuntimeError:",
        "        pass",
        "    try:",
        "        from origin_probe import first, broken",
        "    except RuntimeError:",
        "        assert sys.modules.pop('origin_probe.first').value == 42",
        "    else:",
        "        raise AssertionError('the second import should fail')",
        "    try:",
        "        from origin_probe import bad_syntax",
        "    except SyntaxError:",
        "        pass",
        "    try:",
        "        __import__('origin_probe', fromlist={'bad_view'})",
        "    except SyntaxError:",
        "        pass",
        "    import origin_probe",
        "    origin_probe.__all__ = {'bad_star': None}.keys()",
        "    try:",
        "        __import__('origin_probe', fromlist=iter(('*',)))",
        "    except SyntaxError:",
        "        pass",
        "    finally:",
        "        del origin_probe.__all__",
        "    def lazy_exports(name):",
        "        if name == '__all__':",
        "            return [lazy_child]",
        "        raise AttributeError(name)",
        f"    origin_probe.__path__.append({str(packages / 'origin_probe/sub')!r})",
        "    origin_probe.__getattr__ = lazy_exports",
        "    try:",
        "        for lazy_child in ('bad_lazy', 'sub.bad_nested', 'overlap'):",
        "            try:",
        "                __import__('origin_probe', fromlist=('*',))",
        "            except SyntaxError:",
        "                pass",
        "            else:",
        "                raise AssertionError('the syntax error should propagate')",
        "    finally:",
        "        del origin_probe.__getattr__",
        "        origin_probe.__path__.pop()",
        "    for name, names in [('view', {'view': None, 'broken': None}.keys()),",
        "                        ('iterator', iter(('iterator', 'broken')))]:",
        "        try:",
        "            __import__('origin_probe', fromlist=names)",
        "        except RuntimeError:",
        "            assert sys.modules.pop('origin_probe.' + name).value == 42",
        "        else:",
        "            raise AssertionError('the second import should fail')",
        f"    sys.path.insert(0, {str(checkout / 'lib')!r})",
        "    try:",
        "        from origin_probe.logic import value",
        "        assert value == 42",
        "    finally:",
        "        sys.path.pop(0)",
    ])
    put(project, "tests/test_logic.py", "\n".join(lines) + "\n")

    report = check_worker(
        project,
        "src/origin_demo/stmt.py",
        "blocked",
        interpreter=interpreter,
        plugins=["origin_demo.direct_plugin"],
    )
    for mod, _ in api_cases:
        full_name = f"origin_demo.{mod}"
        source = f"src/origin_demo/{mod}.py"
        assert full_name not in report["module_origins"]
        assert report["earlier_origins"][full_name] == [
            str((packages / f"origin_demo/{mod}.py").resolve())
        ]
        _verify_fresh_and_saved(
            project, report, [source], "blocked", interpreter=interpreter, original_root=checkout
        )

    # User modules whose names start with "importlib" must not be skipped.
    assert "importlib_probe.logic" not in report["module_origins"]
    assert report["earlier_origins"]["importlib_probe.logic"] == [
        str((packages / "importlib_probe/logic.py").resolve())
    ]
    _verify_fresh_and_saved(
        project,
        report,
        ["src/importlib_probe/logic.py"],
        "blocked",
        interpreter=interpreter,
        original_root=checkout,
    )

    # A later child failed, but the first already ran before cache cleanup.
    for child in ("first", "view", "iterator", "bad_view", "bad_star", "bad_lazy", "sub/bad_nested", "overlap"):
        _verify_fresh_and_saved(
            project, report, [f"src/origin_probe/{child}.py"], "blocked",
            interpreter=interpreter, original_root=checkout,
        )

    # Child-module SyntaxError from `from origin_probe import bad_syntax` must
    # attribute to origin_probe.bad_syntax, not its parent package origin_probe.
    bad_syntax_path = str((packages / "origin_probe/bad_syntax.py").resolve())
    assert "origin_probe.bad_syntax" not in report["module_origins"]
    assert report["earlier_origins"]["origin_probe.bad_syntax"] == [bad_syntax_path]
    assert bad_syntax_path not in report["earlier_origins"].get("origin_probe", [])
    _verify_fresh_and_saved(
        project,
        report,
        ["src/origin_probe/bad_syntax.py"],
        "blocked",
        interpreter=interpreter,
        original_root=checkout,
    )

    # Direct partial(importlib.import_module, 'json') fixture must attribute json.
    assert "json" not in report["startup_only"]
    _verify_fresh_and_saved(
        project,
        report,
        ["json.py"],
        "blocked",
        interpreter=interpreter,
        original_root=checkout,
    )

    assert report["module_origins"]["origin_probe.logic"] == str(
        (packages / "origin_probe/logic.py").resolve()
    )
    assert report["module_origins"]["origin_probe.installed"] == str(
        (packages / "origin_probe/installed.py").resolve()
    )
    assert str(checkout / "editable") in report["external_roots"]
    _verify_fresh_and_saved(
        project, report, [editable], "blocked", interpreter=interpreter, original_root=checkout
    )
    assert str((checkout / "lib").resolve()) in report["external_roots"]
    _verify_fresh_and_saved(
        project,
        report,
        ["lib/origin_probe/logic.py"],
        "blocked",
        interpreter=interpreter,
        original_root=checkout,
    )
