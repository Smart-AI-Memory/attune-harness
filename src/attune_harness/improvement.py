"""Review an explicit proposal against two local captured pytest runs."""

import os
from pathlib import Path, PurePosixPath

from .review_contract import bounded_text, digest, fields
from .review_store import RunStore, read_record
from .task_contract import read_task, safe_storage
from .test_change import PROFILE
from .test_execution import observe, validate_artifacts
from .test_scope import check_copy, relative_path

LISTED = 20  # How many unlisted paths to print. unlisted_count is always complete.


def _measurement(directory, change):
    """Read retained task evidence, including the worker output and captured files."""
    directory = safe_storage(directory)
    task = read_task(directory, for_inspection=True)
    if task["task_profile"] != PROFILE or task["status"] != "completed":
        raise ValueError("Use a completed captured pytest task")
    request = task["request"]
    snapshot = request["snapshot"]
    selection = request["selection"]
    result = task["execution"].get("result", {})
    events = task["execution"]["events"]
    if len(events) != 1 or events[0].get("result") != result or events[0]["state"] != "completed":
        raise ValueError("Test execution lacks a matching completed event")
    artifacts = result.get("artifacts", [])
    if sorted(a["path"] for a in artifacts) != ["pytest.json", "stderr.txt", "stdout.txt"]:
        raise ValueError("The captured run requires its three original artifacts")
    validate_artifacts(directory, result)
    copied = directory / "inputs"
    safe_storage(copied)
    check_copy(snapshot, copied)
    worker = observe(directory / "pytest.json", request, copied)
    if not worker or {k: v for k, v in worker.items() if k != "module_origins"} != result["pytest"]:
        raise ValueError("The saved result disagrees with the pytest observer")
    if worker["skipped"] or worker["deselected"]:
        raise ValueError(
            f'Review requires every selected check: {worker["skipped"]} skipped, '
            f'{worker["deselected"]} deselected. '
            'Keep the protected tests and settings, resolve the incomplete checks, '
            'and capture the Test again in a fresh task directory.'
        )
    outcome = result.get("outcome")
    expected = "failed" if worker["failed"] else "passed"
    if (outcome != expected or not result.get("output_complete") or not worker["session_started"]
            or worker["collect_only"] or any(worker[k] for k in ("setup_errors", "collection_errors"))
            or not worker["collected"] or len(set(worker["collected"])) != len(worker["collected"])
            or worker["calls"] != len(worker["collected"]) or worker["calls"] != worker["passed"] + worker["failed"]
            or worker["exit_code"] != int(expected == "failed")
            or result["process"]["returncode"] != worker["exit_code"]):
        raise ValueError("Use a completed pytest run in which every selected test reached its call phase")
    files = snapshot["files"]
    test_root = PurePosixPath(selection["test_root"])
    origins = set(worker["module_origins"].values())
    for name in change:
        path = PurePosixPath(relative_path(name))
        if (not files.get(name) or name not in selection["changed_files"] or path.suffix != ".py"
                or path.is_relative_to(test_root) or path.name == "conftest.py"
                or path.name.startswith("test_") or path.name.endswith("_test.py")):
            raise ValueError("Name changed Python implementation files outside the protected tests")
        if str(copied / name) not in origins:
            raise ValueError("The observer must see each proposed implementation file imported from the capture")
    fixed = {name: info for name, info in files.items() if name not in change}
    controls = {"protected_files": digest(fixed), "test_root": selection["test_root"],
                "selected": selection["selected"], "collected": sorted(worker["collected"]),
                "runner": request["runner"], "pytest_version": worker["pytest_version"], "python": worker["python"]}
    return {"directory": str(directory), "task_id": request["task_id"], "checkpoint": task["checkpoint_digest"],
            "project": request["project_root"], "snapshot": digest(snapshot), "controls": digest(controls),
            "selected_tests": selection["selected"], "captured_head": snapshot["head"],
            "implementation": {name: files[name]["sha256"] for name in change}, "observed": outcome,
            "collected": len(worker["collected"]), "passed": worker["passed"], "failed": worker["failed"],
            "artifacts": artifacts}


def inspect(directory):
    directory = safe_storage(directory)
    if (directory / "record.json").is_symlink():
        raise ValueError("Improvement record cannot be a symlink")
    record = read_record(directory)
    fields(record, ("schema_version", "operation", "directory", "proposal", "change", "baseline",
                    "candidate", "assessment", "status", "decision", "previous",
                    "execution_authorized", "recovery", "checkpoint_digest"))
    if (record["operation"] != "improvement" or record["directory"] != str(directory)
            or record["recovery"] != {"profile": {"kind": "improvement", "version": 1}}
            or record["execution_authorized"] is not False):
        raise ValueError("Open the original improvement directory")
    expected = "proposed" if record["candidate"] is None else "awaiting_decision"
    if record["decision"] is not None:
        expected = "decided"
    if record["status"] != expected:
        raise ValueError("The retained improvement stage disagrees with the decision")
    return record


def _unlisted(copied, recorded):
    """Paths in a run's inputs that its capture never recorded. A link or junction counts without traversal."""
    def fail(error):
        raise error

    if copied.is_symlink() or copied.is_junction():
        raise ValueError(f"Execution input tree cannot be a symlink or junction: {copied}")

    present = {name for name, info in recorded.items() if info is not None}
    found = set()
    for root, dirs, files in os.walk(copied, followlinks=False, onerror=fail):
        base = Path(root)
        keep = []
        for name in dirs:
            entry = base / name
            if entry.is_symlink() or entry.is_junction():
                found.add(entry.relative_to(copied).as_posix())
            else:
                keep.append(name)
        dirs[:] = keep
        for name in files:
            found.add((base / name).relative_to(copied).as_posix())
    return sorted(found - present)


def _current_evidence(saved, change):
    """Measure one captured run again and report whether it still supports the saved comparison.

    Lost evidence is a result here, not a refusal: the reader has to see which run changed and why.
    """
    directory = Path(saved["directory"])
    try:
        current = _measurement(directory, change)
        recorded = read_task(directory, for_inspection=True)["request"]["snapshot"]["files"]
        unlisted = _unlisted(directory / "inputs", recorded)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return {"confirmed": False, "detail": str(exc)}
    if current != saved:
        return {"confirmed": False, "detail": "This folder no longer holds the run that the review measured"}
    return {"confirmed": True, "unlisted_files": unlisted[:LISTED], "unlisted_count": len(unlisted)}


def reopen(directory):
    """Read a cycle back: the saved record, plus what its evidence shows now. Writes nothing."""
    record = inspect(directory)
    runs = {side: _current_evidence(record[side], record["change"]) if record[side] else None
            for side in ("baseline", "candidate")}
    measured = [run for run in runs.values() if run]
    confirmed = all(run["confirmed"] for run in measured)
    next_action = None
    if record["decision"] is not None:
        if not confirmed:
            next_action = ("Keep the recorded decision. To check its evidence again, "
                           "restore the original files.")
    elif not confirmed:
        next_action = ("Restore the original files, then run attune-harness improve show again. "
                       "If you cannot restore them, start a new cycle without --previous.")
    elif any(run["unlisted_count"] for run in measured):
        next_action = "Find out where the unlisted files came from before you decide."
    return {**record, "evidence": {"confirmed": confirmed, **runs, "next_action": next_action}}


def propose(directory, baseline, change, proposal, previous=None):
    bounded_text(proposal, "proposal")
    if not change or len(change) > 64 or len(set(change)) != len(change):
        raise ValueError("Name 1 to 64 distinct implementation files")
    changes = sorted(change)
    evidence = _measurement(baseline, changes)
    if evidence["observed"] != "failed":
        raise ValueError("The baseline must include a failed pytest call")
    directory = safe_storage(directory)
    if directory.is_relative_to(Path(evidence["project"])) or directory.is_relative_to(Path(evidence["directory"])):
        raise ValueError("Use a fresh cycle directory outside the project and its captured run")
    parent = None
    if previous is not None:
        prior = inspect(previous)
        if directory.is_relative_to(Path(prior["directory"])):
            raise ValueError("Keep the new cycle outside the previous cycle")
        if prior["decision"] is None:
            raise ValueError("The preceding improvement cycle needs an explicit decision")
        parent = {key: prior[key] for key in ("directory", "checkpoint_digest", "decision")}
    record = {"schema_version": 1, "operation": "improvement", "directory": str(directory),
              "proposal": proposal, "change": changes, "baseline": evidence, "candidate": None,
              "status": "proposed", "assessment": None, "decision": None,
              "previous": parent, "execution_authorized": False,
              "recovery": {"profile": {"kind": "improvement", "version": 1}}}
    store = RunStore(directory)
    with store.lease():
        store.save(record)
    return record


def update(directory, checkpoint, *, candidate=None, decision=None, reason=None):
    directory = safe_storage(directory)
    store = RunStore(directory, existing=True)
    with store.lease():
        record = inspect(directory)
        reopen = "Run attune-harness improve show --cycle PATH with your original cycle folder."
        assessed = f"This proposal was already assessed. {reopen} Review the saved comparison."
        if checkpoint != record["checkpoint_digest"] or record["decision"] is not None:
            if candidate is not None and record["decision"] is None:
                if record["candidate"] is not None:
                    raise ValueError(assessed)
                raise ValueError(
                    f"The checkpoint does not match this proposal. {reopen} "
                    "Check the folder, proposal and change. If they match and the status is proposed, "
                    "use the top-level checkpoint_digest from that review for assessment."
                )
            raise ValueError("Reopen the current undecided checkpoint")
        baseline = record["baseline"]
        if _measurement(Path(baseline["directory"]), record["change"]) != baseline:
            raise ValueError("Baseline evidence changed after the proposal")
        if candidate is not None:
            if record["candidate"] is not None:
                raise ValueError(assessed)
            measured = _measurement(candidate, record["change"])
            if (measured["task_id"] == baseline["task_id"] or measured["project"] != baseline["project"]
                    or measured["implementation"] == baseline["implementation"]):
                raise ValueError("Use a distinct captured implementation from the same project")
            if measured["controls"] != baseline["controls"]:
                raise ValueError("The protected inputs, test selection, or runner changed")
            record["candidate"] = measured
            record["status"] = "awaiting_decision"
            record["assessment"] = {"fewer_failed_checks": baseline["failed"] - measured["failed"],
                                    "all_protected_checks_passed": measured["observed"] == "passed"}
        else:
            if decision not in ("accept", "revise", "reject"):
                raise ValueError("Choose accept, revise, or reject")
            bounded_text(reason, "decision reason")
            measured = record["candidate"]
            if measured and _measurement(Path(measured["directory"]), record["change"]) != measured:
                raise ValueError("Candidate evidence changed after assessment")
            if decision == "accept" and (not measured or measured["observed"] != "passed"):
                raise ValueError("Acceptance requires the same protected tests to pass on the candidate")
            record["decision"] = {"outcome": decision, "reason": reason, "reviewed_checkpoint": checkpoint}
            record["status"] = "decided"
        store.save(record)
    return record
