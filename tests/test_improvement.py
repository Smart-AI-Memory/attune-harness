"""# qualify: platform — improvement decisions use actual captured pytest outcomes."""

import json
import os
import shutil
import sys

import pytest

from attune_harness import improvement
from attune_harness.cli import main
from attune_harness.task_policies import execute_task
from attune_harness.test_change import accept_test_task, create_test_task
from test_test_change import project, put


SOURCE = "src/demo/logic.py"
TEST = "tests/test_logic.py"


def capture(project, directory, value, *, accept=True):
    put(project, SOURCE, f"# candidate implementation\ndef answer():\n    return {value}\n")
    draft = create_test_task(project, directory, scope=[SOURCE], tests=[TEST], interpreter=sys.executable)
    if accept:
        accept_test_task(directory, draft["checkpoint_digest"])
        execute_task(directory)
    return directory


def command(capsys, *args, code=0):
    assert main(["improve", *map(str, args)]) == code
    return json.loads(capsys.readouterr().out)


def saved(shown):
    """The saved record inside what show prints. show measures `evidence` each time and never saves it."""
    return {key: value for key, value in shown.items() if key != "evidence"}


@pytest.fixture
def assessed(project, tmp_path):
    """A review that waits for a decision: its folder, its two captured runs and its saved record."""
    cycle, runs = tmp_path / "cycle", {"baseline": capture(project, tmp_path / "before", 4)}
    opened = improvement.propose(cycle, runs["baseline"], [SOURCE], "Return the complete value")
    runs["candidate"] = capture(project, tmp_path / "after", 42)
    record = improvement.update(cycle, opened["checkpoint_digest"], candidate=runs["candidate"])
    return cycle, runs, record


def test_real_measurements_decision_reopen_and_new_cycle(project, tmp_path, capsys):
    baseline = capture(project, tmp_path / "before", 4)
    cycle = tmp_path / "review"
    start = command(capsys, "propose", "--baseline", baseline, "--change", SOURCE,
                    "--proposal", "Return the complete value", "--cycle", cycle)
    assert start["baseline"]["failed"] == 1 and start["decision"] is None
    candidate = capture(project, tmp_path / "after", 42)
    # Preparing the candidate changed the project, but not the captured original.
    unassessed = command(capsys, "show", "--cycle", cycle)
    assert saved(unassessed) == start
    assert unassessed["evidence"] == {
        "confirmed": True, "baseline": {"confirmed": True, "unlisted_files": [], "unlisted_count": 0},
        "candidate": None, "next_action": None}

    def refused_assessment(checkpoint):
        before = (cycle / "record.json").read_bytes()
        error = command(capsys, "assess", "--candidate", candidate, "--cycle", cycle,
                        "--checkpoint", checkpoint, code=2)
        assert error["status"] == "failed"
        assert "improve show --cycle" in error["detail"]
        assert (cycle / "record.json").read_bytes() == before
        return error["detail"]

    task_checkpoint = json.loads((candidate / "record.json").read_bytes())["checkpoint_digest"]
    assert "top-level checkpoint_digest" in refused_assessment(task_checkpoint)
    result = command(capsys, "assess", "--candidate", candidate, "--cycle", cycle,
                     "--checkpoint", start["checkpoint_digest"])
    assert result["baseline"]["controls"] == result["candidate"]["controls"]
    assert result["candidate"]["passed"] == 1 and result["decision"] is None
    assert result["status"] == "awaiting_decision"
    assert "already assessed" in refused_assessment(start["checkpoint_digest"])
    assert "already assessed" in refused_assessment(result["checkpoint_digest"])
    assert result["assessment"] == {"fewer_failed_checks": 1, "all_protected_checks_passed": True}
    before = (candidate / "record.json").read_bytes()
    command(capsys, "decide", "--cycle", cycle, "--checkpoint", start["checkpoint_digest"],
            "--outcome", "accept", "--reason", "Stale click", code=2)
    closed = command(capsys, "decide", "--cycle", cycle, "--checkpoint", result["checkpoint_digest"],
                     "--outcome", "accept", "--reason", "The original assertion now passes")
    assert closed["decision"]["outcome"] == "accept" and not closed["execution_authorized"]
    reopened = command(capsys, "show", "--cycle", cycle)
    assert saved(reopened) == closed and reopened["evidence"]["confirmed"]
    command(capsys, "decide", "--cycle", cycle, "--checkpoint", closed["checkpoint_digest"],
            "--outcome", "reject", "--reason", "Duplicate decision", code=2)
    next_cycle = command(capsys, "propose", "--baseline", baseline, "--change", SOURCE,
                         "--proposal", "Evaluate a second possible correction", "--cycle", tmp_path / "next",
                         "--previous", cycle)
    assert next_cycle["previous"]["checkpoint_digest"] == closed["checkpoint_digest"]
    assert (candidate / "record.json").read_bytes() == before


@pytest.mark.parametrize("outcome", ["revise", "reject"])
def test_failed_candidate_leaves_human_options_open(project, tmp_path, outcome):
    baseline = capture(project, tmp_path / "baseline", 4)
    cycle = tmp_path / "cycle"
    opened = improvement.propose(cycle, baseline, [SOURCE], "Correct the calculation")
    with pytest.raises(ValueError, match="Acceptance requires"):
        improvement.update(cycle, opened["checkpoint_digest"], decision="accept", reason="No evidence")
    candidate = capture(project, tmp_path / "candidate", 5)
    viewed = improvement.update(cycle, opened["checkpoint_digest"], candidate=candidate)
    with pytest.raises(ValueError, match="Acceptance requires"):
        improvement.update(cycle, viewed["checkpoint_digest"], decision="accept", reason="Reported fixed")
    completed = improvement.update(cycle, viewed["checkpoint_digest"], decision=outcome, reason="Still fails")
    assert completed["decision"]["outcome"] == outcome


def test_changed_assertion_unexecuted_run_and_tampered_artifact_refused(project, tmp_path):
    baseline = capture(project, tmp_path / "before", 4)
    opened = improvement.propose(tmp_path / "cycle", baseline, [SOURCE], "Correct the calculation")
    with pytest.raises(ValueError, match="implementation files"):
        improvement.propose(tmp_path / "bad-cycle", baseline, [TEST], "Change the assertion")
    key = opened["checkpoint_digest"]
    with pytest.raises(ValueError, match="completed"):
        improvement.update(tmp_path / "cycle", key, candidate=capture(project, tmp_path / "draft", 42, accept=False))
    put(project, TEST, "from demo.logic import answer\ndef test_answer():\n    assert answer() == 5\n")
    candidate = capture(project, tmp_path / "wrong-assertion", 5)
    with pytest.raises(ValueError, match="protected"):
        improvement.update(tmp_path / "cycle", key, candidate=candidate)
    (candidate / "pytest.json").write_text('{"passed": 1}')
    with pytest.raises(ValueError, match="artifact changed"):
        improvement.update(tmp_path / "cycle", key, candidate=candidate)
    assert improvement.inspect(tmp_path / "cycle")["checkpoint_digest"] == key


def test_call_exception_is_measured_and_setup_failure_is_refused(project, tmp_path):
    put(project, TEST, "from demo.logic import answer\ndef test_answer():\n"
                       "    if answer() != 42:\n        raise ValueError('unexpected value')\n")
    baseline = capture(project, tmp_path / "call-error", 4)
    opened = improvement.propose(tmp_path / "cycle", baseline, [SOURCE], "Handle the wrong value")
    assert opened["baseline"]["failed"] == 1
    put(project, TEST, "import pytest\nfrom demo.logic import answer\n"
                       "@pytest.fixture\ndef required():\n    raise ValueError('setup failed')\n"
                       "def test_answer(required):\n    assert answer() == 42\n")
    setup = capture(project, tmp_path / "setup-error", 4)
    with pytest.raises(ValueError, match="call phase"):
        improvement.propose(tmp_path / "unmeasured", setup, [SOURCE], "Investigate the result")


def test_skipped_candidate_names_the_incomplete_checks(project, tmp_path, capsys):
    put(project, TEST, 'import pytest\nfrom demo.logic import answer\n\n'
                       'def test_answer():\n    assert answer() in (42, 43)\n\n'
                       'def test_exact():\n    if answer() == 43:\n'
                       '        pytest.skip("value unavailable")\n    assert answer() == 42\n')
    baseline = capture(project, tmp_path / "baseline", 4)
    cycle = tmp_path / "cycle"
    opened = command(capsys, "propose", "--cycle", cycle, "--baseline", baseline,
                     "--change", SOURCE, "--proposal", "Return the complete value")
    candidate = capture(project, tmp_path / "incomplete", 43)
    report = json.loads((candidate / "pytest.json").read_bytes())
    assert (report["passed"], report["failed"], report["skipped"], report["calls"]) == (1, 0, 1, 2)

    before = (cycle / "record.json").read_bytes()
    error = command(capsys, "assess", "--cycle", cycle, "--candidate", candidate,
                    "--checkpoint", opened["checkpoint_digest"], code=2)
    assert "1 skipped, 0 deselected" in error["detail"]
    assert "capture the Test again in a fresh task directory" in error["detail"]
    assert (cycle / "record.json").read_bytes() == before
    shown = command(capsys, "show", "--cycle", cycle)
    if "evidence" in shown:
        assert shown.pop("evidence") == {
            "confirmed": True, "baseline": {"confirmed": True, "unlisted_files": [], "unlisted_count": 0},
            "candidate": None, "next_action": None}
    assert shown == opened


def test_show_points_back_to_the_proposal_without_creating_a_cycle(tmp_path, capsys):
    folder = tmp_path / "project"
    folder.mkdir()
    result = command(capsys, "show", "--cycle", folder, code=2)
    assert result["status"] == "failed"
    assert "record.json" in result["detail"]
    assert 'top-level "directory"' in result["detail"]
    assert "attune-harness improve propose" in result["detail"]
    assert not list(folder.iterdir())


@pytest.mark.parametrize("side", ["baseline", "candidate"])
def test_show_reports_lost_evidence_until_it_is_restored(assessed, project, tmp_path, capsys, side):
    cycle, runs, record = assessed
    run, aside = runs[side], tmp_path / "aside"
    other = "candidate" if side == "baseline" else "baseline"
    record_bytes = (cycle / "record.json").read_bytes()

    def show(loss, detail=None):
        """Check one reading. A detail means that the evidence on this side is lost."""
        shown = command(capsys, "show", "--cycle", cycle)
        evidence = shown["evidence"]
        assert saved(shown) == record and (cycle / "record.json").read_bytes() == record_bytes, loss
        assert evidence["confirmed"] is evidence[side]["confirmed"] is (detail is None), loss
        assert evidence[other]["confirmed"], loss
        if detail is None:
            assert evidence["next_action"] is None, loss
        else:
            assert detail in evidence[side]["detail"], loss
            assert "Restore the original files" in evidence["next_action"], loss

    show("nothing lost")
    for loss, path, replacement, detail in (
        ("report deleted", run / "pytest.json", None, "Expected regular file"),
        ("report changed", run / "pytest.json", b"{}", "Test artifact changed"),
        ("captured test edited", run / "inputs" / TEST, b"def test_answer():\n    pass\n", "Execution input changed"),
    ):
        original = path.read_bytes()
        path.unlink() if replacement is None else path.write_bytes(replacement)
        show(loss, detail)
        path.write_bytes(original)
        show(f"{loss}, then restored")

    run.rename(aside)
    show("run deleted", "record.json")
    capture(project, run, 43)
    show("run replaced", "no longer holds the run")
    shutil.rmtree(run)
    aside.rename(run)
    show("run restored")


def test_show_names_files_that_the_capture_did_not_record(assessed, capsys):
    cycle, runs, record = assessed
    inputs = runs["candidate"] / "inputs"
    (inputs / "tests/conftest.py").write_text("collect_ignore = []\n")
    evidence = command(capsys, "show", "--cycle", cycle)["evidence"]
    assert evidence["confirmed"] and evidence["baseline"]["unlisted_count"] == 0
    assert evidence["candidate"]["unlisted_files"] == ["tests/conftest.py"]
    assert "before you decide" in evidence["next_action"]
    for number in range(improvement.LISTED):
        (inputs / f"added-{number:02}.txt").write_text("")
    candidate = command(capsys, "show", "--cycle", cycle)["evidence"]["candidate"]
    assert len(candidate["unlisted_files"]) == improvement.LISTED
    assert candidate["unlisted_count"] == improvement.LISTED + 1
    # With the decision made, there is nothing left to hold back.
    improvement.update(cycle, record["checkpoint_digest"], decision="accept", reason="The files are scratch output")
    assert command(capsys, "show", "--cycle", cycle)["evidence"]["next_action"] is None


@pytest.mark.skipif(os.name != "posix", reason="Creating a link needs a separate Windows privilege")
def test_a_link_counts_as_unlisted_even_when_it_points_to_a_folder(tmp_path):
    inputs = tmp_path / "inputs"
    (inputs / "tests").mkdir(parents=True)
    (inputs / "tests/test_logic.py").write_text("")
    (inputs / "helpers").symlink_to(tmp_path, target_is_directory=True)
    assert improvement._unlisted(inputs, {"tests/test_logic.py": {}}) == ["helpers"]


def test_decided_review_opens_after_its_evidence_is_deleted(assessed, capsys):
    cycle, runs, record = assessed
    closed = improvement.update(cycle, record["checkpoint_digest"], decision="accept", reason="The check now passes")
    shutil.rmtree(runs["candidate"])
    shown = command(capsys, "show", "--cycle", cycle)
    assert saved(shown) == closed and shown["evidence"]["confirmed"] is False
    assert shown["evidence"]["next_action"].startswith("Keep the recorded decision.")


def test_the_next_step_for_lost_evidence_works(assessed, tmp_path, capsys):
    cycle, runs, _ = assessed
    shutil.rmtree(runs["candidate"])
    assert "without --previous" in command(capsys, "show", "--cycle", cycle)["evidence"]["next_action"]
    proposal = ("propose", "--baseline", runs["baseline"], "--change", SOURCE, "--proposal", "Try again")
    command(capsys, *proposal, "--cycle", tmp_path / "linked", "--previous", cycle, code=2)
    assert command(capsys, *proposal, "--cycle", tmp_path / "fresh")["status"] == "proposed"


def test_show_reports_scan_error_from_unreadable_directory(assessed, capsys, monkeypatch):
    cycle, runs, _ = assessed

    def failing_walk(_root, *, followlinks=False, onerror=None):
        assert followlinks is False and onerror is not None
        onerror(PermissionError("unreadable inputs subdir"))
        return iter(())

    monkeypatch.setattr(improvement.os, "walk", failing_walk)
    evidence = command(capsys, "show", "--cycle", cycle)["evidence"]
    assert evidence["confirmed"] is False
    assert evidence["candidate"]["confirmed"] is False
    assert "unreadable inputs subdir" in evidence["candidate"]["detail"]


@pytest.mark.skipif(os.name != "posix" or os.geteuid() == 0, reason="POSIX non-root directory permission test")
def test_show_reports_real_unreadable_subdir_inside_inputs(assessed, capsys):
    cycle, runs, _ = assessed
    hidden = runs["candidate"] / "inputs" / "unreadable_dir"
    hidden.mkdir()
    (hidden / "conftest.py").write_text("collect_ignore = []\n")
    hidden.chmod(0o000)
    try:
        evidence = command(capsys, "show", "--cycle", cycle)["evidence"]
        assert evidence["confirmed"] is False
        assert evidence["candidate"]["confirmed"] is False
        assert evidence["baseline"]["confirmed"] is True
    finally:
        hidden.chmod(0o700)


@pytest.mark.skipif(os.name != "posix", reason="Creating a dangling symlink needs a separate Windows privilege")
def test_dangling_symlink_at_recorded_deletion_is_refused(project, tmp_path, capsys):
    import subprocess
    from attune_harness.test_scope import check_copy

    removed_rel = "src/demo/removed.py"
    put(project, removed_rel, "OLD = 1\n")
    subprocess.run(["git", "add", removed_rel], cwd=project, check=True)
    subprocess.run(
        [
            "git",
            "-c", "user.name=Test",
            "-c", "user.email=test@example.com",
            "-c", "commit.gpgsign=false",
            "commit", "-q", "-m", "Add file to delete",
        ],
        cwd=project,
        check=True,
    )
    (project / removed_rel).unlink()

    baseline = capture(project, tmp_path / "baseline", 4)
    cycle = tmp_path / "cycle"
    opened = improvement.propose(cycle, baseline, [SOURCE], "Fix the answer")
    candidate = capture(project, tmp_path / "candidate", 42)
    improvement.update(cycle, opened["checkpoint_digest"], candidate=candidate)

    inputs = candidate / "inputs"
    dangling = inputs / removed_rel
    dangling.symlink_to(tmp_path / "missing-target")

    recorded = improvement.read_task(candidate, for_inspection=True)["request"]["snapshot"]["files"]
    assert recorded[removed_rel] is None
    assert improvement._unlisted(inputs, recorded) == [removed_rel]
    with pytest.raises(ValueError, match="Deleted input reappeared"):
        check_copy({"files": {removed_rel: None}}, inputs)

    evidence = command(capsys, "show", "--cycle", cycle)["evidence"]
    assert evidence["confirmed"] is False
    assert evidence["candidate"]["confirmed"] is False
    assert "Deleted input reappeared" in evidence["candidate"]["detail"]


def _setup_assessed_with_deletion(project, tmp_path):
    """Create an assessed cycle whose snapshot includes a recorded deletion."""
    import subprocess

    removed_rel = "src/demo/removed.py"
    put(project, removed_rel, "OLD = 1\n")
    subprocess.run(["git", "add", removed_rel], cwd=project, check=True)
    subprocess.run(
        [
            "git",
            "-c", "user.name=Test",
            "-c", "user.email=test@example.com",
            "-c", "commit.gpgsign=false",
            "commit", "-q", "-m", "Add file to delete",
        ],
        cwd=project,
        check=True,
    )
    (project / removed_rel).unlink()

    baseline = capture(project, tmp_path / "baseline", 4)
    cycle = tmp_path / "cycle"
    opened = improvement.propose(cycle, baseline, [SOURCE], "Fix the answer")
    candidate = capture(project, tmp_path / "candidate", 42)
    record = improvement.update(cycle, opened["checkpoint_digest"], candidate=candidate)
    return cycle, baseline, candidate, record, removed_rel


def _make_dir_link(link, target, *, junction):
    import subprocess

    if junction:
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(target)],
            check=True,
            capture_output=True,
            text=True,
        )
    else:
        link.symlink_to(target, target_is_directory=True)


def _remove_dir_link(link, *, junction):
    if junction:
        link.rmdir()
    else:
        link.unlink()


def _run_eight_link_cases(project, tmp_path, capsys, monkeypatch, *, junction):
    """Exercise all 8 directory-link/junction and control cases end to end."""
    from pathlib import Path
    from attune_harness import test_scope

    cycle, baseline, candidate, record, removed_rel = _setup_assessed_with_deletion(project, tmp_path)
    inputs = candidate / "inputs"
    recorded = improvement.read_task(candidate, for_inspection=True)["request"]["snapshot"]["files"]
    assert recorded[removed_rel] is None

    cycle_bytes = (cycle / "record.json").read_bytes()
    baseline_bytes = (baseline / "record.json").read_bytes()
    candidate_bytes = (candidate / "record.json").read_bytes()

    real_file_hash = test_scope.file_hash
    real_scandir = os.scandir
    hashed_paths = []
    scanned_paths = []

    def spy_file_hash(path):
        hashed_paths.append(Path(path))
        return real_file_hash(path)

    def spy_scandir(path="."):
        if isinstance(path, (str, os.PathLike)):
            scanned_paths.append(Path(path))
        return real_scandir(path)

    monkeypatch.setattr(test_scope, "file_hash", spy_file_hash)
    monkeypatch.setattr(os, "scandir", spy_scandir)

    def check_show(case_name):
        hashed_paths.clear()
        scanned_paths.clear()
        shown = command(capsys, "show", "--cycle", cycle)
        assert saved(shown) == record, case_name
        assert (cycle / "record.json").read_bytes() == cycle_bytes, case_name
        assert (baseline / "record.json").read_bytes() == baseline_bytes, case_name
        assert (candidate / "record.json").read_bytes() == candidate_bytes, case_name
        assert shown["evidence"]["baseline"]["confirmed"] is True, case_name
        return shown

    def assert_never_scanned(outside_dir, case_name):
        resolved_outside = outside_dir.resolve()
        for scanned in scanned_paths:
            try:
                assert not scanned.resolve().is_relative_to(resolved_outside), (
                    f"{case_name}: traversed external target {scanned}"
                )
            except OSError:
                continue

    # Case 1: Clean unmodified capture (control).
    shown = check_show("case 1: clean control")
    assert shown["evidence"]["confirmed"] is True
    assert shown["evidence"]["candidate"] == {"confirmed": True, "unlisted_files": [], "unlisted_count": 0}
    assert shown["evidence"]["next_action"] is None

    # Case 2: Ordinary added subdirectory + file (control).
    extra_dir = inputs / "extra_dir"
    extra_dir.mkdir()
    (extra_dir / "note.txt").write_text("local scratch\n", encoding="utf-8")
    try:
        shown = check_show("case 2: ordinary added directory")
        assert shown["evidence"]["confirmed"] is True
        assert shown["evidence"]["candidate"] == {
            "confirmed": True,
            "unlisted_files": ["extra_dir/note.txt"],
            "unlisted_count": 1,
        }
        assert "before you decide" in shown["evidence"]["next_action"]
    finally:
        shutil.rmtree(extra_dir)

    # Case 3: Empty added directory junction/link (reported by name, target never scanned).
    empty_outside = tmp_path / "outside_empty"
    empty_outside.mkdir()
    empty_link = inputs / "empty_link"
    _make_dir_link(empty_link, empty_outside, junction=junction)
    try:
        shown = check_show("case 3: empty added link/junction")
        assert shown["evidence"]["confirmed"] is True
        assert shown["evidence"]["candidate"] == {
            "confirmed": True,
            "unlisted_files": ["empty_link"],
            "unlisted_count": 1,
        }
        assert_never_scanned(empty_outside, "case 3")
    finally:
        _remove_dir_link(empty_link, junction=junction)

    # Case 4: Populated added directory junction/link (name only; no external filenames or traversal).
    pop_outside = tmp_path / "outside_populated"
    (pop_outside / "nested").mkdir(parents=True)
    (pop_outside / "outside_secret.txt").write_text("SECRET\n", encoding="utf-8")
    (pop_outside / "nested/outside_child.py").write_text("HIDDEN = 1\n", encoding="utf-8")
    pop_link = inputs / "pop_link"
    _make_dir_link(pop_link, pop_outside, junction=junction)
    try:
        shown = check_show("case 4: populated added link/junction")
        assert shown["evidence"]["confirmed"] is True
        assert shown["evidence"]["candidate"] == {
            "confirmed": True,
            "unlisted_files": ["pop_link"],
            "unlisted_count": 1,
        }
        serialized = json.dumps(shown)
        assert "outside_secret.txt" not in serialized
        assert "outside_child.py" not in serialized
        assert_never_scanned(pop_outside, "case 4")
    finally:
        _remove_dir_link(pop_link, junction=junction)

    # Cases 5 & 6: Populated and dangling directory junction/link at a recorded deletion.
    del_outside = tmp_path / "outside_deleted_target"
    del_outside.mkdir()
    (del_outside / "outside_deleted_secret.txt").write_text("SECRET\n", encoding="utf-8")
    del_link = inputs / removed_rel
    _make_dir_link(del_link, del_outside, junction=junction)
    try:
        # Case 6: Populated junction/link at recorded deletion.
        shown = check_show("case 6: populated link/junction at recorded deletion")
        assert shown["evidence"]["confirmed"] is False
        assert shown["evidence"]["candidate"]["confirmed"] is False
        assert "Deleted input reappeared" in shown["evidence"]["candidate"]["detail"]
        # Rejected during pre-hash verification before any file_hash call on candidate.
        assert not any(p.is_relative_to(inputs) for p in hashed_paths)
        assert_never_scanned(del_outside, "case 6")
        assert improvement._unlisted(inputs, recorded) == [removed_rel]

        # Case 5: Dangling junction/link at recorded deletion (remove target).
        shutil.rmtree(del_outside)
        shown = check_show("case 5: dangling link/junction at recorded deletion")
        assert shown["evidence"]["confirmed"] is False
        assert shown["evidence"]["candidate"]["confirmed"] is False
        assert "Deleted input reappeared" in shown["evidence"]["candidate"]["detail"]
        assert not any(p.is_relative_to(inputs) for p in hashed_paths)
        assert improvement._unlisted(inputs, recorded) == [removed_rel]
    finally:
        _remove_dir_link(del_link, junction=junction)

    # Case 7: Substituted `tests` subdirectory junction/link pointing to an
    # external directory containing an identical copy of tests/test_logic.py.
    saved_tests = candidate / "tests_aside"
    outside_tests = tmp_path / "outside_tests"
    shutil.copytree(inputs / "tests", outside_tests)
    (outside_tests / "outside_extra.txt").write_text("SECRET\n", encoding="utf-8")
    (inputs / "tests").rename(saved_tests)
    _make_dir_link(inputs / "tests", outside_tests, junction=junction)
    try:
        shown = check_show("case 7: substituted tests dir with identical external copy")
        assert shown["evidence"]["confirmed"] is False
        assert shown["evidence"]["candidate"]["confirmed"] is False
        assert "symlink or junction: tests" in shown["evidence"]["candidate"]["detail"]
        # Pre-hash rejection must prevent hashing any file inside candidate inputs or outside_tests.
        assert not any(p.is_relative_to(inputs) for p in hashed_paths)
        assert not any(p.is_relative_to(outside_tests) for p in hashed_paths)
        assert "outside_extra.txt" not in json.dumps(shown)
        assert_never_scanned(outside_tests, "case 7")
        assert "tests" in improvement._unlisted(inputs, recorded)
        assert not any("outside_extra.txt" in item for item in improvement._unlisted(inputs, recorded))
    finally:
        _remove_dir_link(inputs / "tests", junction=junction)
        saved_tests.rename(inputs / "tests")

    # Case 8: Substituted `inputs` root junction/link pointing to an identical
    # external capture copy.
    saved_inputs = candidate / "inputs_aside"
    outside_inputs = tmp_path / "outside_inputs"
    shutil.copytree(inputs, outside_inputs)
    (outside_inputs / "outside_root_secret.txt").write_text("SECRET\n", encoding="utf-8")
    inputs.rename(saved_inputs)
    _make_dir_link(inputs, outside_inputs, junction=junction)
    try:
        shown = check_show("case 8: substituted inputs root with identical external copy")
        assert shown["evidence"]["confirmed"] is False
        assert shown["evidence"]["candidate"]["confirmed"] is False
        assert "symlink" in shown["evidence"]["candidate"]["detail"]
        assert not any(p.is_relative_to(inputs) for p in hashed_paths)
        assert not any(p.is_relative_to(outside_inputs) for p in hashed_paths)
        assert "outside_root_secret.txt" not in json.dumps(shown)
        assert_never_scanned(outside_inputs, "case 8")
        with pytest.raises(ValueError, match="symlink or junction"):
            improvement._unlisted(inputs, recorded)
    finally:
        _remove_dir_link(inputs, junction=junction)
        saved_inputs.rename(inputs)


@pytest.mark.skipif(sys.platform != "win32", reason="Native Windows NTFS directory junction test")
def test_native_windows_junction_cases(project, tmp_path, capsys, monkeypatch):
    _run_eight_link_cases(project, tmp_path, capsys, monkeypatch, junction=True)


@pytest.mark.skipif(os.name != "posix", reason="POSIX directory symlink companion test")
def test_posix_directory_link_substitution_and_junction_branch(project, tmp_path, capsys, monkeypatch):
    from pathlib import Path
    from attune_harness import test_scope

    _run_eight_link_cases(project, tmp_path, capsys, monkeypatch, junction=False)

    # Also verify the Path.is_junction() branches directly on POSIX hosts.
    fake_root = tmp_path / "fake_inputs"
    (fake_root / "tests").mkdir(parents=True)
    (fake_root / "tests/test_logic.py").write_text("x = 1\n", encoding="utf-8")
    (fake_root / "junc_dir").mkdir()
    (fake_root / "junc_dir/secret.txt").write_text("SECRET\n", encoding="utf-8")

    real_is_junction = Path.is_junction
    fake_junctions = {(fake_root / "junc_dir").resolve()}
    monkeypatch.setattr(
        Path,
        "is_junction",
        lambda self: self.resolve() in fake_junctions or real_is_junction(self),
    )
    assert improvement._unlisted(fake_root, {"tests/test_logic.py": {}}) == ["junc_dir"]

    fake_junctions.add((fake_root / "tests").resolve())
    called = []
    monkeypatch.setattr(test_scope, "file_hash", lambda path: called.append(path) or "deadbeef")
    with pytest.raises(ValueError, match="symlink or junction: tests"):
        test_scope.check_copy({"files": {"tests/test_logic.py": {"sha256": "deadbeef"}}}, fake_root)
    assert called == []


