# Trustworthy evidence, smaller package

**Status: draft. Patrick authorized T1 on December 27, 2026. T2 to T4 wait for
his approval.** Written against `main` at [`1458216`][main], three days after the
1.10.0 release.

This spec fixes a misleading result in the published 1.10.0 and tests the checks
behind it. It then removes two things Harness no longer needs: a finished
experiment that still runs in CI, and a reviewer that no command reaches.

The [tasks file](tasks.md) holds the same four tasks in the format that
**`plan`** imports.

## Outcome

1. **`improve show`** tells you when the evidence behind a review is missing or
   has changed.
2. Every refusal in **`improve`** has a test that fails if the refusal is
   removed.
3. A dependency update no longer has to repair an experiment that finished in
   October.
4. The base install has five fewer packages, including one of the two that
   block Windows on ARM64.

## Questions for Patrick

**Q1. How does the `improve show` fix ship?**

- Recommended: as 1.10.1, on its own. Anyone who installs 1.10.0 today can get the
  misleading result. T2 to T4 follow in the next minor release.
- Not chosen: waiting for all four tasks, which leaves the problem in the current
  release.

**Q2. Does `show` exit with an error when evidence is lost?**

- Recommended: no. It exits 0 and reports the problem in its output. The CLI guide
  already says that inspections exit 0, even for blocked or stale work
  ([line 784][g784]).
- Not chosen: exit 2. A script would notice sooner, but reading an old review
  would count as a failure.

**Q3. Can someone close a review whose evidence is lost?**

- Recommended: not in this spec. **`improve decide`** refuses every outcome today,
  including `reject`. After T1, `show` names the two ways out.
- Not chosen: allowing `reject`. It closes the review, but adds a new kind of saved
  decision to support.

**Q4. Move the finished experiment, or delete it?**

- Recommended: move it with no content change. `AGENTS.md` says not to delete
  frozen experiments.
- Not chosen: deleting it after tagging. The tree gets smaller, but the rule needs
  an exception.

**Q5. Remove the whole Ollama reviewer, or only `tiktoken`?**

- Recommended: remove both, unless Harness will offer local models.
- Not chosen: keeping the reviewer and dropping only its token counter. The install
  gets the same benefit, but about 520 more source lines stay. All 162 related
  tests passed in a trial of this option.

T1 follows the recommended answers to Q2 and Q3. Q1, Q4 and Q5 are open.
Approving the rest of this spec with these recommendations allows the file moves
in T3, and the deletions and workflow edits in T4. Merges, releases and workflow
runs still need their own approval.

## T1: Report lost evidence in `improve show`

**Problem.** A review compares two captured test runs: the original (`baseline`)
and the proposed fix (`candidate`). `improve show` reads the saved comparison and
never looks at the runs behind it. Delete the candidate's test report, and 1.10.0
still prints `all_protected_checks_passed: true` and exits 0. **`improve decide`**
does look, and refuses the same review.

The CLI guide works around this by asking people to compare hashes by hand and
to run **`status`** on each captured test ([lines 1533–1549][g1533]). The second
check can't confirm the original run. Preparing the candidate changes the
project, so **`status`** reports the original as `blocked` even when nothing is
wrong.

**Change.** `improve show` measures both runs again, as `improve decide` does,
and adds one block to its output:

```json
"evidence": {
  "confirmed": false,
  "baseline": {"confirmed": true, "unlisted_files": [], "unlisted_count": 0},
  "candidate": {
    "confirmed": false,
    "detail": "Expected regular file: /work/candidate-task/pytest.json"
  },
  "next_action": "Restore the original files, then run attune-harness improve show again. If you cannot restore them, start a new cycle without --previous."
}
```

`candidate` is `null` until someone assesses a candidate. The block also names
files in a run's `inputs` folder that the capture never recorded.
An added `conftest.py` can change a rerun, and no command reports it today.

The guide's manual steps then become one instruction: read `evidence`. The
[2.0 review brief][brief] keeps its missing-report trial, but expects `show` to
report the loss.

**Must not change.**

- `show` writes nothing, and every existing key keeps its value.
- **`improve propose`**, **`improve assess`** and **`improve decide`** keep their
  refusals and wording.
- A decided review still opens after its evidence is gone.

**Done when.**

- For each run, tests cover a deleted report, a changed report, an edited
  captured test, a replaced run and a deleted run. All ten cases fail on today's
  `main`.
- The walk in this spec passes from an installed wheel on Linux, macOS and
  Windows.

## T2: Test every refusal in `improve`

**Problem.** `improvement.py` has 23 checks that refuse bad input. With 16 of them
switched off at once, the full suite still passes. In that state,
**`improve decide`** accepts a candidate whose folder now holds a failing run.

| What goes wrong | Refusals with no test, by line in [`improvement.py`][imp] |
|---|---|
| Evidence was edited or swapped | [25][i25], [28][i28], [35][i35], [137][i137], [157][i157] |
| The comparison means nothing | [55][i55], [95][i95], [144][i144] |
| Wrong folder or wrong order | [71][i71], [79][i79], [84][i84], [98][i98], [103][i103], [105][i105] |
| Bad input | [91][i91], [153][i153] |

**Change.** Add one test for each refusal, matched on its message. Also add
`propose`, `assess`, `show` and `decide` to the [envelope table][env]. That page
says it covers every verb, but **`improve`** shipped without a row.

**Must not change.** Production code. If a refusal turns out to be unreachable,
report it instead of deleting it.

**Done when.** Switching off any one of the 23 refusals makes a test fail, and
the pull request lists the 23 results.

## T3: Move the finished saved-store experiment out of CI

**Problem.** The saved-store experiment tested whether Windows could store memory
safely for a standard user. It was accepted in [#268][pr268] on October 16, and
the production store merged the same day in [#275][pr275]. Yet the experiment's
tests still pin the five `requirements-*.lock` files by hash. Changing one line in
any of them fails six tests. Since then, all three pull requests that changed a
lock file also had to update the experiment:

- [#336][pr336]: 10 of 49 changed files
- [#374][pr374]: 7 of 17
- [#525][pr525]: 7 of 18, on December 23

The experiment also accounts for 9 of the 18 workflows. Six of those nine are
already switched off with `if: ${{ false }}`.

**Change.** Move its 9 workflows, 13 test files and 10 fixtures to
`experiments/platform/saved_store_t2/`, with no content change. Then:

- Add a README that records what the experiment proved, where it was accepted
  and which commit to check out to rerun it.
- Keep the exact bytes on Windows with a `.gitattributes` rule for the folder.
- Fix the four source links that the move breaks, and one link to a fixture
  archive that the link checker doesn't cover.

**Must not change.**

- Receipts, pins, and the experiment's own scripts in `experiments/platform/`.
- The five scripts in that folder that live workflows run:
  `diagnose_windows_environment.py`, `check_windows_environment_guard.py`,
  `qualify_windows_effects_backend.py`, `windows_effects_probe.py` and
  `python_numpy_install_timing.py`.
- The production saved-store tests and `tests/fixtures/compat-1.0/`. Full Windows
  acceptance of the production store is still open, and it depends on those tests.

**What you give up.** The Windows jobs that compile and pre-check the
experiment's scripts. Production Windows code keeps its jobs in
`qualification.yml` and `windows-effects-backend.yml`.

**Done when.** Git shows 32 renames with no content change, a changed line in
each lock file fails no test, and `scripts/check_doc_links.py` passes.

## T4: Remove the Ollama reviewer and `tiktoken`

**Problem.** Four modules (557 lines) review documents through a local Ollama
server. No `attune-harness` command reaches them. They start only with
`python -m attune_harness.ollama_review`. The docs call one mode a
[historical pilot][pilot] and the other [experimental][passage]: in its recorded
trial, 2 of 36 reviews met the full quality criteria.

These modules are the only reason `tiktoken` is in the base install, and no
`tiktoken` release has a Windows ARM64 wheel. As the README says, Harness can't be
installed there from PyPI wheels alone. The other blocker is
`cryptography==50.0.2`. Versions 51.0.0 and later, released since December 2, have
ARM64 wheels.

**Change.** Delete the four modules, about 70 lines of `grounded_review.py` that
only they use, five test files, eight scripts and `requirements-tokens.lock`.
Remove `tiktoken` from the base install and the lock file from six workflows.
Rework the three tests that borrow from the reviewer, and mark its two guides as
last supported in 1.10.0.

**Must not change.**

- Reviews that use `review_mode: evidence`, which need the rest of
  `grounded_review.py`.
- The `certifi` and `cryptography` pins.
- Receipts and frozen experiments. Three experiments import these modules, but
  each runs on its own older, pinned package.
- The README and `help/dependencies.md`, until the release that carries this
  change. Both describe the published 1.10.0.

**Done when.** The suite and the installed-wheel checks pass on Linux, macOS and
Windows. A base install contains none of `tiktoken`, `regex`, `requests`,
`urllib3` and `charset-normalizer`.

## Tried before writing this

Each task was tried in a scratch copy of `main` on Linux.

| Task | Result |
|---|---|
| T1 | 36 added lines. Eleven new tests pass, and all eleven fail without the change. One existing test needs an edit, because it compares everything `show` prints with the saved record. |
| T2 | All 16 refusals can be triggered through real captured runs. The 16 tests ran in 4 seconds. |
| T3 | 32 files moved with no content change. With a line also changed in all five lock files, 6,830 tests pass and none newly fail. |
| T4, after T3 | 628 fewer source lines. A base install drops from 46 dependencies to 41, and from 50 MB to 42 MB. 6,661 tests pass and none newly fail. Against an installed wheel without `tiktoken`, all 4,027 platform tests that run on Linux pass. |

Unchanged `main` passes 7,188 tests on the same machine. Eleven tests in
`test_inspection_timing.py` fail there with or without these changes, because of
its Git settings.

## Walk the journey

`AGENTS.md` asks for this walk before approval. It was run with the T1 prototype
and the real commands. The two **`test`** previews and the failing original run
exit 1 by design. Every other step exits 0.

| Step | Refuses when | Why this journey passes |
|---|---|---|
| **`test`** the original, then accept the preview | The task folder is inside the project ([`test_change.py:68`][t68]), the interpreter can't run ([82][t82]), nothing in scope changed ([`test_scope.py:161`][s161]), the project changed after the preview ([271][t271]) or the checkpoint is old ([290][t290]) | One changed file is in scope, the task folder is new and outside the project, and the checkpoint comes from the preview |
| **`improve propose`** | The run is unfinished or doesn't match its own evidence ([18][i18], [25][i25], [28][i28], [35][i35]), skipped a check ([44][i44]) or has no failure ([95][i95]). The named file isn't changed code that the test imports ([53][i53], [55][i55], [91][i91]). The review folder exists ([`review_store.py:70`][r70]) or sits inside the project or the run ([98][i98]) | The original finished with one failing call, its test imports the one named file, and the review folder is new |
| **`test`** the candidate, then accept | The same as the first step | Same project, tests and interpreter, with a new task folder |
| **`improve assess`** | The checkpoint is old ([129][i129], [134][i134]) or the review was already assessed ([128][i128], [140][i140]). The candidate fails a check that `propose` makes on a run. The original changed ([137][i137]), the candidate repeats it ([144][i144]) or a protected file, the test selection or the runner changed ([146][i146]) | `propose` printed the checkpoint, and only the named file changed |
| **`improve show`** | The folder is a link, a copy or another folder ([71][i71], [79][i79]), or its record was edited ([84][i84], [`review_store.py:165`][r165]) | `propose` created the folder. T1 adds no refusal: `show` reports lost evidence instead |
| **`improve decide --outcome accept`** | The checkpoint is old or the review is already decided ([134][i134]), a run changed ([137][i137], [157][i157]), the outcome is unknown ([153][i153]) or the candidate has a failure ([159][i159]) | `assess` printed the checkpoint, and the candidate passed |
| **`improve show`** again | The same as the earlier `show` | The review is decided, and its folder hasn't moved |

Bare line numbers belong to `test_change.py` in the first row and to
`improvement.py` in the rest. Two more limits apply throughout: folders can't sit
behind a symbolic link ([`task_contract.py:92`][c92]), and the proposal and the
reason must be 1 to 4,096 bytes ([`review_contract.py:45`][rc45]). The walk used
real folders and one-line texts.

**When evidence is lost before the decision.** `improve decide` refuses every
outcome. A new cycle that names this one with `--previous` is refused too
([105][i105]). Two ways out work today: restore the original files, or start a
new cycle without `--previous`. T1 prints both.

## Not in this spec

- **Updating `cryptography`.** After T4 it's the last thing that blocks a normal
  install on Windows ARM64. With 51.0.1, the base install resolved from PyPI
  wheels on December 27. The update needs its own qualification, so it's the
  natural next step.
- **A2A (275 lines).** The [v1 compatibility list][compat] covers it.
- **Memory hydration (1,075 lines).** Patrick approved that work on October 24.
- **The saved virtual environments.** `AGENTS.md` treats them as records.

## Not verified

- **Windows and macOS.** Every trial ran on Linux.
- **The qualification script.** The trial ran the 140 test files marked for
  platform checks, not `scripts/qualify_platform.py` itself.
- **Outside use of the Ollama reviewer.** Someone may run it from another
  project.
- **GitHub's current branch rules.** The [release runbook][runbook] lists only
  `Qualification` as a required check, so T3 shouldn't block merges.

[main]: https://github.com/Smart-AI-Memory/attune-harness/tree/14582168c55501cc7a8a6f31501592fa8bf2b280
[g784]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/docs/cli-guide.md?plain=1#L784
[g1533]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/docs/cli-guide.md?plain=1#L1533-L1549
[brief]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/docs/harness-2.0-review.md#evaluator-check-for-task-3
[env]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/docs/envelopes.md
[compat]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/docs/compatibility.md#6-protocols
[pilot]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/docs/pilot-workflow.md
[passage]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/docs/passage-review.md
[runbook]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/docs/release-runbook.md
[pr268]: https://github.com/Smart-AI-Memory/attune-harness/pull/268
[pr336]: https://github.com/Smart-AI-Memory/attune-harness/pull/336
[pr374]: https://github.com/Smart-AI-Memory/attune-harness/pull/374
[pr525]: https://github.com/Smart-AI-Memory/attune-harness/pull/525
[t68]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/test_change.py#L68
[t82]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/test_change.py#L82
[t290]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/test_change.py#L290
[s161]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/test_scope.py#L161
[r70]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/review_store.py#L70
[r165]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/review_store.py#L165
[imp]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py
[i18]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L18
[i25]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L25
[i28]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L28
[i35]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L35
[i44]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L44
[i55]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L55
[i71]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L71
[i79]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L79
[i84]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L84
[i91]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L91
[i95]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L95
[i98]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L98
[i103]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L103
[i105]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L105
[i129]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L129
[i134]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L134
[i137]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L137
[i144]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L144
[i146]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L146
[i153]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L153
[i157]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L157
[i159]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L159
[t271]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/test_change.py#L271
[i53]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L53
[i128]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L128
[i140]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/improvement.py#L140
[c92]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/task_contract.py#L92
[rc45]: https://github.com/Smart-AI-Memory/attune-harness/blob/14582168c55501cc7a8a6f31501592fa8bf2b280/src/attune_harness/review_contract.py#L45
[pr275]: https://github.com/Smart-AI-Memory/attune-harness/pull/275
