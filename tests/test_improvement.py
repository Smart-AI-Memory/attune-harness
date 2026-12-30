"""# qualify: platform — improvement decisions use actual captured pytest outcomes."""

import json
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


def test_real_measurements_decision_reopen_and_new_cycle(project, tmp_path, capsys):
    baseline = capture(project, tmp_path / "before", 4)
    cycle = tmp_path / "review"
    start = command(capsys, "propose", "--baseline", baseline, "--change", SOURCE,
                    "--proposal", "Return the complete value", "--cycle", cycle)
    assert start["baseline"]["failed"] == 1 and start["decision"] is None
    candidate = capture(project, tmp_path / "after", 42)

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
    assert result["assessment"] == {"fewer_failed_checks": 1, "all_protected_checks_passed": True}
    before = (candidate / "record.json").read_bytes()
    command(capsys, "decide", "--cycle", cycle, "--checkpoint", start["checkpoint_digest"],
            "--outcome", "accept", "--reason", "Stale click", code=2)
    closed = command(capsys, "decide", "--cycle", cycle, "--checkpoint", result["checkpoint_digest"],
                     "--outcome", "accept", "--reason", "The original assertion now passes")
    assert closed["decision"]["outcome"] == "accept" and not closed["execution_authorized"]
    assert command(capsys, "show", "--cycle", cycle) == closed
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
