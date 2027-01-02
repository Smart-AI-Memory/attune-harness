"""Bounded GUI adapter for existing draft intake and live owner decisions.

This adapter has no dispatch path. Retained forms are evidence; only this
process's live collectors can consume a browser response.
"""

import asyncio
import secrets

from .task_contract import PROFILE as ASSESSMENT_PROFILE, read_task
from .task_policies import assessment_inspection
from .work_accept import WorkAcceptance
from .work_contract import PROFILE, check_work_fresh, missing_information
from .work_decisions import require_current_decision, retain_questions
from .work_runtime import answer_planning, planning_questions
from .recovery import UnresolvedOperation
from .command_environment import annotate, selected_configurations


GUI_ACTIONS = {"approve_task", "redo_task"}


class Decisions:
    """Used serially by the companion's single HTTP request thread."""

    def __init__(self, tasks):
        self.tasks = {secrets.token_urlsafe(16): path for path in tasks}
        self.live = {}
        self.loop = asyncio.new_event_loop()

    def close(self):
        self.live.clear()
        self.loop.close()

    def _record(self, task, *, for_inspection=False):
        if not isinstance(task, str) or task not in self.tasks:
            raise ValueError("Unknown registered task")
        path = self.tasks[task]
        if path.resolve() != path or not path.is_dir():
            raise ValueError(
                "The registered task directory is unavailable. "
                "Restore the original task directory to its original location, then click Refresh forms."
            )
        return read_task(path, for_inspection=for_inspection)

    @staticmethod
    def _draft(record):
        if record["task_profile"] != PROFILE or record["status"] != "draft":
            raise ValueError("Only feature-work drafts support GUI decisions")
        if "planning" in record or "build" in record:
            raise ValueError("Resolve or stage the saved run before opening a decision")
        check_work_fresh(record)

    @staticmethod
    def _draft_heading(record):
        return ("Draft saved — more answers needed" if missing_information(record["request"])
                else "Draft saved — ready for review")

    @staticmethod
    def _draft_next_step(record):
        return ("Continue form" if missing_information(record["request"])
                else "Review your answers")

    @staticmethod
    def _saved_request(record):
        """Project retained intent for inspection; never open a decision or grant."""
        request = record["request"]
        try:
            check_work_fresh(record)
            fresh, note = True, ""
        except (ValueError, OSError, UnresolvedOperation) as exc:
            fresh, note = False, str(exc)
        return {"task_id": request["task_id"], "revision": request["revision"],
                "checkpoint": record["checkpoint_digest"], "intent": request["intent"],
                "choices": request["choices"], "authoring": request["authoring"],
                "fresh": fresh, "freshness_note": note,
                "accepted": record["acceptance"] is not None}

    def inspect(self):
        result = []
        for position, task in enumerate(self.tasks, start=1):
            try:
                record = self._record(task, for_inspection=True)
                item = {"task": task, "checkpoint": record["checkpoint_digest"],
                        "label": record.get("request", {}).get("intent", {}).get("goal") or "Unfinished draft",
                        "status": record["status"], "heading": "Saved task", "available": False}
                if record["task_profile"] == PROFILE:
                    item["saved_request"] = self._saved_request(record)
                if record["task_profile"] != PROFILE:
                    item["label"] = f"Task {position} in the launch command"
                    item["note"] = ("Browser forms require a feature-work task. "
                                    "Run attune-harness status with the directory from "
                                    f"--task number {position}.")
                elif record["status"] == "accepted":
                    item["heading"] = "Intent accepted"
                    item["note"] = "Intake and intent review are complete. No further intent form is needed; execution remains separate."
                    if not item["saved_request"]["fresh"]:
                        item["heading"] = "Accepted intent — inputs changed"
                        item["note"] = "This saved acceptance is historical. Inspect changed inputs before continuing; execution remains separate."
                else:
                    if record["task_profile"] == PROFILE and record["status"] == "draft":
                        item["heading"] = "Draft saved"
                    try:
                        self._draft(record)
                        item["available"] = True
                        item["heading"] = self._draft_heading(record)
                        next_step = self._draft_next_step(record)
                        item["note"] = ("More answers are needed before intent review."
                                        if next_step == "Continue form"
                                        else "Your answers are ready for intent review.")
                        item["action_label"] = next_step
                        item["action_tip"] = ("Answer the remaining questions."
                                              if next_step == "Continue form"
                                              else "Review your answers, then choose whether to accept this intent.")
                    except (ValueError, OSError, UnresolvedOperation) as exc:
                        item["note"] = str(exc)
                if (record["task_profile"] == ASSESSMENT_PROFILE
                        and record["status"] in ("accepted", "completed", "paused", "cancelled")):
                    item["heading"] = f"{record['status'].capitalize()} assessment"
                    item["label"] = f"Task ID: {record['request']['task_id']}"
                elif record["task_profile"] == ASSESSMENT_PROFILE and record["status"] == "running":
                    view = assessment_inspection(record)
                    item["status"] = view["status"]
                    item["heading"] = f"{view['status'].capitalize()} assessment"
                    item["label"] = f"Task ID: {record['request']['task_id']}"
                    item["note"] = f"{view['inspection_note']} {item['note']}"
                item = annotate(item, selected_configurations(record))
            except (ValueError, OSError) as exc:
                item = {"task": task, "label": "Unavailable saved task", "heading": "Saved task unavailable", "available": False,
                        "status": "unavailable", "note": str(exc)}
            result.append(item)
        return result

    @staticmethod
    def _view(view):
        if (not isinstance(view, str) or not 32 <= len(view) <= 128
                or not view.isascii() or not all(c.isalnum() or c in '-_' for c in view)):
            raise ValueError("Invalid browser view identity")

    def open(self, task, checkpoint, *, replace=True, view=None):
        if type(replace) is not bool:
            raise ValueError("Form replacement must be an explicit boolean")
        if view is not None:
            self._view(view)
        record = self._record(task)
        self._draft(record)
        if checkpoint != record["checkpoint_digest"]:
            raise ValueError("Task changed; refresh before opening its decision")
        if not replace and task in self.live:
            raise ValueError("A form is already open for this task. Reopening replaces it.")
        # One live decision per task. A second tab invalidates the first even
        # if retaining an identical question form produces the same digest.
        self.live.pop(task, None)
        shown = planning_questions(self.tasks[task])
        bridge = None
        blocking_reasons = []
        if shown["missing"]:
            decision = retain_questions(record, shown)
        else:
            supported = [c["control"] for c in record["request"].get("effects", {}).get("checks", [])]
            bridge = WorkAcceptance(self.tasks[task], supported_controls=supported)
            opened = self.loop.run_until_complete(bridge.open())
            # Project the exact retained owner receipts; never rerun readiness here.
            blocking_reasons = [receipt.detail for receipt in opened.record.state.lifecycle_receipts
                                if receipt.state in {"BLOCKED", "REVISE", "CHAIR_REQUIRED"}]
            decision = bridge.decision
        identity = secrets.token_urlsafe(24)
        self.live[task] = (identity, checkpoint, decision, bridge, view, blocking_reasons)
        return self._presentation(task, record)

    def restore(self, task, checkpoint, decision, view):
        """Inspect this view's current collector without replacing or consuming it."""
        self._view(view)
        record = self._record(task)
        self._draft(record)
        live = self.live.get(task)
        if (not live or (decision, checkpoint) != live[:2] or view != live[4]
                or checkpoint != record["checkpoint_digest"]):
            raise ValueError("Form recovery expired or belongs to another view; deliberately reopen")
        require_current_decision(record, live[2]["digest"])
        return self._presentation(task, record)

    def _presentation(self, task, record):
        identity, checkpoint, decision, bridge, _, blocking_reasons = self.live[task]
        # Browser never supplies an owner binding or a path. The live bridge
        # retains its response template server-side, exactly as displayed.
        display = {k: v for k, v in decision["display"].items() if k != "response_template"}
        if bridge is not None:
            display["actions"] = [a for a in display["actions"] if a["id"] in GUI_ACTIONS]
        request = record["request"]
        assignments = [{"role": item["role"], "participant": item["participant"]}
                       for item in request["assignments"]]
        return annotate({"task": task, "checkpoint": checkpoint, "decision": identity, "display": display,
                "summary": {"intent": request["intent"], "choices": request["choices"],
                            "authoring": request["authoring"], "effects": request.get("effects"),
                            "assignments": assignments, "blocking_reasons": blocking_reasons}}, selected_configurations(record))

    def submit(self, task, checkpoint, decision, response):
        record = self._record(task)
        self._draft(record)
        live = self.live.get(task)
        if not live or (decision, checkpoint) != live[:2] or checkpoint != record["checkpoint_digest"]:
            raise ValueError("Decision expired or changed.")
        # Submission attempts are single-use, including uncertain writes.
        # Never replay after a failed collection or a lost HTTP response.
        self.live.pop(task)
        _, _, saved, bridge, _, _ = live
        require_current_decision(record, saved["digest"])
        if not isinstance(response, dict):
            raise ValueError("Decision response must be an object")
        if bridge is None:
            if set(response) != {"answers"} or not isinstance(response["answers"], dict) or not any(
                value is not None and value != "" for value in response["answers"].values()
            ):
                raise ValueError("Supply at least one answer, then reopen to continue")
            saved = answer_planning(self.tasks[task], {"schema_version": 1, "checkpoint_digest": checkpoint,
                                                     "answers": response["answers"]})
            message = "Answers saved. Continue with the remaining questions or review the current intent."
            heading = self._draft_heading(saved)
        else:
            if set(response) != {"action", "confirmed"} or type(response["confirmed"]) is not bool:
                raise ValueError("Choose an action from the displayed decision")
            actions = {action["id"] for action in saved["display"]["actions"]} & GUI_ACTIONS
            if not isinstance(response["action"], str) or response["action"] not in actions:
                raise ValueError("Action is not available in the displayed decision")
            _, accepted = self.loop.run_until_complete(bridge.collect(
                {**saved["display"]["response_template"], **response}
            ))
            message = ("Intent accepted. Implementation and paid dispatch are not authorized by this decision."
                       if accepted is not None else "Response recorded; work remains unaccepted. Review the current answers before deciding.")
            heading = "Intent accepted" if accepted is not None else self._draft_heading(record)
        return {"message": message, "heading": heading}
