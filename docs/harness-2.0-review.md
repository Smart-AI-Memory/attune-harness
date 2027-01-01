# Review Harness 2.0

Use this brief to review the proposed 2.0 experience. Design review can start
now. Record an installed-product verdict after the release coordinator supplies
a candidate commit, wheel, SHA-256, installation instructions and a synthetic
project. Each result belongs to that exact build and host.

## Review assignments

| Reviewer | What to do | What to return |
| --- | --- | --- |
| Independent engineer | Examine the default backend selection, retrieval permissions, evidence binding and decision history. Try to falsify one claim in each area. | A reproducer or source reference for each finding, its impact and the candidate commit. |
| First-time user | Install in a clean environment and work through the three tasks below using the public instructions. | The first point where help was needed, what you expected, what happened and whether you could recover unaided. |
| Windows tester | Repeat the installed tasks on a physical Windows machine, including reopening the project under a path with spaces and Unicode. | Windows build, architecture, Python and shell versions, wheel hash, commands and observed outcomes. |

The evaluator prepares the fixtures and keeps the expected answers. Give the
reviewer only the public instructions, the assigned synthetic project and the
questions. If you help during a first-use trial, record where you intervened.

## Three tasks for the candidate

1. **Use memory without running a service.** Select the supplied local memory
   roots. Retrieve an authorized project fact, correct it, then reopen the
   project in a fresh supported host and retrieve it again. Record the source
   cited and what the host received automatically. Repeat after withdrawing
   the record. Record manual retrieval and automatic startup as separate
   observations. The evaluator places a distinct fact in a second, unauthorized
   project and checks that neither startup nor prompted recall returns it.
   Also try an explicitly selected, unreachable Redis service and record which
   backend handled the request.
2. **Find evidence offline.** Start with no provider key, with external
   networking disabled, and with the base wheel installed. Give a participant
   access to the supplied Markdown corpus through an accepted retrieval task.
   Ask one question that has a source and one that has none. Inspect the
   returned path and content hash. Change the accepted source, then try the
   original request again. Record how Harness handles it and whether any
   provider call occurred. Record optional Voyage behavior as a separate
   observation if that path is included in the review.
3. **Complete an improvement cycle.** Record one reproducible failure and
   the check that will decide success. Test a proposed change using the same
   check, inspect the two results, then record an accept, revise or reject
   decision. Reopen the cycle and locate the evidence that informed that
   decision. In a second cycle, use the retained check to catch a regression.
   The evaluator also supplies a changed check and a candidate that still
   fails. Observe the decision offered, what becomes durable and whether any
   project change took effect without approval.

## Evaluator check for task 3

Use a separate disposable trial after assessment and before any decision.
Set aside the candidate's original `pytest.json`. [Reopen the same cycle](cli-guide.md#review-a-measured-improvement)
with **`improve show`**. Expect `confirmed: false` under `evidence`, and the
missing path in `detail` under `evidence.candidate`. The saved
`all_protected_checks_passed` value describes the earlier comparison. It can
remain true when a report is missing.

The remaining steps check that answer without relying on Harness.
For both `baseline` and `candidate`, locate each `artifacts` entry by its
`path` under that result's `directory`. Compare the file's byte count and
SHA-256 with `bytes` and `sha256`. For each path in `implementation`, compare
the SHA-256 of the captured file under that result's `inputs` folder with
the recorded hash. The working copy can differ from the captured baseline.

Check for extra files, too. Compare the paths under each `inputs` folder
with `request.snapshot.files` in that task's original `record.json`.
A `null` entry records a deletion. Verify that the path is absent. If it
reappears, record the path and withhold the decision. Compare sizes and
hashes only for entries that describe a file.

An unlisted `tests/conftest.py` can affect a rerun even when every listed hash
matches. Confirm that `unlisted_files` under `evidence` names it.
Preserve unexplained files and their paths. Withhold the decision
until you can account for them. Their presence alone doesn't show that the
original run used them.

If a required file is missing or differs, record the path, mark verification
blocked and withhold the decision. Restore the original report and repeat
the checks. Expect `confirmed: true` when you run **`improve show`** again.
Confirm that the cycle's `checkpoint_digest` stayed the same and the
decision is still pending.

## Record the result

For each task, record the host, version, configuration, exact inputs, expected
outcome, observed outcome and evidence location. Mark it passed, failed,
blocked or untested. Distinguish a CLI process from an actual fresh assistant
session. State which network and provider controls were exercised. Preserve a
failed first run alongside any successful retry.

For task 3, verify the captured tests before relying on a saved pass. Record
what **`improve show`** prints under `evidence`. Then check it independently. In a
separate disposable trial, open each result’s `record.json` in its task
directory. For each entry in `request.snapshot.files`, check its path under
that directory’s `inputs` folder. If the entry records a file, compare its
recorded `size` in bytes and `sha256`. If the entry is `null`, verify that
the path is absent; it records a deletion. Include the tests even when the
reports and implementation match. If a recorded file is missing or differs,
or a deleted path is present, record the path, mark verification blocked and
withhold the decision. Preserve the original evidence.

Recommend holding the candidate if it exposes an out-of-scope or withdrawn
memory, silently switches away from an explicitly selected backend, calls a
paid provider during the offline journey, presents a changed check as a
comparable pass, or applies a proposed change without the user's decision.
Report a usability block even when the underlying command passes.

For the established fresh-session method, see the
[independent recall protocol](parallel-validation-plan.md#s3h7-prove-fresh-session-recall-without-inherited-answers).
