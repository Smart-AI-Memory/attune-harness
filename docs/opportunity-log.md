# Engineering opportunity log

## First-run walkthrough — November 7, 2026

O-04/O-36 — **R6** lens. The first obstacle was finding an install and practice
path for the same release. The maintained [Help source](../help/get-started.md)
and [installation guide](installation.md) now lead from published 1.7.0 to the
[offline lesson setup](../training/1.7.0-preparation/setup.html). The course
uses a fresh PyPI environment and gets its examples from the public repository.
The pre-release Help walkthrough remains in the archive with its rehearsal
wheel and original evidence.

A local HTTP walkthrough reached the Help landing, Get started, course setup
and lesson, including its static reading page and sample inputs. On macOS arm64
with Python 3.12.2, the published wheel matched the
[release hash](https://github.com/Smart-AI-Memory/attune-harness/releases/tag/v1.7.0)
and 142 installed files. The lesson moved from draft to accepted to completed.
Both protected probes passed 77 cases, only `report.py` changed, and the HTML
matched the expected output byte for byte. The practice used two fixed local
participant turns and zero model calls.

O-04 remains open at the public Help entrance. The live site still serves the
older Help export. The next delivery step is to import Help and training from
the same reviewed, merged Harness commit in the
[website integration PR](https://github.com/Smart-AI-Memory/attune-ai/pull/2593).
Done when the hosted Help-to-lesson routes serve the reviewed bytes and the
[independent first-time walkthrough](release-readiness-1.4.0.md#open-observations-and-publication-boundary)
records the learner's outcome and where they needed help. The local walkthrough
establishes the procedure's software behavior. Website merge and deployment
retain their approval gates.

## Training and discovery review — November 5, 2026

O-04/O-09/O-16/O-36 — **R6** lens. The broader goal is a user who can find the
right instruction, direct a useful task and inspect its result. Source
`5159e7a79fbdb84d2982937716043b142534e6e9` contains current preparation Help,
while browser inspection of the public Help landing on November 5 still shows
1.5.1 and no training-course route. The recovered reporting lesson existed as a
local HTML artifact, outside the maintained documentation tree. Retained plans
identify an earlier first-task lesson, but its HTML/package was not recovered.
A working preview or an old source pointer did not make those lessons findable
from the website.

The [maintained training source](../training/README.md) now contains six lessons,
interactive and static reading views, presenter scripts, a checked download and
an offline 1.7.0 practice. Fresh installed-wheel work completed both protected
77-case probes with seven protected files unchanged. Independent review found
that static reading invited notes it could not save; the projection now removes
editable fields and states that limit. A table-format finding was also corrected.
Current lessons and superseded historical documents have separate entry points.
This evidence establishes local software behavior, not newcomer comprehension,
model quality, a published release or website delivery.

Candidate follow-up: use the [content map](content-map.json) to import one
reviewed Help/training export into the website. Keep task names in primary
navigation, static text available to readers and agents, and superseded material
in a secondary archive. Done when the live routes, source hashes, downloads and
current/archive navigation match the selected export, with an actual
website-to-lesson journey retained. Effort: a separate website integration PR;
deployment and release gates retain their existing authority.

The user encounters O-04 first when following the website's Help link. The
remaining gap is delivery and discoverability, rather than another set of
version-named pages. This entry authorizes no implementation outside the
accepted task, model call, merge, publication or deployment.

## Release preparation review — November 4, 2026

O-07 — **next** lens. The broader goal is a release whose installation and
qualification claims match the artifact and profile a user selects. At reviewed
source `1fe75ad`, the normal installed wheel passed 4,134 tests with 216 skips,
its post-suite R2/memory checks and all ten plugin-probe steps. The complete
source suite passed 6,723 tests with 232 skips. A broader installed profile with
`memory-native` passed 4,165 selected tests with 185 skips but failed the
unchanged provider-SDK absence assertion in `scripts/check_installed.py` before
post-suite memory/R2 checks. This is a failed qualification, not a passed
profile. A fresh `voyage,redis,plan-oauth` profile passed 4,146 tests with 204 skips,
two additional passing subtests and the complete post-suite checks. Another
112 installed OAuth/profile/worker checks passed with no skips. The
[readiness record](release-readiness-1.7.0.md) preserves each profile separately.

Candidate follow-up: define a bounded native-memory SDK qualification profile
that states its intended dependencies and post-check contract while preserving
the default provider-SDK absence guard. Done when the same built wheel has a
complete, source-bound receipt for that intended profile, including failures,
skips and post-suite checks. Effort: a scoped script/test change requiring its
own review; no implementation follows from this entry.

O-04/O-09/O-16 — **R6** lens. The 1.7.0 source guides now distinguish a prepared
version from the published 1.6.0 package, separate plan/API funding from refused
native funding, and retain existing hydration writers and hooks. Independent
documentation review found two examples of claims outrunning their source:
generalized funding-refusal wording and an index label that promoted historical
draft notes into published scope. Both were corrected in docs-only `f0199b5`;
the old release records were preserved. The [readiness record](release-readiness-1.7.0.md)
keeps Help/tutorial/deck owner reconciliation explicit. Candidate follow-up:
reconcile those actual projections before claiming 1.7.0 documentation readiness,
retaining their tested artifacts and the missing independent-user observations.
Done when each affected derivative has a source-bound disposition and semantic
walkthrough result. Effort: owner review of the affected procedures, without
relabeling old observations.

The user encounters O-07 first when selecting a candidate runtime and optional
profile; real plan-account eligibility, native Keychain behavior, quota and
billing remain unestablished. Existing hydration and provider qualification
work retains its own scope. This note authorizes no implementation, spending,
account operation, merge, workflow dispatch, publication or deployment.

## Selected journey follow-through — November 4, 2026

O-04/O-09/O-16 — **R6** lens. The broader goal is a user who can direct a small
change, accept its scope and inspect the result. At `f7506ff`, the README names
published 1.6.0 while the workflow selector calls it unreleased and the plan/build
entrance points to a historical preparation walkthrough. This bounded candidate
aligns those entrances with the [published release record](../help/release-1.6.0.json)
and the [first plan/build procedure](cli-guide.md#complete-your-first-plan-and-build),
including the distinction between request preparation, checkpoint acceptance
and execution permission. Historical documents retain their original status.

The documented local starter completed against the published wheel from
`af2159516a67172cc8f2a1ff62213296b1b67112` and a separate `f7506ff` source-built
wheel. It used a command worker, a mechanical reviewer and protected arithmetic
tests, with zero model calls. Wrong-checkpoint refusal, separate execution
permission, saved-boundary resume and completed replay were exercised; this is
software evidence, not an independent-user observation or model-quality claim.
The [starter checks](../tests/test_cold_start_journey.py) and
[build boundary checks](../tests/test_work_build.py) retain the reproducible
controls. Independent documentation review also found ambiguous correction
wording: editing an input request after preview does not update saved scope.
The procedure now directs checkpoint-bound corrections and fresh inspection.

Candidate follow-up: complete one real
[pause-and-return journey](cli-guide.md#pause-and-return-to-work) using the
existing note and briefing, including a changed requirement. Done when the
returning user can recover the goal, stopping point, evidence, uncertainty and
authorized next action, with actual help needed recorded. The starter's saved
progress is useful evidence for the mechanics; it does not supply conversation
context that was never captured. Effort: a bounded observation using existing
controls, with any correction separately scoped.

The first user-facing improvement is the direct first-plan procedure. This entry
updates the evidence for existing opportunities; it authorizes no follow-on
implementation, paid trial, publication or merge.

## Current review — October 22, 2026

Reconciled against `main` at `0f2711b4c88ee4f231f61d71cd70a0c840be6357`.
[Version 1.5.0 is published](https://github.com/Smart-AI-Memory/attune-harness/releases/tag/v1.5.0),
from `7caa86ab6d476e9599b08ff75a81bc816e60c382`; the Claude Code catalog
targets that released tag. [Version 1.5.1 preparation](release-readiness-1.5.1.md)
includes the completed-assessment renderer (#292), exact signature-input fix
(#289), bounded refusal-continuation audit (#293/#295), link checks (#291) and
passing current-main qualification after #298. Final release identity and
approval remain separate. The [current journey map](supported-journeys.md)
separates delivered components from remaining acceptance evidence.

This review checks the recommendations and register rows below against source,
existing tests, release metadata and hosted job results. It does not rerun old
experiments, qualify a new platform or supply missing human observations. The
September recommendations, register and dated evidence remain below with their
original results. Their estimates, open counts and instructions describe those
dates, rather than a current assignment. IDs O-01–O-80 remain unchanged; the
unnumbered findings remain unnumbered. Rows outside this review retain their
dated status and need a freshness check before selection. There is no new total
of open opportunities.

## Recommended order

| Priority | Existing scope | Remaining action and done condition |
| --- | --- | --- |
| 1 | O-07; [approved Windows parity work](specs/windows-parity/tasks.md) | Continue through the existing owners. Production stop/recovery, full saved-store acceptance, live native memory, desktop and shell journeys remain open. Complete the unchanged requirements with source-bound evidence; a passing component or later diagnostic result cannot substitute for them. |
| 2 | O-03/O-04/O-12; S3/S6/S9 | Collect fresh-session recall/exclusion, a qualifying non-programmer installed walkthrough, and migration-row observations. Record artifact/platform, actual outcome and help needed; keep each observation or explicit disposition separate from software checks. |
| 3 | O-04/O-09/O-16 | Keep this register, the journey map and linked planning summaries aligned at release milestones. Done when current next steps reach delivered entry points and name the remaining evidence. This documentation reconciliation is the selected slice. |
| Later candidates | Remaining O-72/O-74/O-76 slices | The bounded continuation audit and completed-assessment renderer are merged; the signature mismatch is repaired. Keep broader refusal journeys, richer repair presentation, observed acceptance and repository-root test selection separate. Reproduce remaining runtime findings before selecting a repair. |
| Before another paid trial | C: O-14/O-15/O-23/O-31 | Verify delivered references, all model-visible inputs, grader context and launcher access against retained controls. Reject the contaminated fixture without changing its original grades. No trial or spending is allocated here. |

The smallest useful slice is the documentation reconciliation. The most urgent
product work is the existing Windows completion/recovery investigation, not a
second implementation of already delivered controls. Timing work
(O-06/O-11/O-20/O-27) needs a current matched baseline before choosing caching
or deadline changes. Sharing separation (O-02), other-project packaging (O-05)
and public-content publication (O-36) retain their existing boundaries.

## Current register

O-07 follow-through, 2026-10-25 — **goal** lens. Patrick approved a near-term
Python 3.12 minimum as a separate compatibility change. Baseline `430bf286` still
declares Python `>=3.10`; this candidate declares `>=3.12` and aligns the active
package CI and current installation guidance. The change is in review, not merged
or published. Version 1.5.1 and its published Python 3.10 metadata remain
historical release identities; a release/versioning decision is still open.

An expanded macOS Framework Python 3.12.2 run with the optional native SDK had
13 argv-witness failures; the same witness failure reproduces on unchanged
`430bf286`. Preserve that gap separately from the ordinary CI profile, which
installs Voyage and Redis without the optional SDK. No guard, skip or assertion
is relaxed to close it; macOS native-SDK acceptance remains unqualified.

Done when minimum-selection controls, focused/full source checks, a built
noneditable wheel, installed qualification and current-head hosted evidence
support the new policy, with every existing OS and source/installed scope
retained. Preserve frozen campaigns and old receipts. This does not fix or close
Windows read-permission/native failures, qualify Python 3.14 or complete Windows
parity. Effort: one bounded compatibility PR. The first user-facing difference
is installer refusal below Python 3.12 for the new artifact. This note authorizes
no merge, publication, new dependency or unrelated source repair.

O-04 follow-through, 2026-10-25 — **review** lens. The broader goal is
Harness-owned fresh-session recall after attune-ai retirement. Astra's review of
the generation reader at `4a02b51` reproduced URL and response diagnostic leaks,
a URL timeout override and an accepted index alias with the wrong source field.
The native fixes and maintained regressions are in `c729052` and `86bc9f6`;
Astra approved the final delta. This closes the selected reader findings, not
the writer or host-observation gaps. O-03/O-04/O-12 still require the complete
installed journey and fresh host sessions.

One adjacent follow-up remains in the default legacy reader. At `86bc9f6`, an
offline malformed URL with a synthetic password is echoed by `serve`, and a
synthetic invalid active count is echoed by inherited `status` conversion
([URL owner](../src/attune_harness/memory_redis.py), `resolve_url`, and
`RedisMemory.status`). Both were reproduced without a network connection.
Candidate follow-up: sanitize legacy connection and response diagnostics while
preserving its read contract. Done when malformed URL/count and Redis error
controls expose no synthetic secret through the API or CLI, and existing
legacy reads still pass. Effort: small; source change with independent review.
The first user-facing opportunity remains O-04: validate the full replacement
journey before retiring the old startup writer. This note authorizes no
additional implementation, merge, publication or production rollout.

These are scoped status corrections, not a new qualification campaign. Source
integration, a retained passing check, publication and observed acceptance are
different states.

| ID / group | Verified current position | Remaining action |
| --- | --- | --- |
| O-01/O-16/O-17/O-36; A/B | Durable plan/Spec decisions and concise status/evidence presentation exist in source. The original [A](status-guidance-a-results.md) and [B](durable-decisions-b-results.md) receipts retain their local scope. | Keep broader presentation and host-lifetime observations separate; do not reopen the delivered first surfaces. Public-content approval and claimed savings remain separate. |
| O-03/O-04/O-12 | The [journey map](supported-journeys.md) distinguishes published 1.5.0 from 1.5.1 preparation and their limits. S3/S6/S9 remain open in the [observation record](release-readiness-1.4.0.md#open-observations-and-publication-boundary). | Obtain the missing observations. A published package and bounded maintainer form observations do not establish general user acceptance. |
| O-07 | The [1.5.0 release](https://github.com/Smart-AI-Memory/attune-harness/releases/tag/v1.5.0) and [hosted baseline run](https://github.com/Smart-AI-Memory/attune-harness/actions/runs/39205220937) provide distinct published-artifact and server/software checkpoints. Windows testing, readers, offline transport and saved-store components are merged. | Full Windows parity remains deferred. Follow the [task checkpoint](specs/windows-parity/tasks.md) for storage, process, live-provider, Windows 11 and declared-shell gaps; earlier core checks never qualified every integration. |
| O-09/O-16; F | The [current evidence index](project-plan.md#where-each-gates-evidence-is) links release evidence and remaining observations while retaining the historical 1.2.0 index. | Identify a concrete missing receipt field before extending a schema. This review adds navigation, not executor/runtime evidence or a new receipt format. |
| O-12 | Explicit assessment-to-repair provenance is implemented in [the handoff owner](../src/attune_harness/task_handoff.py), with [owner tests](../tests/test_assessment_repair_handoff.py). | Preserve explicit scope and acceptance; this is not automatic repair or a general native-journey qualification. |
| O-14/O-15/O-23/O-31; C | Retained reference-delivery, corrected-grader, bad-artifact and launcher evidence remain reusable. The contaminated broader trial remains contaminated. | Audit the complete inputs before a new trial. This review does not establish that every current experiment launcher has a leakage guard. |
| O-28; D | **Integration present.** [Build turns](../src/attune_harness/work_build.py) carry `review_context`; [the handoff owner](../src/attune_harness/work_review_handoff.py) binds findings, evidence, dispositions and task targets to retained planning state. [Regression tests](../tests/test_work_review_handoff_coverage.py) cover this surface. | Close the missing-integration recommendation. Keep any fresh model-quality or complete native-journey claim separate; do not rebuild D. |
| O-34/O-35; E | **Integration present.** [Effects](../src/attune_harness/work_effects.py) freeze and validate function boundaries; [body materialization](../src/attune_harness/work_bodies.py) and build response contract 3 implement the supported profile. [Owner tests](../tests/test_work_function_bodies.py) and [build tests](../tests/test_plan_build_function_bodies.py) exercise it. | Close the prototype-to-production integration recommendation. Fresh response cost, speed and general reliability remain unmeasured; behavioral checks are still necessary. |
| O-70/O-77/O-78/O-80 | Starter requests/probes, the command worker, participant guidance and failed-write rollback are delivered in [starter source](../src/attune_harness/init_cli.py) and the [starter specification](specs/starter-files/tasks.md). O-70's documented journey condition is closed. | Preserve the recorded platform limits and original failures. O-76's remaining root-selection case is separate. |
| O-71/O-72/O-74/O-76 | Intake still uses stdin-only terminal detection and the test path validator refuses `.` as `test_root`. The [bounded continuation audit](../tests/test_refusal_continuations.py) and [completed-assessment renderer](../src/attune_harness/assessment_view.py) are merged. | Keep O-71 with the Windows owner. Broader O-72, richer repair presentation and O-76 root selection remain separate. Existing symlink/starter guidance stays addressed; do not reopen delivered assessment rendering. |
| September 24 signature-input finding | [Verification](../src/attune_harness/plugin_signing.py) now gives GPG exactly the binary bytes checked by the packet guard; [regression checks](../tests/test_plugin_signing.py) cover supported and malformed envelopes. | The selected parser mismatch is repaired in #289. Preserve the earlier measurements; final-release qualification and deployment remain separate. |
| O-73 | The [Claude catalog](../.claude-plugin/marketplace.json) targets the released 1.5.0 tag; [the runbook](release-runbook.md) retains the release-version coupling. | Keep plugin delivery distinct from upgrading an installed runtime or changing the version policy. |

The September 23 overnight follow-through records merged fixes for O-38, O-42,
O-43, O-58, O-59, O-60, O-63, O-64, O-65, O-67 and O-68. Its earlier open
count is historical. This review does not re-certify every old closure, inspect
unexamined branches, or decide watch items such as O-39. Consult the dated note
and its primary artifact before selecting an entry not rechecked above.

O-04 follow-through, 2026-10-21 — **R6** lens. At main `462d37be`, the register
still recommended D/E implementation already present in the source owners,
while the journey map retained 1.2.0 setup and platform limits. This bounded
reconciliation supplies current entry points, release/evidence links and explicit
remaining acceptance gaps. The historical sections and experiment grades remain
unchanged. Done when the documentation checks and preserved-history comparison
pass and the draft PR records unverified claims. Completion review: complete for
this reconciliation; no new opportunity ID is needed. The first opportunity a
user meets is O-04, current journey and next-action guidance. This note authorizes
no implementation, paid trial, merge or publication.

O-55 follow-through, 2026-10-21 — **review** lens. The documentation checker
accepts relative `.md` targets but does not check source-file links or heading
fragments (`scripts/check_doc_links.py`, `links()`). A nonexistent `.py` target
in this draft passed that check before source inspection corrected it. This
reconciliation therefore checks its added local targets and fragments separately.
Candidate follow-up: extend the existing checker only if that broader coverage
is selected. Done when missing source targets and invalid local fragments fail
deterministic controls while retained historical exceptions stay explicit.
Effort: small; scripts/tests, separate from this documentation-only slice. The
original Markdown/index closure remains completed. This note authorizes no work.

O-55 implementation follow-through, 2026-10-21 — **review** lens. The checker
now validates local Markdown headings and HTML anchors, tracked source targets,
and source line ranges. Inline/reference links are checked; code examples and
comments do not create links or headings. Existing PyPI and document-index gates
remain. Forty newly exposed historical defects have exact document/URL entries
in `scripts/historical_link_exceptions.txt`; resolved or unused entries fail.
The older known-dead list loses one entry that occurred only inside an example.
Historical document bodies and retained receipts remain unchanged. Focused
negative controls and repository checking pass locally; full-suite, installed
and native Windows results belong to the candidate PR. This implements the
bounded checker gap, not all Markdown syntax, external URL checking or artifact
availability. The first user benefit is rejection of a new broken source or
section link before merge. No merge or publication is authorized by this note.

O-74 implementation follow-through, 2026-10-21 — **R6** lens. Completed
assessment status now presents the accepted goal and criteria, recorded document
checks and checker findings, retrieved source identities and separately attributed
participant judgments in Markdown and HTML. Exact saved-record pointers make the evidence
inspectable; software verdicts and participant claims retain distinct labels.
The report preserves entered wording and repeated line breaks, visibly escapes
non-layout control characters without changing saved text, and states that
semantic acceptance and current source freshness are not established.
Default JSON, saved records, other task profiles and execution authority remain
unchanged. Focused checks, independent review and final source/installed/native
results belong to the candidate PR. This closes the completed-assessment
presentation slice only; richer repair presentation and observed user acceptance
remain separate. The first user benefit is inspecting why an assessment was
called complete without reconstructing its JSON. No merge, publication or paid
trial is authorized by this note.

O-04/O-36 follow-through, 2026-10-22 — **next-rung** lens. The broader goal is
current, discoverable guidance whose stated outcome and human decision survive
the actual delivered artifact. At runtime source `0f2711b4`, the documentation
audit found active pointers to old development environments, stale opportunity
status and a superseded CI failure. Current references and a separate 1.5.1
walkthrough page now record four actual offline procedures, 5,214 source checks
and 2,937 installed-wheel checks, with skips, metadata-overlay identity and
untested limits explicit in the [readiness record](release-readiness-1.5.1.md).
This does not accept a final release artifact or close S3/S6/S9.

**R6** lens. A fresh browser review of the canonical Help port found that table
wrapping moved the spec worksheet outside its collapsed goal despite passing
topic-count and link checks. Help source `295230ac` fixes the transformation
and adds structural ownership/resource guards; browser inspection confirms the
worksheet and testing FAQs stay in their owning topics, with local unapproved
choices and exact draft copying. This closes that observed projection defect,
not general accessibility or user acceptance. Keep the next action within O-36:
reconcile the final imported website, then observe a person carry one real goal
to its artifact and decision. Done when the named journey succeeds or records
the remaining undocumented handoff; effort is one separately scoped observation.
The user first meets this through the Help landing's goals link and compact
learning-first rows. Completion review: complete for the documentation audit;
integration, final-source qualification and publication remain gated. This note
authorizes no implementation, paid call, merge or publication.

## Historical recommendations and register — September 2026

The following snapshots retain their original wording and evidence. Their
present-tense claims apply to the recorded dates; use the current sections above
to select work.

Keep opportunities visible without automatically adding them to the active spec.
The current register separates open work, completed improvements, experiments and
release follow-through. Dated notes below retain the evidence and reasoning;
their former next steps are not automatically current assignments.

Last reviewed: **September 23, 2026** for the dated notes and the two register
rows named below; the register's other rows were last reviewed **September 18,
2026**, against current source and retained results.
Patrick selected **A — better status and next-action guidance** and **B — durable
decisions** as the affordable scope (estimated 25–40k working tokens together).
**A and B are implemented and verified in the current CLI/Spec source**; see
[A's receipt](status-guidance-a-results.md) and [B's receipt](durable-decisions-b-results.md). The
remaining groups are deferred for the October 1 review below. This work does not
upgrade the active plugin or change the original experiment grades.

## Historical recommended order

“Low hanging fruit” means a bounded change with a direct user benefit. Effort is
an engineering estimate from inspection, not a measured schedule: **small** fits
an existing presentation or check; **medium** crosses saved state or execution
interfaces; **larger** includes wider integration or live qualification.

| Group | Opportunity and user benefit | Bounded next step / done when | Effort |
|---|---|---|---|
| **A — Clearer guidance: verified locally** | O-16, O-17, O-36. Explain what happened, whether it blocks progress and what to do next. | Implemented in plan/build/status/resume JSON: summaries, blocking indicators, evidence pointers and state-appropriate actions. Stale/uncertain work suppresses ordinary progression; required failures and optional advice remain distinct. [Verification](status-guidance-a-results.md). | This first surface is complete; broader consistency and rollout remain separate. |
| **B — Keep decisions readable: verified locally** | O-01, O-36. A disappearing form should not erase the question or available choices. | The existing Spec renderer is retained before collection; plan questions and explicit `plan --decision` previews persist beside the owner. Read-only status exposes current/historical text. Delayed answers remain bound; replaced, stale and consumed replies cannot grant acceptance. [Verification](durable-decisions-b-results.md). | The local plan/Spec surface is complete; native form lifetime and rollout remain separate. |
| **C — Protect the next experiment** | O-14, O-15, O-23, O-31. Avoid paying for a trial whose inputs invalidate its results. | Reuse retained controls and startup checks; add a pre-dispatch check for leaked reference answers across all model-visible inputs. Demonstrate rejection of the known contaminated fixture. | **Small–medium**, offline first; most urgent before another paid trial. |
| **D — Carry review findings forward** | O-28. The builder should receive relevant findings without the user repeating them. | Carry finding IDs, evidence and their accepted disposition into the worker request, bound to the current revision. Keep optional advice distinct from requirements. | **Medium**; saved planning state and build handoff both change. |
| **E — Integrate the demonstrated edit control** | O-34, O-35. Preserve unrelated code while repairing a selected function. | Integrate the body-only prototype into the existing effect owner for its supported source profile; retain behavioral checks for wrong logic inside the function and compatibility with saved work. | **Medium–larger**; local benefit is demonstrated, production integration and fresh model reliability remain open. |
| **F — Make evidence easier to inspect** | O-09, O-16. Reduce reconstruction of what ran and what it checked. | Add only missing executor-input references and runtime origins to existing receipts; present actual check results separately from model judgments. Reuse metadata already recorded by the testing path. | **Small–medium**, after confirming the exact missing fields. |

**Recommendation:** A and B's first surfaces are complete. Scope C separately
before another paid experiment; then prioritize D and E for stronger handoffs
and repair boundaries. A was the smallest useful step; C is the urgent pre-trial
step. No new trial is allocated by this ordering.

For A, the [warning and guidance examples](user-guidance-examples.md) now separate
the implemented CLI fields from proposed UI wording. The
[plan/build presentation](../src/attune_harness/work_cli.py) follows the existing
testing convention of outcome, next action and saved evidence. The reproduced
stale-draft acceptance suggestion is repaired, including stale proposals and
built work. Required failures, optional advice, uncertain effects, rejected saved
replies and completed outcomes have local regressions. Execution authority,
dispatch, recovery and exit-code contracts are preserved. The
[design note](design-status-guidance-a.md) records the baseline probes.

### Other logical groups

- **Measure waiting time before optimizing:** O-11 and O-27 separate model time,
  local processing and the delay before the user sees a result. O-20 adds startup
  and provider-turn attribution. O-06 considers earlier quality checks, including
  their runtime cost. One timing receipt does not establish the cause of delay.
  The [Voyage validation-reuse plan](specs/voyage-validation-reuse/tasks.md) remains
  its own work; this review does not activate it.
- **Release and complete journeys:** O-03, O-04, O-07, O-08, O-10 and O-12 cover
  live memory delegation, connected capabilities, supported installations,
  rollout of the verified Spec summary repair and remaining specialist backends.
  These are valuable integration work, not small copy changes. Plan/build Tasks
  1–7 are accepted; native Task 8 remains open.
- **Keep deferred work visible:** O-02 access separation remains explicitly
  deferred. O-05 packaging cleanup has lower immediate user value. O-36's blog
  and examples await Patrick's content approval before website integration.
  Prompt enhancement has a reported clarity benefit; effects on rework and
  technical debt still need evidence. This is not an automatic cleanup feature.

## Review of September 23, 2026

Done after 0.5.0 shipped, ahead of the October 1 reminder below, at Patrick's
request. The thirty-three dated notes from September 19 to 22 now carry
numbers O-37 to O-69 and a status line each, checked against `main` at
`31e1d90` (the 0.5.0 release) and the pull requests that landed since. The
register rows O-04 and O-07 were refreshed; the other rows were not
re-examined.

| Closed | Open |
|---|---|
| O-40 Redis as the recommended install (D15, D16, 0.4.0) | O-37 test-named product modules |
| O-44 one line carries the releases (0.2.0 to 0.5.0) | O-38 Node 20 action pins; O-39 Ubuntu 26 watch |
| O-45 memory without the unreleased adapter (Phase 2, 0.5.0) | O-41 Windows delete-sharing readers |
| O-46 the README claims what a clean environment shows (#64, #82) | O-42 the MCP test's ten-second literal |
| O-47 the log and the documents on `main` (#35 to #47) | O-43 `docs/handoffs/` in `.gitignore`; O-48 reduced |
| O-49 branch deletion on merge (setting on; helpers) | O-51 the receipt names a script; O-54 the unexamined branch |
| O-50 the review gate (#57) | O-53 the unwired spec stages, until Phase 3 |
| O-52 Task 2's measured cost (#48) | O-58 the task reader's single region |
| O-55 the dead-link check (#44) | O-59 one atomic writer; O-60 the index completeness check |
| O-56 the documentation index (#47) | O-63, O-64, O-65, O-67, O-68: Phase 4's hygiene row (4.5) |
| O-57 the merge delegations (#45, #50) | |
| O-61 the standing review brief and the findings log (#56, #69) | |
| O-62 one step waits at a time (#50) | |
| O-66 the lease's bounded wait (#72) | |
| O-69 the golden envelope table (#73) | |

Fifteen closed, eighteen open. Of the eighteen, five sit in the plan's Phase 4
hygiene row already, and four more belong there (O-42, O-43, O-59, O-60); the
plan's row is widened in the same pull request. O-53 closes with Phase 3.
The rest are watch items or judgment calls for the October 1 review.

## Overnight run of September 23, 2026

Patrick asked for a plan to realize opportunities from this log, up to ten
pull requests, built autonomously overnight with the merge delegation for
four of them and a different-model review for the rest. Ten were built. The
slate, in the order they were built, with what each closed:

| PR | Opportunity | Kind | State by morning |
|---|---|---|---|
| #89 | O-43, the ignore rule for session notes | config, docs | merged |
| #90 | O-63, the review-gate habit in AGENTS.md | docs | merged |
| #91 | O-60, the index completeness check, plus the untracked-file hint from the retro | scripts, docs | merged |
| #92 | O-68, `qualify_pilot.py` deleted | scripts | merged |
| #93 | O-64 one run per release branch, O-38 Node 24 pins, the approval script from the retro | CI, scripts, docs | open, reviewed |
| #94 | O-42, the MCP receipt deadline named | tests | open, reviewed |
| #95 | O-65, the append lock's necessity on every platform | tests | open, reviewed |
| #98 | O-58, the task reader parses each block on its own | `src/` | open, reviewed |
| #99 | O-59, one atomic replace with the Windows retry | `src/` | open, reviewed |
| #100 | O-67, `configure_process` once, capture-safe | `src/` | open, reviewed |

Every `src/` and CI change carried an Opus review under the brief, recorded
in its pull request; the reviews found two blockers in the task reader (by
fuzzing), a fork-spoofable skip and a verdict blind to a failed classifier
in the workflow, and a lost `features.py` change in the atomic-replace
branch, all fixed before the pull requests were opened or before the
morning. The notes the run itself produced follow in the dated evidence
section, unnumbered until the next review. The plan's Phase 4 hygiene row
(4.5) is now five items in pull requests, two of them merged.

Follow-through, the afternoon of September 23: all ten merged, #93 to #100 under Patrick's named delegation for each, and #103, a flake fix that two of their runs made necessary, beside them. The notes from those merges and from Task 4 step c are appended below the overnight ones, unnumbered until the October 1 review.

## Deferred review — October 1, 2026

Patrick wants to revisit all remaining opportunity groups when budget allows.
Review this list on October 1; refresh status from the current register before
recommending work. The reminder is for review, not automatic implementation or
paid experiments. A and B remain the selected scope. Token estimates below cover
implementation, focused verification and documentation, excluding fresh paid
model trials; they are planning estimates, not metered billable totals.

**Budget decision, September 18:** release and complete-journey work is deferred
until Patrick receives his October allotment. At his request, the reminder moves
from September 25 to **October 1 at 9 a.m. Eastern**. The
[October plan](october-release-plan.md) proposes **270k additional working tokens**:
225k planned work plus 45k for rework, including C before fresh native trials.
This is a planning allocation, not measured usage or an exact completion forecast.
A/B and paid worker-call costs are separate. The reminder reviews the plan and
backlog; it does not automatically start work. A and B remain the selected scope.

| Deferred group | Complete remaining scope | Earlier token estimate |
|---|---|---|
| **C — Experiment safeguards** | O-14, O-15, O-23, O-31: verify reference delivery, reject leaked answers, preserve grader context, reuse known bad cases and check launcher access. Reuse completed checks; add the missing pre-dispatch protection before another paid trial. | 15–25k |
| **D — Review-to-builder handoff** | O-28: carry relevant findings, evidence and accepted dispositions into the current worker request without turning advice into requirements. | 25–40k |
| **E — Function-body controls** | O-34, O-35: integrate the demonstrated edit boundary and retain checks for wrong logic inside the function. Qualify the supported source profile and existing saved-work compatibility. | 35–60k |
| **F — Easier evidence inspection** | O-09, O-16: fill missing executor-input/runtime references in existing receipts and distinguish actual verification from model judgments. Coordinate with A so presentation work is not repeated. | Not yet estimated |
| **Performance and process** | O-06, O-11, O-20, O-27: assess earlier quality checks, profile local waiting time, separate startup/provider turns from model time, and measure when findings reach the user. Revisit the separate Voyage validation-reuse plan if still relevant. | Not yet estimated |
| **Release and complete journeys** | O-03, O-04, O-07, O-08, O-10, O-12: live memory delegation, current capability maps, installation/platform coverage, optional Spec-owner availability, rollout of the verified summary repair, specialist testing backends and connected assessment/repair/test/Spec execution. Include O-13's shared evidence validation, O-26's genuinely new steering case and O-30's remaining native completion evidence. | 140–265k base; 175–330k with contingency. Deferred until October allotment. |
| **Previously deferred work and public content** | O-02: ownership/relevance/sharing separation. O-05: Attune AI packaging metadata. O-36 beyond A/B: review the blog and guidance, integrate them into smartaimemory.com after content approval, and assess prompt clarity, rework and technical-debt effects without claiming unmeasured savings. | Not yet estimated |

Keep completed work as a reusable baseline: O-18's host bindings, O-19's actual
entry-point checks, O-21's supplied hashes, O-24's runner correction, O-25's
response guidance, O-29's compatibility oracle and O-32's readable rejected
replies. O-22 and O-33 retain closed model comparisons and their limits; they
are not outstanding allocations. Completed portions of other entries likewise
stay completed. Together with A and B, this accounts for all O-01–O-36 without
turning historical lessons into duplicate tasks.

## Historical register

“Verified locally” describes the recorded source/installed checks or replay. It
does not mean the active plugin was upgraded, the feature was published, or a
complete native journey passed. Original experimental grades remain unchanged.

| ID | Opportunity | Current position and remaining action |
|---|---|---|
| O-01 | Durable decisions and form visibility | **B verified locally.** [Plan/Spec text now persists before collection](durable-decisions-b-results.md), and delayed/replaced/stale response behavior is checked. The [UI probe](research/form-visibility-2026-09-17.md) identified display limits; the original disappearance incident remains unreproduced and the host timer is unchanged. |
| O-02 | Ownership, relevance and sharing authority | **Deferred by Patrick.** Project matching ranks memories; it does not establish sharing permission. Retain the [access questions](specs/shared-memory-adoption/design.md). |
| O-03 | Active memory delegation | **Future live qualification.** [Citation evidence](research/memory-citations-results-2026-09-16.md) supports a candidate. Define one complete receiving-agent journey before live activation. |
| O-04 | Map capabilities to complete journeys | **Refreshed for 1.2.0 on September 29, 2026 (project plan, opportunity 1).** [Supported journeys and their limits](supported-journeys.md) is the current map: each journey's entry point, platform limit, evidence and where it stops, with explicit saved memory kept separate from automatic recall. The September 17 [journey map](release-journey-map.md) and capability map are marked historical. The migration guide's plugin row and the Codex plugin guide's CLI-version line are corrected. Remaining: the observations the map lists as owed (S3, S6, S9, plugin use). |
| O-05 | Attune AI packaging metadata warnings | **Open; low priority.** License-table metadata remains in Attune AI. Make a bounded packaging compatibility cleanup when that package is next maintained. |
| O-06 | Earlier repository quality checks | **Open process improvement.** Evaluate the existing full gates in the relevant preflight mode and measure added waiting time before changing the default. |
| O-07 | Fresh installation and platform coverage | **Qualified in CI since 0.3.0.** Every platform job installs the built wheel on macOS, Ubuntu and Windows with Python 3.10 and 3.12 and runs the installed journeys, the memory verbs included; the release gate does the same from a `--no-deps` install ([qualification guide](qualification.md)). The [fresh macOS/Python 3.12 combination](fresh-installation-results.md) was the first. Other intended combined profiles and optional Spec-owner availability remain open. Earlier core platform checks do not qualify every newer integration. |
| O-08 | Accurate Spec completion summaries | **Candidate repair verified; rollout remains.** [Accepted task evidence now survives resume](spec-completion-repair-results.md). The active installed plugin was not replaced by that qualification. |
| O-09 | Complete evidence of what ran | **Index added September 29, 2026 (project plan, opportunity 2); F remains.** [Where each gate's evidence is](project-plan.md#where-each-gates-evidence-is) links each S1–S9 gate to its receipts, the publish runs and PyPI hashes, or names the gap. Missing input references and origins inside the receipts themselves remain F. |
| O-10 | Reliable specialist testing backends | **Testing journey implemented; legacy backend work remains.** [Selection, execution and receipts](test-this-change-results.md) are connected. Maintenance placeholders, generation/write contracts, generic verifier behavior and aliases need their own bounded repairs. |
| O-11 | Reduce local waiting time | **Measured once; cause unresolved.** [Installed case](receipts/test-this-change-implementation/installed-spec-journey.json): preview 6.72s, execution 9.31s, status 1.02s, resume 1.72s. Profile inventory, hashing and freshness checks before caching. |
| O-12 | Coherent assessment, repair, test and Spec handoffs | **Several improvements realized; integration remains.** [Stale decision acceptance repaired](spec-test-handoff-results.md); [local plan/build complete through Task 7](plan-build-task7-results.md). Assessment-to-repair automation and native end-to-end completion remain open. |
| O-13 | Validate terminal evidence consistently | **Observed contradictions fixed.** [Handoff checks](receipts/connected-journey-qualification/connected-journey-implementation-review.json) reject the known inconsistencies. Consolidate validation with its owner when adding another consumer. |
| O-14 | Verify reference delivery and trial inputs | **Delivery check added to the assessment experiment; C remains.** [Original retrieval gap](specs/connected-journey-qualification/assessment-quality-design.md) and later [answer leakage](plan-build-luna-broader-results.md) are different problems. Check both; delivered evidence alone does not prove clean inputs. |
| O-15 | Give graders the evidence they need | **Bounded experiment corrected.** [Eleven initial grades](specs/connected-journey-qualification/assessment-quality-design.md#grading-only-correction-during-execution) remain retained and excluded. Reuse the corrected evidence projection in C. |
| O-16 | Separate actual checks from model claims | **A verified locally; index labels added September 29, 2026; F remains.** [CLI evidence](status-guidance-a-results.md) distinguishes protected checks, attributed reviewer findings and optional advice. The [gate evidence index](project-plan.md#where-each-gates-evidence-is) labels each item measured, replay, live, model or observed. Passing checks are not universal semantic proof. Broader evidence-origin work remains F. |
| O-17 | Concise results with complete findings | **A's plan/build surface verified locally.** Concise summaries link to full saved checks/replies, retaining complete findings. [Verification](status-guidance-a-results.md); broader surfaces and rollout remain separate. |
| O-18 | Host-owned step/control metadata | **Implemented and confirmed.** [Contract correction](plan-build-contract-correction-results.md) plus [12/12 contract-valid replies](plan-build-contract-confirmation-results.md). Contract validity does not establish complete native success. |
| O-19 | Test actual entry points | **Retained testing lesson.** [Native artifacts](plan-build-native-results.md) exposed CLI failures missed by direct serializer checks. Keep CLI controls; Task 7 also repaired ownership of subprocess diagnostic streams. |
| O-20 | Routine choices and startup overhead | **Planning guidance corrected; transport work open.** [All six confirmation planners](plan-build-contract-confirmation-results.md) stage within the supported profile. Startup isolation and turn accounting remain unqualified for latency comparisons. |
| O-21 | Supply source hashes instead of asking models to infer them | **Implemented.** [Version 2](plan-build-contract-correction-results.md) supplies exact paths and hashes, checked by the host. The body-only prototype further removes copying from the model's responsibilities. |
| O-22 | Evaluate lower-cost workers | **Evidence incorporated into later comparisons.** [Narrow confirmation](plan-build-contract-confirmation-results.md) supported Luna as a candidate; O-33 holds the later results. No separate unused experiment remains here. |
| O-23 | Reuse known bad artifacts as review controls | **Four connected controls passed.** [Results](plan-build-connected-results.md) retain wrong-plan/CLI cases. Reuse these fixtures in C; their success does not qualify the whole journey. |
| O-24 | Make test runners select the intended source | **Local correction verified.** [Corrected import setup](plan-build-handoff-correction-results.md) passes source/installed checks and detects four removed guards. Preserve the original native failure. |
| O-25 | Distinguish a missing field from an empty answer | **Guidance corrected.** [The handoff correction](plan-build-handoff-correction-results.md) clarifies `choices: []`; strict rejection of an omitted required field remains. Later responses exercised the corrected contract. |
| O-26 | Demonstrate adaptation to genuinely new intent | **Open qualification case.** [Earlier steering](plan-build-connected-results.md) repeated a requirement already in the plan. Use a materially new bounded requirement when this journey is next qualified. |
| O-27 | Measure the delay before findings reach the user | **Open measurement work.** [Connected timing](plan-build-connected-results.md) separates a 19.67s response from a combined grade at 298.46s. Record actual presentation timing before attributing the gap. |
| O-28 | Pass planning findings to the builder | **Open; D.** [Worker request construction](../src/attune_harness/work_build.py) supplies intent, step, source and checks, but no planning critique/disposition. Bind any added handoff to the current accepted revision. |
| O-29 | Protect existing output behavior | **Experimental oracle corrected.** [Captured pre-change output](plan-build-default-compatibility-results.md) catches the punctuation regression; the original failure stays failed. Keep that independent expectation in later cases. |
| O-30 | Repair, retest and resume failed work | **Local recovery verified.** [Installed replay](plan-build-repair-resume-results.md) preserves completed work and repairs the failed assertion. Native final review and completed connected handoff remain unqualified. |
| O-31 | Check native launcher access before dispatch | **No-model startup check implemented.** [Initialization evidence](plan-build-repair-native-results.md) supports reusing it in C. An unresolved attempt with no usage report must not be labeled zero-cost. |
| O-32 | Keep rejected replies inspectable | **Locally repaired.** [Readable failed records](plan-build-repair-feedback-results.md) preserve rejection, prevent effects and resume without repeating a call. No need to reopen this defect without new evidence. |
| O-33 | Compare models before choosing a route | **Trials closed; no production route qualified.** [Expanded screen](plan-build-repair-contenders-results.md), [routing pilot](plan-build-routing-eligibility-results.md) and [stopped broader trial](plan-build-luna-broader-results.md) retain different results and limits. No automatic Luna/Sol filter route follows. |
| O-34 | Reduce unnecessary replacement content | **Local opportunity realized; E.** [Body-only replay](plan-build-function-body-replay-results.md) preserves surrounding code. Fresh response cost and speed gains remain unmeasured. |
| O-35 | Catch unrelated edits and wrong logic | **Local opportunity realized; E.** The [same replay](plan-build-function-body-replay-results.md) prevents the observed unrelated edit; separate behavioral checks reject wrong logic inside the function. Both protections are necessary. |
| O-36 | Useful guidance, prompt clarity and public explanation | **A/B verified locally.** [Guidance](user-guidance-examples.md) separates current CLI/Spec support from proposed UI wording. [Blog](blog/controls-savings-user-journey.md) and public examples still await content approval before [website integration](handoffs/smartaimemory-controls-article.md). Prompt clarity is reported; downstream debt savings remain unmeasured. |

## Maintenance

Patrick directed that this log and associated content be included in every full
review of documentation for content maintenance. Follow the
[documentation maintenance checklist](documentation-maintenance.md): reconcile
current status with code and evidence, refresh linked summaries and examples,
retain historical grades, and check publication status. Update the review date
only for the material actually checked. This sweep did not audit every document.

The completed September 15 opportunities retain their separate
[design](design-opportunities.md) and [implementation report](opportunities-implementation-report.md);
their numbering is independent of O-01–O-36.

## Dated evidence and follow-through

O-70, 2026-09-28 — **goal** lens. After the first-run journey (#172–#178), the
re-walk in [the spec](specs/first-run-journey/README.md) completes every row
except two accepted limits: `plan --request` needs a `work.json` with a frozen
effects manifest, and `fix` needs a trusted probe. No command writes either;
only `scripts/check_installed.py`'s `FREEZE` does, from Python. These are now
the largest gap between install and a finished `plan`/`build` or `fix`.
Candidate: `init` (or a `plan --scaffold`) writes a starter request and probe
for a named file scope, validated by the same owners. Done when the CLI guide's
plan and fix sections open with journey-tagged blocks that CI runs. Effort
medium. This note authorizes no work.

O-71, 2026-09-28 — **review** lens (T3 CI). The Windows platform jobs failed
the cold-start `init` case (job 109153423854): the CLI inherited the runner's
stdin, which Windows reports as a terminal (even `NUL` does), so `review
--intake-only` began interactive prompts. The test now passes an empty pipe
(`04bb400`). The same class lives in the product: `task_cli.execute_intake`
decides to prompt on `sys.stdin.isatty()` alone, so an agent on Windows with an
inherited console, or stdin from `NUL`, is prompted. Candidate: prompt only when
stdin and stdout are both terminals and `--accept`/`--task-response` are absent.
Done when a Windows test with `NUL` stdin gets the draft envelope. Effort small.
No work authorized.

O-72, 2026-09-28 — **review** lens (T4, T6). Two different-model findings shared
a class: guidance text that was wrong for a case the tests did not drive. An
absolute `--config` was said to "resolve against the working directory", and a
failing `status` was told to run `status`. Both are fixed. Only `init`'s
`next_action` is executed by a test; the others are asserted by substring.
Candidate: a golden check that runs each runnable `next_action` in the refusal
rows, as the `init` case does. Done when every refusal row either runs its next
action or is marked prose-only. Effort small–medium. No work authorized.

O-72 follow-through, 2026-10-22 — **R6** lens.
[PR #293](https://github.com/Smart-AI-Memory/attune-harness/pull/293), merged as
`0def308` from candidate `ef4ab5e`, adds 17 bounded POSIX missing-registry and
path/status continuation checks through the CLI entry point. Five cases verify an
allowlisted **`init`** command and execute independently authored argv: two reach
the original review draft directly; three require explicit manual config
selection afterward. Twelve further cases retain explicit manual/prose
dispositions. Resulting drafts, evidence bindings and unchanged status records
are checked. All 28 exact-head PR CI checks passed, and the merged tree matched
the tested candidate. Original refusals and the initial malformed-fixture failure
remain retained. This completes only the selected audit slice; broader O-72,
shell execution, Windows recovery and observed human comprehension remain open.
Candidate: make the config selection explicit in Help and consider consistent
missing-registry diagnostics through the existing owners. Done when the selected
Help examples name each required selection and reach their documented next state
in deterministic fixtures. Effort: small guidance slice; runtime changes
separately scoped. This note authorizes nothing.

O-73, 2026-09-28 — **next-rung** lens (T2). Claude Code caches a plugin by its
version: a reinstall at 1.0.1 kept the old skill text. Under D30.2 the plugin
shares the package version, so skill fixes reach Claude users only at a
release. Candidate: keep that and say so in the runbook (done in #173), or give
the marketplace entry its own patch line. A ruling for Patrick, not a defect.

O-74, 2026-09-28 — **R6** lens (T5). `status --format markdown|html` now works
for every task, but assessment and repair tasks get the generic envelope
rendering (status, outcome, refusal, record, next action), not what was
assessed, against which criteria, with which evidence. That is the portable
journey's J3 ("inspect why it is called complete"). Candidate: per-profile
presentations in the existing `task_view`, starting with assessment. Done when
a completed assessment's Markdown lists criteria, verdicts and evidence
pointers. Effort medium. No work authorized.

O-75, 2026-09-28 — **process** lens. The seven first-run PRs form a stack
(#172, then #174 to #178; #173 on `main`), kept current by merge commits rather
than force-pushes, which need Patrick's approval. Merging it is the
"shepherd" delegation in AGENTS.md: squash in order, and `git rebase --onto`
each next head. The preferred reviewer (Fable 5.1) was out of usage credits,
so the reviews ran on Sonnet 5. Recorded so the merge order and the reviewer
are not rediscovered. No work authorized.

The entry a user would meet first is O-70: with Harness installed, `plan`
and `fix` are the verbs that still stop before they start.

O-76, 2026-09-29 — **user** lens (the live Claude Code receipt, recorded in
[the first-run spec](specs/first-run-journey/README.md)). The CLI guide's
`plan`/`build`/`status` examples use `--task-dir /tmp/my-work` (12 lines), and
on macOS every one is refused: `task_contract.safe_storage` rejects any
symlink among the directory's parents, and `/tmp` links to `private/tmp`
(checked with the 1.1.0 tool: `/tmp/my-work` refused, `/private/tmp/my-work`
accepted). `test` meets the same check through `test_change`. The refusal
names its cause but not the fix. The receipt also found `--test-root .`
refused as "Invalid relative input path", where the repository root is a
natural answer for a flat project. Candidates, smallest first: give the guide
a path outside `/tmp`, and add the resolved path to the refusal
("…; use /private/tmp/my-work"); or accept a symlink that is a system
alias the user did not create (`/tmp`, `/var` on macOS), which changes a
safety rule and is Patrick's call; and accept `.` for `--test-root`. Done when
the guide's `plan` block runs as printed on macOS in CI and the refusal names
the path to use. Effort small; the refusal and `.` touch `src/`. This note
authorizes no work. On macOS, a user who clears O-70 meets this next: the
guide's `plan` commands are refused even with a valid `work.json`.

O-76 follow-through, 2026-09-30. Patrick chose the smaller remedy and kept the
symlink rule. The guide's task directories now live under `~/harness-tasks`,
and the refusal names the link and the path to use ("…: /tmp links to
/private/tmp; use /private/tmp/my-work"). Still open: `--test-root .`, which
touches the saved `test_root` field and needs its own scope, and the guide's
`plan` block running as printed in CI, which waits on O-70's `work.json`.

O-77, 2026-09-30 — **user** lens (starter-files T3, #194). The path `init --for
plan` prints stops at `build` when the registry is the one `init` wrote. On a
scratch checkout with `init`'s demo registry, the printed preview gave a draft
and `--accept` gave accepted, but `build --allow-external` refused: "Build
proposals cannot carry review tools or policies". The demo participants carry
`retrieve`/`verify` tools and cannot propose files. The `next_action` says a
worker that proposes the change is needed, but it names none. With a command
worker in `--config`, the same request built and repaired the file. Candidate:
once T4 ships `examples/starter/`, have `init --for plan`'s `next_action` name
that registry for `--config`; or have `build`'s refusal say which participant
lacks what. Done when following `init`'s printed commands reaches a completed
build or a refusal naming the fix. Effort small. No work authorized.

O-77 follow-through, 2026-12-04. The same choice surfaced in the first
calculator preview in ChatGPT and Perplexity. Both needed another approval
after selecting the review-only registry. [PR #409](https://github.com/Smart-AI-Memory/attune-harness/pull/409)
puts the tutorial registry in the host skill and shows where to verify it
before approval. The [walkthrough test](../tests/test_cold_start_journey.py)
runs both documented previews and checks that one approval leads to a
completed build on revision 1 with the original protected test. A fresh
ChatGPT preview recorded the bundled registry on revision 1 and stopped
with no acceptance. The installed Perplexity package matched the uploaded
archive byte for byte. A fresh Perplexity preview remains unverified.

O-78, 2026-09-30 — **review** lens (#194's two passes). A verb that writes two
files and refuses in between left the first behind. T3's first pass found five
cases in which `participants.json` stayed after the request write refused;
fixed by one rollback over every write. The same shape is in T2's
`execute_fix`: the registry is written, then `probe.json`, and a failed probe
write leaves the registry (by reading; not reproduced). Candidate: the same
rollback in `execute_fix`, with one injected-failure test. Done when a failed
probe write leaves the project as it was. Effort small, `src/`, needs a
different-model review. No work authorized.

O-79, 2026-09-30 — **review** lens, the **bound** class again (#67, then #194
S2 and N1). A size bound was measured on something other than the bytes
written. `write_report` writes indented JSON in text mode, so CRLF on Windows,
and `plan --request` reads at most 1 MiB. A long-named 1,700-file checkout gave
a 1,051,370-byte request that `init` wrote and `plan` refused. Fixed in #194 by
measuring the written bytes, `os.linesep` included. Candidate: have the writer
take the reader's limit (for example `write_report(path, value, limit=...)`),
so the next writer-reader pair cannot drift. Done when every reader's limit has
a matching writer check or a note that none is needed. Effort small. No work
authorized.

O-80, 2026-09-30 — **next-rung** lens (T4). The build half of T4's worker is
proven: a 15-line command peer in the R2 journey's protocol completed the
build from `init --for plan`'s request. Still unproven: the repair turn
`fix-starter` needs, and the Windows run of `plan-starter`. Its preview-driven
unit tests are POSIX-only because `shlex` cannot read `list2cmdline` output,
but the R2 journey built on Windows. Candidate for T4's scope: one peer that
answers both turn kinds, and a note on whether `plan-starter` is required on
the Windows jobs. Done when both journeys pass in the six jobs or a skip says
why. No work authorized.

The entry a user would meet first is O-77: with T3 merged and before T4, the
commands `init --for plan` prints stop at `build`.

O-70 follow-through, 2026-09-30. Closed by the starter-files spec: T1 #191, T2
#193, T3 #194, T4 #198 and T5 #190. `init --for plan` and `init --for fix` write
the request and the probe, each checked by the verb that reads it, and the CLI
guide's `plan-starter` and `fix-starter` blocks run as printed in the
installed-wheel jobs. That is this entry's done condition. Release: 1.3.0, in
the October 6–11 window (Patrick, September 30). O-77 was subsequently addressed by #201; the remaining `--test-root .`
refusal stays tracked under O-76.

O-76 follow-through, 2026-09-30. The guide's `plan` block now runs as printed
in CI (T4 #198), which closes the second of the two items left open above.
Still open: `--test-root .`.

O-78 follow-through, 2026-10-01. `execute_fix` now rolls back what it wrote
when a later write refuses: the registry only if this run wrote it, and a
`.bak` it made. Tests inject a failed probe write with and without an
existing probe, and with a kept registry. Three mutants are caught.

O-04 follow-through, 2026-09-27 — **user** lens. PR160 commit review found its
execution snapshot still calling the now-completed Voyage campaign pending.
Main `38a5663909139a1811013c8f30d072a516c0067e` matches PR161's tested tree
`626f6450635ee59f9b4ed805a7f30c04f618ac87`; all sixteen PR161 checks passed.
Refresh the existing plan to distinguish completed live evidence from PR162's
unfinished compatibility/claim work and future observed acceptance. CLI
choices/defaults are an approved freeze decision. This closes the planning
snapshot correction, not O-04's final candidate journey map. No new opportunity
is needed; the user encounters accurate status first. This note authorizes no
additional work, spend, merge or release action.

O-04 follow-through, 2026-09-27 — **goal** lens. Main
`adbba126e435966df2ef2118bf69fdbda1316712` has the exact PR159 tested tree;
all sixteen PR checks passed. Live Voyage and observed candidate acceptance
remain distinct from those software results. The [updated release plan](project-plan.md)
keeps the existing two-week candidate gate and adds two weeks after stable release.
It selects small slices of O-04, O-09/O-16, Windows-traps follow-through and O-11,
with two hours per item and six hours total, instead of opening a new feature chain.
Done when the plan's maps/evidence links/guidance/timing report are accurate and
reviewed; skip any slice already closed by release work. The first user-facing
improvement is accurate supported-journey guidance. No new opportunity ID is
needed, and this entry authorizes no implementation, spend or release action.


O-04 follow-through, 2026-09-27 — **user** lens. Stable-v1 retrieval scope is
explicit: qualify Voyage, preserve local keyword retrieval and memory reads,
and defer automatic fallback and additional providers. Installed macOS wheel
checks with network denied and no credentials passed 42 retrieval/memory tests;
CLI routing probes return exit 2 with `unavailable` or `failed` for injected
Voyage errors without invoking local retrieval. These are bounded software
checks, not live-provider quality evidence. The [plan](plan-1.0.md#retrieval-scope-for-stable-v1)
and [user guidance](voyage-retrieval.md#failure-and-offline-behavior) record the
decision. Remaining work is the existing Voyage/plugin qualification gate;
this note adds no new feature or spending authorization.

O-04 follow-through, 2026-09-26 — **journey** lens. At main `1615ee7`,
PR147 supplies durable explicit memory/task capture and deferred-review state;
that closes the previously missing capture implementation, not automatic
fresh-session serving or the full capability inventory. The
[release-gate status](plan-1.0.md#release-gate-status--september-27-2026) now
separates implemented, evidenced and accepted work for S1–S9, with remaining
actions and decision owners. Candidate follow-up: keep those rows current as
reviewed changes merge, using the existing plan rather than another tracker.
Done when each gate has the required receipt and no source-only capability is
presented as an accepted user journey. Effort: bounded status maintenance at
merge milestones. The first opportunity a user meets is an accurate account of
what saving and returning supports. GUI expansion and other nice-to-haves stay
deferred behind current release gates. This note authorizes no new scope or paid
calls.


These notes explain how the opportunities developed. Read the current register
above for today's position. Five Task 6–8 reflection labels originally reused
O-13–O-17; they now point to the matching opportunity, with the old label retained
in parentheses. No experiment grade or receipt was changed.

O-12 follow-through, 2026-09-17: the [memory documentation journey](memory-documentation-journey.md)
reproduces a concrete acceptance blocker. After a Spec form is rendered, a source
change correctly invalidates Harness test evidence, but the unchanged Spec form
still accepts. Current-evidence validation is needed when the decision is consumed,
not only before publication. The negative receipt is retained; a bounded correction
needs expansion of this slice's documentation-only repair scope. No paid calls or
new gate subsystem are authorized by this entry.

O-12 correction, 2026-09-17: Patrick approved option A. The [bounded Spec
handoff repair](spec-test-handoff-results.md) now binds the test owner's record,
checks freshness on publication and every completion path, and preserves accepted
history. Source and installed qualification plus removal-of-guard tests pass.
Assessment→repair and automatic executor wiring remain opportunities; this closes
the demonstrated stale-decision defect, not the whole plan/build integration.

Related qualification lesson: nominally read-only Git inventory refreshed the
index and invalidated producing repair evidence. The same bounded repair disables
that refresh and distinguishes timestamp hints from actual captured bytes. Keep
inspection side effects in the O-11 latency investigation; do not add caching or
a new control system without measuring the existing path first.

Priority steering, 2026-09-17: Patrick is leaning toward publishing Harness and
deprecating Attune AI as soon as readiness supports it. Documented Harness release
blockers outrank optional shared enhancements; shared value precedes AI-only
enhancements. See [release direction](harness-release-readiness-direction.md).
This is neither a retirement deadline nor publication authorization.

O-12 plan/build follow-through, 2026-09-18: after the handoff correction closed,
Patrick directed continuation of the existing draft. [Task 1 preparation](plan-build-task1-results.md)
now fixes a JSONL export feature in a captured existing-code subtree and the exact
integration seams. Probes show the legacy task reader silently ignores unknown
XML and yields no tasks for non-plan content. The planned optional import bridge
must retain/disclose unsupported information and reject empty execution, while
preserving the existing parser. Native roles also require explicit operation
mapping. These are requirements within the existing ladder, not new side features.

Reflection checkpoints should update an existing entry when evidence changes,
record a newly discovered opportunity when warranted, or close one with a reason.
Capture does not approve implementation, create a reminder or change task gates.

O-12 Task 2 reflection, 2026-09-18: the new shared contract separates declaration,
control availability, decision authority and execution evidence. A host's supported
control list is not a receipt that the control ran. Keep that distinction in the
Task 4 runtime. Task 6 also needs an explicit plan-content identity: the existing
Spec owner saves acceptance in an HTML state comment inside the plan, so hashing
the entire mutable plan as both input and approval storage would invalidate itself.
The current generic artifact capture intentionally binds exact bytes; the bridge
must qualify a canonical executable-content projection and retain the original
artifact identity, without ignoring material edits. This is a bounded integration
opportunity within the accepted ladder, not another approval system.

O-12 Task 3 reflection, 2026-09-18: a current proposal must not silently become
a fresh one because the generic revision API refreshes source/configuration.
The staging path now requires unchanged inputs inside the revision owner; a
negative race test and guard-removal probe detect regression. Native planning
also lets the host bind control metadata while the participant returns substance,
building on the earlier memory-worker interface findings. Actual native planning
competence and semantic fidelity remain the Task 8 qualification boundary.

O-12 Task 4 reflection, 2026-09-18: creation needs its own failure policy. An
exclusive create prevents overwriting a collision but can leave partial bytes
after a crash. Task 4 journals that uncertainty and requires explicit observation;
it never equates a visible file with a durable success or deletes ambiguous
content. The broader Task 6 intervention path should explain partial-file and
interrupted-control evidence clearly and offer a bounded recovery decision. It
must not turn “retry” into permission to erase an unexplained file. Full power-loss
and concurrent-writer qualification remain separate from process-death tests.

Task 4 test reflection: a scope-removal mutant initially survived because the
chosen unsafe input also violated a separate preimage guard. Use an independent
valid-looking out-of-scope creation when testing the scope boundary. The corrected
case detects that guard removal. Passing negative tests alone did not establish
that the intended guard was carrying the protection.

O-12 Task 5 reflection, 2026-09-18: retain two distinct judgments in the result.
The protected feature check rejects a wrong implementation even when its generated
test passes through the actual pytest route. A completed effect, a successful
generated test, a reviewer opinion and human acceptance are different evidence.
The existing test handoff now derives scope from a completed dependent build and
rechecks its producer; it must not turn a stale passing test into fresh authority.

O-12 Task 6 reflection (formerly labeled O-13), 2026-09-18: bind executable intent separately from mutable
Spec progress. Import now retains the original file hash and canonical content,
while excluding only the trailing Spec-owned state comment from the planning
freshness hash. Keep the stricter effect snapshot until coordinated state writes
have their own qualification; broad hash exclusions would hide material drift.

O-12 Task 6 guard trials (formerly labeled O-14): isolate the earliest authority check and the exact
verified-step boundary. An integration test can still reject a bad action after
a guard is removed, hiding that guard's absence. Retain both the direct negative
and complete journey checks. The first 3/5 detection result is preserved beside
the repaired 5/5 result.

O-07 Task 7 reflection (formerly labeled O-15), 2026-09-18: qualify dependency packaging as part of the
journey. An installed Harness wheel using a candidate Spec source path is useful
integration evidence but does not prove the complete installed route. Task 7
therefore builds the optional owner as an isolated wheel and runs the actual
console script outside both repositories. Standalone Harness release still needs
an explicit decision on packaging/availability of that optional Spec owner.

O-19 Task 7 testing opportunity (formerly labeled O-16): own subprocess diagnostic streams explicitly.
The MCP SDK default stderr retained an import-time pytest capture object, making
the existing transport test order-dependent. A real owned test log removes that
accidental dependency while preserving the actual transport and memory checks.

O-23 Task 8 preparation (formerly labeled O-17), 2026-09-18: retain an explicitly wrong but structurally
valid plan as a semantic scoring control. It can copy the corrected goal and
criteria while proposing to discard unknown/refuted findings. The host correctly
validates structure, not meaning. This observed boundary supports evaluating native
planning outcomes independently of schema success; it does not call for another
router or a keyword-based semantic gate. The wrong serializer also fails the
protected oracle while a trivial generated test passes.

O-18 Task 8 native comparison, 2026-09-18: move copied control metadata out of
model reasoning. All 12 plans failed an unstated exact-text duplication check;
11 workers confused the outer work ID with the accepted step ID. Source-preserving
diagnostics recovered structural validity for 11 plans and passed the actual
oracle for nine worker sources. Original failures remain failures. Bounded next
step: repair host binding and role contracts, preserving wrong-goal, scope,
authority and stale-evidence negatives. This is Task 8 corrective work, not a
reason to add a stronger router. [Evidence](plan-build-native-results.md).
Status update: host step binding and criterion staging are implemented and locally
qualified in the [contract correction](plan-build-contract-correction-results.md).
The separately approved v2 confirmation now accepts 12/12 original replies.
Luna and Astra each pass all four planner/worker cases; connected native handoffs
remain unqualified. See [confirmation evidence](plan-build-contract-confirmation-results.md).

O-19 Task 8 artifact evidence: direct serializer tests passed three implementations
that failed the actual CLI. Two had an imported-class versus __main__ identity
trap; one duplicated findings in the header. Preserve the CLI in future protected
oracles and apply the same handoff check to adjacent journeys when scoped. The
defects are in disposable model proposals, not shipped exporter code.

O-20 Task 8 planning/transport boundary: routine alternatives became unanswered
human gates, and verification-only tasks exceeded the supported build profile.
Clarify which decisions require people and expose executable profile constraints
through role-specific grammar. Separately, unused native startup integrations,
skills truncation and provider-internal turns limit timing attribution. Qualify
per-child isolation and turn accounting before another paid latency comparison;
preserve the user's configured integrations. Both opportunities refine existing
owners rather than introduce commands or permanent committees.
Status update: role-specific guidance and executable planning constraints now
have local qualification. Startup isolation and provider-turn accounting remain
open; the proposed next role confirmation makes no comparative-latency claim.

Confirmation update: all six planners now stage within the ordered build profile
without unanswered routine choices. The remaining transport caveats were observed
again, so measured output durations still do not establish desktop latency.

O-21 Contract correction: models need supplied preimage digests for modified
files. The original build prompt supplied source text but expected SHA-256 without
hashing tools. Version 2 now includes each exact path and accepted preimage in
the reply template, independently rechecked by the host. Covered by actual
dependent-build and changed-preimage tests; native multi-step use remains part
of Task 8's connected-journey qualification.

O-22 Native confirmation: Luna's four clean planner/worker cases used an estimated
0.57568 Codex credits; Astra's four clean cases used 29.71750. This supports testing
Luna in the connected journey with stronger review and protected checks. Two
repetitions per role do not establish a reliability rate or justify removing
review. Stronger critic/reviewer roles still need actual outcome evidence.

O-23 Preserve known bad artifacts as review controls. Fable's fresh worker again
used a runtime class-identity check that passes direct serialization but fails
the CLI. A next reviewer trial can use that unchanged artifact to test whether
the reviewer identifies the handoff defect; the protected oracle remains required
even if the reviewer misses it. One planner also made a minor unsupported claim
about printing records. Keep factual qualification distinct from a functional
failure and from optional wording advice. Both controls can be prepared locally
without buying a replacement response merely to make the screen green.

O-24 Connected comparison, 2026-09-18: test setup belongs to the host runner.
The scripted supplemental tests imported the acceptance harness, whose import
side effect exposed checkout/src. Fresh Astra tests used ordinary package imports
and the frozen runner instead reached the installed package. All six unchanged
supplemental tests pass with the correct source path. Qualify the runner with
ordinary tests and a deliberate installed-package shadow; preserve the original
failed journey. This is an experimental handoff correction, not evidence that
the native implementation needs repair. [Evidence](plan-build-connected-results.md).

Qualification update: the protected fixture runner now selects checkout/src,
checks actual import origins, rejects empty discovery and propagates failure.
Source and installed replay routes pass; 4/4 guard removals are detected.
Fresh native completion remains a separate observation.

O-25 Connected comparison: distinguish an omitted response field from an empty
decision list. Luna preserved the goal but omitted required choices. Explain the
explicit empty-list form in the existing planner grammar and retain rejection of
missing/malformed decisions; do not silently infer that the user has no unresolved
choices. Inspect the actual structured-output boundary before considering a
stronger router. One original failure does not overturn earlier bounded success.

Qualification update: explicit empty-list guidance is implemented; strict
rejection and preservation of existing human choices are covered locally.
The first fresh planner reply includes `choices: []`; one success does not
establish a reliability rate. The connected confirmation is still in progress.

O-26 Connected comparison: the synthetic pending-task correction exercised actual
acceptance invalidation and preservation, but Astra's plan already included the
same reconstruction check. Retain that narrow success and use a materially new,
bounded pending requirement when qualifying adaptation to changed intent. Avoid
claiming novel human steering from a redundant assertion.

O-27 Connected comparison timing: the first upheld control finding returned in
19.67 seconds, but the durable combined grade was written 298.46 seconds after
the first request. Inspection/orchestration gaps matter alongside model runtime.
Record semantic-assessment and actual presentation timestamps separately in the
existing experiment evidence; do not invent desktop latency from transport or
renderer timing. No new runtime telemetry service is implied.

O-28 Fresh connected confirmation: carry assessed planning findings into the
existing build handoff. Astra identified a medium omission of the exact finding
record envelope in Luna's plan; the protected oracle already specified it, and
Luna's exporter implemented it correctly. The retained worker request does not
contain the critic finding identifier, and work_build.turn supplies intent,
step, source and probes without the planning critique. Preserve the original
experiment; investigate a bounded handoff that retains actionable findings and
their disposition without automatically rewriting an accepted plan or promoting
advisory wording into a blocking requirement. This observed success does not
qualify critique transfer when the finding is absent from the protected oracle.

O-29 Fresh confirmation: compatibility checks need an external pre-change
expectation. Luna's CLI changed default Markdown punctuation; the old protected
test compared the new CLI to the new markdown() implementation and passed.
Direct before/after output exposed the regression, stopping the trial at four
calls without consuming its last two. The local oracle now embeds normal and
empty-input stdout captured before worker effects, inside the existing protected
acceptance file. Six focused cases and removal of the equality guard establish
that this known false green is detected. This corrects the experimental oracle;
the original native failure is preserved. Retained passing Astra artifacts still
pass, and this success does not qualify a fresh native completion.

O-30 Fresh complete-journey trial: qualify repair/retest/resume using a real
generated-test failure. Planning, exporter and CLI succeed, including captured
default compatibility. A supplemental assertion indexes status on the outer
record instead of its nested finding; the actual runner fails and Harness stops
with needs_revision. Failed resume dispatches no extra call and incomplete
completion evidence is rejected. A separate one-line diagnostic correction passes
four supplemental and four protected checks without changing the original.
Use this retained failure to test bounded correction, authority invalidation,
preserved completed work and final review through existing owners. Do not treat
diagnostic success as native completion or restart whole journeys until green.

O-30 update, 2026-09-18: the local recovery qualification found that the existing
revision boundary refused settled failed-task probes. The bounded correction is
now qualified (351 source and 351 installed checks; 3/3 guard removals detected).
An installed replay retains the failure and repairs only the test under fresh
Spec authority, preserving exporter/CLI bytes and rejecting stale completion.
Native guided repair and final review remain separate proposed evidence; see
[the recovery result](plan-build-repair-resume-results.md).

O-31 Native trials should qualify the launcher before consuming an allocation.
The first guided-repair attempt failed during local Codex initialization because
the outer workspace sandbox blocked local state writes. An explicit host-access
initialize handshake succeeds without starting a model turn. Use that bounded
startup check before later allocations, preserving the participant's read-only
sandbox and the Harness effect owner. Do not infer zero billing from absent
usage, retry an unresolved journal, or add a permanent service for this check.

O-32 Rejected participant data must remain inspectable. The native repair returned
the faulty test unchanged; its rejection made the paused owner unreadable because
validation decoded the persisted raw reply again. The bounded correction now
retains terminal rejected replies as readable failures and resumes them without
another call, while preserving refusal of effects/completion and malformed host
metadata. It passes 362 source/installed checks and catches 3/3 guard removals.
The accepted experimental objective also now carries the observed failure rather
than asking generically to add tests. Native benefit remains unproven; avoid
repeated prompt changes around one case without a strategy review.

O-33 Compare models on fixed handoffs before changing routing. Patrick questioned
another Luna-only retry after the unchanged repair. The prepared screen uses one
retained guided failure and two new injected defects, equivalent case inputs,
two repetitions and actual preservation checks. It separates role-specific
repair evidence from earlier memory-sorter results. Measure cost/time including
failed attempts; a cheap response is not necessarily a cheap successful outcome.
A green-but-weakened-test control demonstrates why executable success and semantic
preservation must remain separate. This is a bounded experiment, not a new router
or a claim that a stronger model is better. [Prepared comparison](plan-build-repair-model-preparation.md).

O-34 Investigate response size as part of bounded repair latency. In the approved
repair-model screen, a one-value CLI default correction still returns the entire
source file. One Sol response also rewrites equivalent quotes, Unicode literals
and escape expressions, increasing inspection work without a demonstrated defect.
Log response bytes, model time and inspection/disposition time separately. A
future experiment could compare full-file proposals with a host-bound targeted
edit using the same preimage, scope, preservation and execution checks. This is
a hypothesis about possible savings, not a causal timing result or authorization
to add an edit protocol. Finish the fixed comparison and native journey first.

O-33/O-34 update, 2026-09-18: the completed screen passes 18/18. Luna remains the
provisional candidate on observed cost (1.123814 credits for six repairs versus
Sol 22.555440 and Astra 55.894750). Sol has the lower median native time; Luna has
the lower total. Preserve case-level results rather than claiming a stable speed
ranking. Full-file source replies span 631–9,685 bytes; actual local evaluation
averages about 1.25–1.28 seconds, while native responses take 17.4–99.4 seconds.
Inspection/scheduling and renderer latency are separate concerns; no causal
response-size result follows. [Results](plan-build-repair-model-results.md).

O-35 Expanded Luna/Sol trial: semantic preservation must cover behavior outside
the requested fix, even inside an allowed file. Luna's original ls04 reply fixes
the CLI default but replaces the async/sync declaration prefix with literal
`def`. All eight frozen tests pass; Astra's session inspection rejects the
unrelated behavior regression. A separate synthetic `api_claims` diagnostic
confirms the before/after difference without executing the sample declaration.
Consider adding async/static-signature compatibility coverage after this frozen
comparison. Preserve the original failed grade and frozen oracles; the new
diagnostic is supporting evidence, not a mid-experiment scoring change.
[Diagnostic](receipts/plan-build-repair-contenders-native-2026-09-18/diagnostics/ls04/async-signature.json).

O-34/O-35 realized opportunity, 2026-09-18: Patrick called the control work a
breakthrough and an opportunity realized. After closing the broader trial, the
separate zero-model body-only replay prevented the unrelated renderer edit while
retaining the useful target repair. Replay-only exit-code checks still rejected
the within-function decision-ordering defect. Twenty reference repairs, twenty
scope-escape controls, twenty stale-source controls and twelve boundary unit tests
pass; all original grades and 17,216 prior receipts remain unchanged. This realizes
the bounded edit/preservation opportunity locally. Fresh model response cost,
latency and reliability remain unmeasured; the original contaminated trial stays
flagged. [Body replay](plan-build-function-body-replay-results.md).

O-36 Make the control outcome useful to the person doing the work. Patrick asked
for one blog post about potential savings and improvements to the user journey,
plus examples of warnings and other guidance. The
[blog draft](blog/controls-savings-user-journey.md) and
[message examples](user-guidance-examples.md) are prepared. They distinguish
measured worker-cost differences from proposed body-only savings, and distinguish
optional advice, blocked work, failed checks, unknown outcomes and completion.
Examples include the observed skill-context warning, stale source, scope escape,
budget stops, progress and durable decision fallbacks. All new message copy is
labeled proposed; no runtime/UI support, publication or additional paid trial is
claimed. A later bounded implementation should verify user understanding and
recovery across the existing grammar before claiming UX improvement.

O-36 extension: Patrick asked whether normal use could reduce technical debt.
The blog now explains the opportunity to close testing gaps and repair shared
interfaces using observed failures, while distinguishing prevention of new
regressions from removal of existing architectural debt. Avoid accumulating
duplicate controls, noisy warnings or special cases; record larger refactoring
separately instead of expanding routine repairs. Net maintenance savings have
not been measured, and this discussion authorizes no automatic cleanup feature.

O-36 prompt-enhancement extension: Patrick identified refinement as another
potential contributor to debt reduction. The blog and tenth guidance example now
cover upstream prevention: use known context, expose material uncertainty and
make the agreed outcome testable before implementation. Preserve intent, scope,
permissions and optionality; clear terse requests need no extra intake ceremony.
Measure requirement corrections and repeated repairs alongside clarification
effort. This is an opportunity hypothesis, not evidence produced by the body
replay, a new implementation authorization or a change to refinement settings.

O-36 evidence clarification: Patrick reports having seen several long prompts
improve through ambiguity removal. Retain this as an observed user benefit in
clarity, rather than describing every benefit as hypothetical. Downstream effects
on rework, maintenance cost and technical debt remain unmeasured. Improvement
means clearer preserved intent, not necessarily fewer words; resolve uncertainty
from evidence or clarification instead of silently choosing an interpretation.

O-36 publication destination, 2026-09-18: Patrick directed integration of the blog
and its associated content into smartaimemory.com **after he approves the content**.
That approval is pending. Website integration and publication have not started.
The [integration handoff](handoffs/smartaimemory-controls-article.md) identifies the
two working drafts, the approval condition and the public-link/content checks.

O-37, 2026-09-19: product
modules named like tests. While inspecting the source distribution before a first
PyPI publication, Patrick noticed `test_change.py`, `test_cli.py`,
`test_execution.py` and `test_scope.py` inside `src/attune_harness/`. They are
product code for the `attune-harness test` command, not tests, and must ship. The
`test_*.py` names match pytest's default discovery pattern, so they read as
misplaced tests to people and tools. No defect is observed: `testpaths = ["tests"]`
keeps pytest out of `src/`, and the modules define no test functions. Candidate
follow-up: move them to a subpackage such as `attune_harness/testing/` (`cli.py`,
`scope.py`, `execution.py`, `change.py`). The rename touches package imports,
changes module hashes that existing receipts bind, and needs its own regression
pass, so it is recorded separately and does not block publication. Effort: small
to medium. Nothing is renamed or authorized by this note.

**Status, September 23, 2026: open.** Four `src/attune_harness/test_*.py` product modules remain; unchanged.

O-38, 2026-09-19: pinned
GitHub Actions target Node.js 20. The TestPyPI rehearsal run 35476747591 raised a
deprecation annotation on its `build` and `verify_testpypi` jobs: three pinned
actions target Node.js 20 and are being forced to run on Node.js 24. The pins are
`actions/checkout@11d5960a326750d5838078e36cf38b85af677262` (v4),
`actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065` (v5) and
`actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02` (v4). The same
three SHAs are pinned in `qualification.yml`, so the library qualification matrix
is affected as well as `publish-pypi.yml`. No defect is observed: the jobs ran and
the rehearsal was not blocked. Candidate follow-up: bump each pin to a current
release that targets Node.js 24, keeping full-SHA pins with the version comment,
in every workflow on every branch that carries them. New pins change the workflow
on a release branch, so qualification and a `publish=false` dry run must pass
again before the next real publish. Effort: small. Nothing is bumped or authorized
by this note.

**Status, September 23, 2026: open.** The Node 20 deprecation warning still prints on every job; the pinned action SHAs are unchanged.

**Status, September 23, 2026 (overnight run): in #93 (open, reviewed): the three Node 20 pins become checkout v7.0.1, setup-python v7.0.0 and upload-artifact v7.0.1 in all four workflows, 21 pins; `publish-pypi.yml`'s copies need a `publish=false` rehearsal before the next real publish, which the runbook's step 4 now says.**

**Status, September 23, 2026 (afternoon): #93 merged (`1dd10a5`); the three pins are on their Node 24 releases. The publish workflow's copies of the pins still owe a `publish=false` rehearsal before the next real publish; that is an unnumbered note below.**

O-39, 2026-09-19:
`ubuntu-latest` moves to Ubuntu 26. The same rehearsal run 35476747591 carried a
notice on `build`, `publish_testpypi` and `verify_testpypi` that the
`ubuntu-latest` label will migrate to Ubuntu 26 beginning October 19, 2026
(actions/runner-images issue 14748). `publish-pypi.yml` runs those jobs on
`ubuntu-latest`, and the `qualification.yml` matrix uses `ubuntu-latest` alongside
`macos-latest` and `windows-latest`. No defect is observed. The risk is that the
runner image changes underneath a release without any change to the repository,
so a qualification pass recorded before the migration does not describe the image
used after it. Candidate follow-up: either pin `ubuntu-24.04` in both workflows so
the image changes only by a reviewed commit, or let the label float and treat the
first qualification run on Ubuntu 26 as evidence to read before relying on it for
a publish. The macOS and Windows `-latest` labels float the same way and deserve
the same decision. Effort: small. Nothing is pinned or authorized by this note.

**Status, September 23, 2026: open.** Watch item; `ubuntu-latest` has not moved yet.

O-40, 2026-09-21: make
Redis-backed memory the recommended install for 0.2.0. After 0.1.0 was published
(run 35564794974, commit `8fc26a4`), Patrick observed that the README should have
recommended a `[redis]` extra as the default install. It could not have: 0.1.0
declares seven extras (`tokens`, `verify`, `rag`, `voyage`, `review`, `mcp`,
`memory-native`) and none is `redis`. `pip install "attune-harness[redis]"` against
0.1.0 warns that the extra does not exist and installs the bare core. No Redis
client is imported anywhere under `src/attune_harness`; the two matches for the word
are a comment in `attune_bridge.py` and the substring in "redispatch". The published
`memory-native` extra is a pinned Anthropic API transport for memory proposals, not
the Redis-backed direction, and its name is now permanent. The 0.1.0 page on PyPI is
frozen, so nothing about this can be corrected there; it can only be different in
0.2.0. The intent is already recorded: the
[native memory scoping note](specs/native-memory/scoping.md), direction N3, puts
Redis behind an optional `[redis]` extra, lazily loaded like the Voyage and MCP
extras, with a stdlib file backend in the base for people who do not run Redis, the
backend chosen at startup, and a configured but unreachable Redis reported as
unavailable instead of a write being diverted to files. Task 4 of that note's
candidate ladder ("Backend interface and Redis extra") is this work. Two things are
undecided. First, what "recommended" means beside a base that must stay stdlib-only:
the 0.1.0 README leads with a core that has no dependencies and needs no server, and
the clean-install check on 2026-09-21 confirmed zero packages pulled. A README that
shows `pip install "attune-harness[redis]"` as the recommended line and keeps the
bare `pip install attune-harness` beside it as the no-server option would hold both
claims; making Redis a hard dependency would not. Second, packaging: move the backend
into Harness under the extra, or republish `attune-redis` without its hard
`attune-ai>=3.5.0` dependency. The scoping note found the backend looks portable but
had not verified that `memory.py`, `config.py` and `signals.py` import cleanly with
attune-ai absent. Candidate follow-up: run that import check first, because it
decides the packaging question cheaply; then scope ladder Task 4 in the successor
spec. Done when, in a fresh environment with attune-ai absent,
`pip install "attune-harness[redis]"` yields a working Redis-backed working memory;
the bare install still pulls zero dependencies and uses the file backend; an
unreachable configured Redis is reported as unavailable and is distinct from "no
matching memory"; CI exercises the Redis backend against a real server on at least
one platform; and the README's qualified table says which platforms the Redis path
is and is not qualified on. An empty or alias `redis` extra added only so the install
line resolves is rejected: it would recommend an install that does nothing. Extra
names are permanent once published, so `redis` should be chosen deliberately against
the existing `memory-native`. Effort: larger; it crosses packaging, a new backend
interface and live qualification. Whether Task 4 can start before ladder Tasks 1 to
3 is not settled: the ladder is sequential only where a task consumes the previous
result, and working memory does not obviously consume the file-tier readers, but
that is an inference to confirm in the successor spec, not a finding. Nothing is
built, renamed, scheduled or authorized by this note.

**Status, September 23, 2026: closed.** D15 and D16 (September 22): the base install carries the journeys and `[redis]` delivers the Redis backend; shipped in 0.4.0 (#64, #66, #67).

O-41, 2026-09-21: open the
harness's own run-record readers with Windows delete-sharing. 0.1.0 shipped a bounded
fix (`8fc26a4`) for the defect that blocked the release: `RunStore.save()` replaced
`record.json` once with no retry, Windows refuses to replace a file another handle
has open, and the resulting `PersistenceError` stops all further dispatch in an MCP
session by design. The reproduction (scratch commit `8f59e9e`, run 35561326066)
failed on Windows with `[WinError 5] Access is denied` and passed on macOS and
Ubuntu. The shipped fix retries `os.replace` on `PermissionError` every 5 ms for up
to `REPLACE_RETRY_SECONDS = 2.0`, then fails closed as before. That treats the
symptom on the writer's side. The limit is stated in the 0.1.0 README and changelog:
a process that holds the record open for more than about two seconds still fails the
run. Part of the contention is the harness's own. `load_record` in
`review_store.py` reads through `features.read_text`, which uses `path.open('rb')`,
and Python's `open` on Windows does not request `FILE_SHARE_DELETE`, so every
harness reader (`status`, `resume`, recovery, the polling MCP test) is itself a
handle that blocks the replace for as long as it is open. Candidate follow-up: on
Windows only, open run records for reading with delete-sharing (through
`CreateFileW` with `FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE` and
`msvcrt.open_osfhandle`, stdlib only, no new dependency), leaving the POSIX path
untouched. Hypothesis, not tested: with the reader sharing delete access, the
writer's replace succeeds on the first attempt while the reader still holds its
handle, so harness readers stop contributing to the retry at all. Done when a
Windows-only test holds a harness-opened read handle indefinitely and `save()`
succeeds without entering the retry loop; the existing
`test_save_still_fails_closed_when_record_stays_open` still fails closed for a
handle opened without delete-sharing; and qualification is six of six green. This
does not help against third-party handles (an indexer, antivirus, an editor), which
is why the bounded retry stays. Whether to then shorten or keep the two-second
budget is a separate decision to make from evidence, not now. Effort:
small to medium; the change is a few lines but it is Windows-only file-handle code
in a fail-closed persistence path, and CI is the only place it can be verified.
Nothing is changed or authorized by this note.

**Status, September 23, 2026: open.** The readers still open without delete sharing; `features.replace_file` retries the writer instead. Windows trap 4 records it.

O-42, 2026-09-21: the 10 s
`observe` deadline in the MCP cancellation test.
`tests/test_mcp.py::test_sdk_cancellation_retains_started_call_receipt` polls for a
pending receipt through a local `observe` helper with a fixed deadline of 10 seconds
(`asyncio.get_running_loop().time() + 10`), inside an SDK client created with
`read_timeout_seconds=5`. When the Windows record-replace defect stopped dispatch,
the receipt never reached disk and the test spent its full 10 seconds before failing
(runs 35559398300 and 35560396368). The original failure message reported only the
saved record, which hid the cause; scratch commit `8f59e9e`, carried into `8fc26a4`,
made the timeout report what the tool call returned as well. The deadline was not
the defect. Junit timings ruled out a tight budget before the cause was known: the
sibling SDK test does spawn plus real calls in about 2.5 s on the same runners, and
after the fix this test took 2.1 to 3.0 s across four Windows jobs (runs 35562268487
and 35562701896). Two things remain worth a look. First, the deadline is a bare
literal with no stated relation to the code it waits on, and it now sits beside a
writer that may legitimately spend up to 2.0 s per save under contention, so several
contended saves in one test could approach 10 s on a slow runner and fail for a
reason that is not a defect. Second, a pass records nothing about how close it came.
Candidate follow-up: name the deadline as a constant with a comment stating what it
bounds and how it relates to `REPLACE_RETRY_SECONDS`; include elapsed time in the
timeout assertion message; and decide from a few weeks of junit timings whether 10 s
is right, rather than raising it pre-emptively, because a longer deadline would have
made this defect slower to notice, not easier to diagnose. Done when the constant and
message are in place and qualification is six of six green. Effort: small. Nothing
is changed or authorized by this note.

**Status, September 23, 2026: open.** `tests/test_mcp.py` still holds the bare ten-second literal.

**Status, September 23, 2026 (overnight run): in #94 (open, reviewed): the deadline is `RECEIPT_DEADLINE_SECONDS = 5 * REPLACE_RETRY_SECONDS` with its reasoning, and a miss reports how long it waited. Not raised.**

**Status, September 23, 2026 (afternoon): #94 merged (`e9be36a`). The junit collector the note's decision needs is an unnumbered note below.**

O-43, 2026-09-21:
`docs/handoffs/` is ignored on one branch only. Both release handoff notes
(`first-pypi-release-2026-09-19.md` and `release-0.1.0-windows-fix-2026-09-21.md`)
state that `docs/handoffs/` is gitignored. That is true only on
`wip/local-snapshot-2026-09-19`, where `.gitignore` line 30 reads `docs/handoffs/`.
`main` and `release/0.1.0rc1-packaging` have no such rule: on both, the directory
shows as untracked (`?? docs/handoffs/`), as does `docs/reflections/` in the main
checkout. The notes were written while the `wip` branch was checked out, which is
how the claim came to be recorded as general. No file from the directory is tracked
on any of the three branches, and nothing leaked: the 0.1.0 release commits added
files by name, as the handoff instructed. The exposure is that the repository is
public and the directory holds session notes, run IDs, draft articles and
qualification output, so a single `git add -A` or `git add docs` on `main` or a
release branch would publish them. Candidate follow-up: add `docs/handoffs/` (and
decide about `docs/reflections/`) to `.gitignore` on `main`, so every branch cut
from it inherits the rule. Do not add it to the published release line by itself: a
commit there starts a qualification run and moves the branch head away from the
tagged, published SHA for no product benefit; let it arrive through whatever
reconciles the lines. Until then the working rule stands: add files by name. Done
when `git status` on a fresh checkout of `main` with a populated `docs/handoffs/`
shows a clean tree, and the two handoff notes no longer make the general claim
(the 2026-09-21 note's worktree copy is already corrected). Effort: small. Nothing
is changed or authorized by this note.

**Status, September 23, 2026: open.** `docs/handoffs/` is still not in `.gitignore` on `main`; the drafts stay untracked by hand.

**Status, September 23, 2026 (overnight run): closed by #89 (merged): `docs/handoffs/` and `docs/reflections/` are ignored on `main`; 22 files under them were already tracked and stay so; a new note is added with `git add -f`; both handoff notes record when the rule landed.**

O-44, 2026-09-21: the
published 0.1.0 source is on no line that future work starts from. Three lines
diverge from the same merge base, `7eabe58`, and none contains another. `main` is 3
commits ahead of the base (`da99bb3`, `3607e4f`, `82efb27`, all CI registration) and
reports version `0.1.0.dev13`. `release/0.1.0rc1-packaging` is 5 ahead (`ff05cfa`,
`361bdcb`, `afa415f`, `c4fc89d`, `8fc26a4`), reports `0.1.0`, and its head is the
commit published to PyPI by run 35564794974 and tagged `v0.1.0`.
`wip/local-snapshot-2026-09-19` is 24 ahead, reports `0.1.0.dev14`, and is the only
line carrying this log, `docs/specs/native-memory/scoping.md` and the
`docs/handoffs/` ignore rule. The consequence that matters: the Windows
record-replace fix exists only on the release line. `review_store.py` on `main` and
on `wip` has no `_replace` helper and no `REPLACE_RETRY_SECONDS`. A 0.2.0 cut from
either would ship without a fix that 0.1.0 has and would reintroduce the Windows
failure that blocked this release. Neither has the `## 0.1.0` changelog entry or the
PyPI README. `main` additionally lacks `LICENSE` and `docs/cli-guide.md`; `wip` has
its own copies of both, which were not compared with the release line's. The tag keeps the published source reachable, so nothing is lost today;
the risk is at the next release. A trial merge of the release line into `main`
(`git merge-tree`, nothing written) reports two conflicts. One is
`.github/workflows/publish-pypi.yml`, add/add: `main` deliberately carries an inert
registration stub, which is why the guardrail says never to dispatch from `main`,
while the release line carries the real workflow. That conflict needs a decision,
not a mechanical resolution: keep the stub on `main` and the real workflow only on
release branches, or promote the real one and rely on the `pypi` environment's
branch policy and required reviewer. The other is `tests/test_mcp.py`, a content
conflict. `wip` against the release line was not trial-merged. Candidate follow-up:
decide which line is the trunk for 0.2.0, then bring the five release commits onto
it (merge, so the published SHA stays an ancestor, in preference to cherry-picks
that would make the fix look new), resolve the workflow question explicitly, set the
next development version, and qualify the result. Separately decide what becomes of
`wip`'s 24 commits. The release branch itself should stay where it is: the `pypi`
environment's branch policy names it, the published README's links resolve through
`v0.1.0`, and that tag must not move again. Done when a single line contains
`8fc26a4` as an ancestor, carries the Windows fix, this log and the scoping note,
reports a development version above `0.1.0`, and passes qualification six of six;
and the workflow decision is written down where the guardrails live. Effort: medium;
the merges are small but the workflow decision and the fate of `wip` are judgment
calls, and everything lands on a public default branch. Nothing is merged, moved or
authorized by this note.

Follow-through, 2026-09-21 (same day), on the entry above. Patrick chose `main` as
the trunk and asked for the reconcile. PR 5
(`claude/reconcile-release-0.1.0-into-main`) merges the release line into `main`,
sets `0.2.0.dev0`, and carries the `docs/handoffs/` and `docs/reflections/` ignore
rules. Three things in the entry above were wrong or incomplete and are corrected
here instead of being edited away. First, "five release commits" understated it:
`361bdcb` carried a whole runtime snapshot, so `main` gains about 35 source modules,
the published 0.1.0 runtime. Second, the workflow question had a cost the entry did
not see: the 0.1.0 line ships
`test_workflow_keeps_production_final_and_testpypi_rc_routes_separate`, which asserts
on the real workflow's content, so keeping `main`'s stub would have left
qualification red. Patrick chose to carry the real workflow on `main`. Publishing
from `main` stays blocked by GitHub itself: the `pypi` and `testpypi` environments
each require `silversurfer562` as reviewer and restrict deployments to a named
non-`main` branch, so a future release branch must be added to the `pypi`
environment's policy before it can publish. Once on the default-branch scan path the
workflow drew three high CodeQL `actions/cache-poisoning` alerts for checking out
`inputs.release_sha`; commit `4a7723b` checks out `github.sha` instead, which the
existing `GITHUB_SHA == RELEASE_SHA` guard makes the identical commit, and the alerts
closed on re-scan. The workflow is therefore no longer byte-identical to the one that
published 0.1.0. CodeQL never scanned it on the release branch, which is worth
remembering: a workflow that lives only on release branches is unscanned. Third, the
"done when" asked for `8fc26a4` to be an ancestor of the trunk. `main`'s protection
makes that unachievable: it requires linear history, which refuses a merge commit,
and signed commits, which rules out GitHub's rebase-merge, leaving squash, as PRs 1
to 4 used. After a squash `main` has the 0.1.0 content and the Windows fix but not
the ancestry. The tag `v0.1.0` keeps the published commit reachable. The practical
cost is that `release/0.1.0rc1-packaging` can never be merged cleanly again, so
future release branches should be cut from `main`. State at the time of writing:
PR 5 at `4a7723b`, qualification six of six green on push and pull_request, CodeQL
green, zero open alerts, merge state clean, not merged; merging is Patrick's. Still
open from the entry above: the fate of `wip`'s commits, which still lack the Windows
fix and fail qualification on Windows in `qualify_platform.py` with a
`TimeoutExpired` that predates 2026-09-21.

Outcome and correction, 2026-09-21. PR 5 was squash-merged by Patrick at 06:36Z as
`3b3b5ff` (GitHub-verified, single parent `82efb27`). Verified on `main`: tree
identical to the PR head `4a7723b`; differs from published `v0.1.0` in exactly
`publish-pypi.yml`, `.gitignore` and `pyproject.toml`; version `0.2.0.dev0`; Windows
fix, `LICENSE`, changelog and CLI guide present; qualification run 35569216919 six of
six green; CodeQL green with zero open alerts; `8fc26a4` is not an ancestor, as
expected, and `v0.1.0` still points at it. This merge brought Harness's own release
line onto the trunk. It brought no code over from attune-ai, and it did not remove
the attune-ai runtime tie; Patrick asked, and the answer was no. The dependency map
in the README-independence entry above was also incomplete: its search missed
indented imports. On `main` at `3b3b5ff` four modules import attune-ai at ten sites.
`memory_context.py`: `attune.memory.harness_adapter`. `spec_bridge.py`: three
modules, not two, `attune.pipeline.spec_reader`, `attune.elicitation.command_workspace`
and `attune.spec.workspace`. `attune_bridge.py` and `memory_bridge.py`:
`attune.plugins.base`, `attune.plugins.registry` and `attune.mcp.server` each; these
remain the expected plugin-imports-its-host case. Harness contains no in-tree copy of
`harness_adapter.py`, `command_workspace.py` or `workspace.py`, and `pyproject.toml`
still does not name attune-ai. "attune-ai is not a dependency" is therefore the goal,
not the state. Reaching it is spec work: the memory reader port (native memory
scoping ladder Tasks 1 to 3), a decision and plan for the Spec tie, which no spec
covers, and an installed-environment CI check with attune-ai absent that exercises
memory context and plan acceptance. Nothing is started or authorized by this note.

**Status, September 23, 2026: closed.** `main` has carried every release since 0.2.0; 0.3.0, 0.4.0 and 0.5.0 all cut from it through the runbook.

O-45, 2026-09-21: harness
memory depends on an attune-ai module that was never released. While sizing the
dependency cut, the module that `memory_context.py` imports,
`attune.memory.harness_adapter`, was looked for in `~/attune-ai`. It is not on
attune-ai `main` (`fa7112219`). It exists only on branch
`codex/shared-memory-adoption`, commit `c170febaf` ("feat(memory): optional shared
Harness memory worker adapter and CLI route"); no tag contains that commit and the
branch has no pull request. attune-ai 16.4.0 on PyPI therefore almost certainly lacks
it; that is inferred from the branch state, and the wheel was not downloaded and
inspected. The consequence: harness memory context is unavailable for every user,
with or without attune-ai installed, except in an environment built from that branch.
The earlier entries in this log, and the first README wording draft, said memory
"needs attune-ai installed", which was too generous. The failure is safe and is not a
0.1.1 emergency: `memory_cli.py` catches the `ImportError` and prints a
`status: unavailable` report with exit code 2, and the 0.1.0 README labels memory
experimental and not activated for live memories. It does sharpen the direction. The
adapter is 423 lines, Harness uses four of its members (`binding`, `capabilities`,
`query`, `resolve`), and it already imports `attune_harness.memory_contract` and
`attune_harness.review_contract`, so as written the two packages import each other.
Bringing it into Harness, which is what Patrick intends, removes that cycle. What it
still takes from attune-ai is `attune.memory.file_stash`, `attune.memory.personal`,
`attune.memory.session_stash` and `attune.security.path_validation`; their sizes and
transitive imports were not measured, and measuring them is the first step because it
decides whether the port is small or large. For the Spec tie the attune-ai side was
sized: `spec/workspace.py` 813 lines, `elicitation/command_workspace.py` 504,
`pipeline/spec_reader.py` 56, with further attune-ai imports beneath them. Candidate
follow-up: a fresh spec session, seeded by
`docs/handoffs/session-starter-cut-attune-ai-dependency-2026-09-21.md` (on disk only).
Separately, decide what becomes of `codex/shared-memory-adoption` in attune-ai once
the adapter lives in Harness. Done when `attune-harness memory capabilities` succeeds
in a fresh environment containing only attune-harness, under a CI job that runs with
attune-ai absent. Effort: unknown until the four modules are measured. Nothing is
ported, merged or authorized by this note.

**Status, September 23, 2026: closed.** Native memory Phase 2 (#79 to #82, 0.5.0): the reader is Harness's own and the default; `memory capabilities` succeeds from a `--no-deps` wheel under the release gate, with attune-ai absent.

O-46, 2026-09-21: the
published 0.1.0 README overstates the harness's independence, and attune-ai is an
undeclared runtime tie. Patrick read the README on the PyPI page after the release
and found it inaccurate. His position, stated 2026-09-21: attune-ai should not be a
dependency, and code was imported and modified from attune-ai into Harness. Checked
against the source at tag `v0.1.0`. What holds: the bare `pip install
attune-harness` pulls zero packages (clean venv, 2026-09-21), and no module under
`src/attune_harness` has a static import of a provider SDK. What does not hold falls
into three parts. First, provider SDKs are used. README line 26 says "No provider
SDK, no API key, and no attune-ai installation" and line 127 says the core "must run
with no provider SDK and nothing else from the Attune family installed". Both are
true of the bare core install and read as claims about the harness. `memory_native.py`
imports `anthropic` and constructs `anthropic.Anthropic(...)` behind the
`memory-native` extra, and `voyage_provider.py` loads `voyageai` behind `voyage`.
Patrick added that the harness uses SDK code from both OpenAI and Anthropic. The
Anthropic half is confirmed above. The OpenAI half is not an SDK: the string `openai`
appears nowhere under `src/` or in `pyproject.toml` at `v0.1.0`, on `main` or on
`wip`. What is true, and what "No provider SDK" hides, is that `native.py` reaches
both providers through their command-line tools, `claude -p --output-format json
--json-schema ...` and `codex exec --json --output-schema ...`, run as supervised
subprocesses with the executable defaulting to the provider name; Harness neither
installs nor pins them, and the README does not say they are required. If source
adapted from either SDK is meant, no trace of it was found.
Second, attune-ai is called at runtime and declared nowhere in `pyproject.toml`,
neither as a dependency nor as an extra. `memory_context.py` imports
`attune.memory.harness_adapter.CompatibilityAdapter` inside `MemoryHost.__init__`, so
memory context cannot be constructed without attune-ai; the native memory scoping
note recorded on 2026-09-19 that `attune-harness memory capabilities` reports
`unavailable` and exits 2 with attune-ai absent (not re-run today: the command needs
a `--config` that was not fabricated for the check). `spec_bridge.py` imports
`attune.spec.workspace` and `attune.elicitation.command_workspace` and subclasses
`SpecWorkspaceAdapter`, which is why `plan --accept` needs the Attune AI Spec
runtime; the README's qualified table concedes that one case. README line 127 goes
on to say the Attune libraries "come in as extras, where you can see exactly what
each one adds". That is true of `attune-forms`, `attune-verify` and `attune-rag`,
which load lazily through `features.require_feature` at pinned versions, and false of
attune-ai, which no extra names. Separately, `attune_bridge.py` and
`memory_bridge.py` import `attune.plugins.base` at module top level. They are plugins
meant to be loaded by attune-ai, are not entry points, and are imported by nothing in
Harness; a plugin importing its host is expected, so they are a different case from
the two above and should not be counted as the same defect. Third, provenance is
unstated. A search of `README.md`, `docs/`, `src/`, `LICENSE` and `CHANGELOG.md` at
`v0.1.0` finds no statement that any Harness code originated in attune-ai, and there
is no `NOTICE` file. Which modules are derived was not determined from the source;
that fact is Patrick's. Asked which portions, he named the memory system as an
example ("things like the memory system"); the full list is not established. Both packages are Apache-2.0 and both are his, so this is an
accuracy question, not a licensing defect. The 0.1.0 page on PyPI is frozen; a
correction shows on GitHub when it lands and on PyPI only with the next version.
Direction N1 of the [native memory scoping note](specs/native-memory/scoping.md)
already says to cut the functional tie for memory, and its ladder Task 1 ("Map the
dependency") is the first step; the table of four modules above is a start on it.
The Spec tie in `spec_bridge.py` is covered by no note or spec. A suggestion made
during the session to declare attune-ai as an extra was withdrawn: it would formalize
the tie Patrick wants removed. Candidate follow-up, in order: correct the README
wording on whichever line becomes the trunk (a draft is at
`docs/handoffs/README-independence-wording-draft-2026-09-21.md`, on disk only), with
the origin sentence completed by Patrick; decide whether a `NOTICE` or a short
provenance section in the docs is wanted; extend the dependency map to the Spec tie
and decide whether it is cut, kept as a stated optional integration, or replaced;
then do the cut through the successor spec. Done when the README claims only what a
clean environment demonstrates, every runtime call into attune-ai is either removed
or named in the README and in packaging, and an installed-environment check with
attune-ai absent exercises memory context and plan acceptance and records what each
does. Effort: small for the wording, larger for the cut. Nothing is changed or
authorized by this note.

**Status, September 23, 2026: closed.** The README's memory and Harness-and-attune-ai paragraphs were rewritten in #64 and #82; the import guard's known list is empty since #82.

O-47, 2026-09-22: the opportunity log, and seven other documents that `main`
links to, exist only on the wip branch. `docs/cli-guide.md` on `main` at `ded79d5`
links to `opportunity-log.md`, `documentation-maintenance.md`, `design-navigation.md`,
`user-guidance-examples.md`, `test-this-change-results.md`,
`plan-build-task6-results.md` and `connected-journey-qualification-results.md`; none
is on `main`, all seven are on `wip/local-snapshot-2026-09-19`. An eighth,
`reference.md` from `docs/opportunities-implementation-report.md`, is on neither.
Because the log is off the trunk, entries cannot land through a docs pull request;
they accumulate as drafts in `docs/handoffs/` of the root checkout, which is
git-ignored by nothing and tracked by nothing: 22 files there are in no branch, three
of them opportunity-log drafts: two already carried into this log on the wip branch,
the third being these eight entries. The wip branch is a backup that
must never be deleted, which is a different role from a place where a living document
is edited. Candidate follow-up: one docs pull request that copies
`docs/opportunity-log.md` from the wip branch onto `main` unchanged, then appends the
pending drafts as a second commit so the two are reviewable apart; either bring the
seven linked documents with it or cut the links in `cli-guide.md`. Done when every
link under `docs/` on `main` resolves and an opportunity entry can land by a docs-only
pull request, which skips qualification. Effort: small. Nothing is changed or
authorized by this note.

**Status, September 23, 2026: closed.** #35 to #38 and #47 brought the documents onto `main`; the log has landed by docs-only pull requests ever since.

O-48, 2026-09-22: the root checkout is detached and holds work in no branch.
After the diag branch was deleted on 2026-09-21, `~/attune-harness` sits at `d74d1d1`
with `HEAD (no branch)`, a commit from the 0.1.0 era; anyone running the CLI or tests
from that directory exercises code six releases of pull requests behind `main`.
`main` itself is checked out in the worktree `pypi-publishing-397664`, so the root
cannot switch to it while that worktree exists. The 22 untracked files under
`docs/handoffs/` and `docs/reflections/` have no copy anywhere but that directory.
Candidate follow-up: retire the `pypi-publishing` worktree once its session is over
and switch the root to `main`; move the untracked files either into a docs pull
request, into `~/attune-harness-backups/` beside the byte-verified backups, or
delete them on Patrick's go after a content check. Done when the root checkout is on
`main` and no file under the repository exists only as an untracked file. Effort:
small. Nothing is changed or authorized by this note.

**Status, September 23, 2026: open.** Reduced: the wip branch is a backup and the root checkout is not where work happens; two drafts under `docs/handoffs/` remain untracked by Patrick's choice (see O-43).

O-49, 2026-09-22: merged head branches are deleted by hand, every time, and
the repository's own setting could do it. Twelve pull requests merged on 2026-09-21
and each branch was deleted afterwards on Patrick's go after a content check; two
more waited a day. `gh repo view` shows `deleteBranchOnMerge: false`. Pull requests
are squash-merged, so `git branch -d` refuses the local copy as "not fully merged"
and the check that matters is that the branch tip equals the pull request's
`headRefOid`, which GitHub already guarantees at merge time. Candidate follow-up:
turn on "Automatically delete head branches" in the repository settings, and add
one line to the release runbook that local copies are removed with `-D` after
comparing the tip to the merged head. The wip branch is never a pull request head,
so the setting cannot touch it. Done when a merged pull request leaves no remote
branch behind without a deletion step. Effort: small, and it is Patrick's setting.
Nothing is changed or authorized by this note.

**Status, September 23, 2026: closed.** The repository setting `delete_branch_on_merge` is on, and the shepherd helpers delete the local branch after the API confirms the merge.

O-50, 2026-09-22: the different-model review that every `src/` change requires
is a convention in the pull request body, and nothing checks it. `AGENTS.md` and the
Task 2 plan require it; #19 recorded the enforced option and chose the honour system.
#33 merged with zero GitHub reviews and the Opus findings written into its body; #34
is open with the literal text `REVIEW_PLACEHOLDER` in its body, which is the right
signal for "not yet reviewed" and which nothing would stop from merging. The four
workflows under `.github/workflows/` read the pull request body nowhere. Candidate
follow-up: extend the `Classify change` job, which already distinguishes docs-only
from code changes, to fail a code change whose body contains `REVIEW_PLACEHOLDER`
or lacks a "Reviewed by" line naming a model; leave docs-only changes alone. This
is the enforced option #19 named, at its smallest. Done when a pull request that
touches `src/` cannot show green with the placeholder in place. Effort: small.
Nothing is changed or authorized by this note.

**Status, September 23, 2026: closed.** #57: the `Classify change` job fails a `src/` pull request whose body still says `REVIEW_PLACEHOLDER`.

O-51, 2026-09-22: the TestPyPI receipt pins a script that every ladder step
edits. `testpypi-candidate-source.json` records the 0.1.0rc1 rehearsal of
2026-09-18 with per-file hashes, including `scripts/qualify_platform.py`. The Task 2
plan already noted the pin would go stale at 2.1; 2.2 (#34) edits the same file
again, and 2.3 will. The pin on `publish-pypi.yml` stopped matching earlier. The
receipt is not edited by design, so it now records a candidate that no longer
exists, and each pull request says so in words. Candidate follow-up: either move the
platform test selection out of the script into a data file the script reads, so the
script stops changing with every carried module; or accept that the receipt is
re-cut at the RC rehearsal and say so once in the runbook instead of once per pull
request. The second is less work and the runbook already requires a rehearsal after
a runbook change. Done when a ladder step does not need to mention the receipt.
Effort: small either way. Nothing is changed or authorized by this note.

**Status, September 23, 2026: open.** The receipt still names the script; the script itself is O-68's.

O-52, 2026-09-22: the cost baseline the Task 2 plan promised does not exist
yet. The plan says "after 2.1 merges there will be one: what a small step actually
cost", and Task 1 explains that no estimate exists for the spec-authority work since
Patrick cut the dependency. 2.1 has merged and nothing records its cost. What the
API can still show: #33 was opened 2026-09-21 23:28 UTC and merged 03:42 UTC, four
hours and fourteen minutes of wall time including the Opus review and two fixes;
306 lines added over 5 files; 62 tests against the plan's estimate of 19 plus
Windows cases. #34, open, is 753 lines over 4 files with 32 tests. Working tokens
are known only inside the sessions that did the work and are lost when those
sessions close. Candidate follow-up: add a two-line "Cost" item to the pull request
body of each remaining step (wall time, tokens if the session can read them, tests
against estimate), and copy the 2.1 and 2.2 figures into `task-2-plan.md` now,
before the sessions that know them are gone. Done when 2.3 can be estimated from
measured steps rather than from inspection. Effort: small. Nothing is changed or
authorized by this note.

**Status, September 23, 2026: closed.** #48 recorded what Task 2's steps actually cost; Phase estimates since then are measured against Tasks 3 and 4 in `docs/plan-1.0.md`.

O-53, 2026-09-22: two carried modules are in the package and nothing calls
them. `paths.py` (#33) and `spec_tasks.py` (#34) are wired to nothing until step
2.4 switches `spec_bridge.legacy_plan` to them; the Unreleased changelog says so in
each entry. That is the plan, and it is correct for the ladder. It also means `main`
would, if published today, ship two public modules the product does not exercise,
and the Unreleased section already holds a breaking removal (#29). Candidate
follow-up: state in `task-2-plan.md` that 0.3.0 is not published before 2.4, so the
first release after 0.2.0 ships the reader in use rather than in waiting; or, if a
release is wanted sooner, note which entries the changelog would carry. Done when
the release boundary is written down where the ladder is. Effort: small. Nothing is
changed or authorized by this note.

**Status, September 23, 2026: open.** The spec-creation stages carried in `spec_workspace.py` stay unwired until spec authority Task 4 (Phase 3, 3.1).

O-54, 2026-09-22: `codex/python-compatibility-20260918` is the last branch
nobody has examined, and part of it is about releasing. It is 51 files and 12,306
insertions ahead of `main`, three commits, tip `e096cba` "ci: qualify remaining
Python versions on pinned Windows". Among the files are `tests/test_release_candidate.py`
(104 lines) and `tests/test_testpypi_rehearsal.py` (164 lines). The release runbook
requires a TestPyPI rehearsal before the next release, and the spec-authority
direction puts an RC period before the first stable. Whether those tests still fit
`main`, which has moved by 33 pull requests since 2026-09-18, is unknown. Candidate
follow-up: examine the branch by content the way #25 examined Codex's worktree,
before the RC period; land what passes against `main` unchanged, list what does not
with its cause, and then delete the branch or leave it with a note. Done when the
branch is either landed by content or recorded as superseded. Effort: medium.
Nothing is changed or authorized by this note.

**Status, September 23, 2026: open.** The branch has not been examined.

O-55, 2026-09-22 (second pass, after the link closure and the experiment
removal): nothing checks documentation links, and tonight showed the cost. Four
pull requests, #35 to #38, existed only to make links under `docs/` resolve, and
#40 rewrote 26 more after #39 removed their targets. The closure computed
afterwards leaves 31 links dead in every branch: 11 absolute paths on Patrick's
machine (`/Users/patrickroebuck/...`, `/private/tmp/...`), 13 into the git-ignored
`docs/receipts/`, and 7 others (`.pilot/`, two untracked files, `docs/reference.md`).
No workflow reads a link; the only `path.is_file()` check in `.github/` is the
publish workflow's wheel check. Candidate follow-up: a job in the docs-classified
path that resolves every relative `.md` link in the repository and fails on one
that does not exist, with the 31 known ones listed in the workflow until each is
fixed or cut; and one line in `AGENTS.md` that a document never links to an
absolute local path or into `docs/receipts/`. Done when a pull request that adds a
dead link cannot show green. Effort: small. Nothing is changed or authorized by
this note.

**Status, September 23, 2026: closed.** #44: `scripts/check_doc_links.py` fails a pull request that adds a dead link, with a shrinking known-dead list.

O-56, 2026-09-22 (second pass): `docs/` on `main` is now mostly dated
evidence, and nothing tells a reader which files are current. After #38 there are
191 Markdown files under `docs/`, and 118 of them carry a September 2026 date in
their first five lines: results, receipts, baselines and design notes carried over
so that links resolve. They sit beside the living documents (`cli-guide.md`,
`release-runbook.md`, the spec-authority folder, the opportunity log) with nothing
to separate them, and several describe Attune AI behaviour that the spec-authority
direction is removing. Candidate follow-up: a `docs/README.md` with two lists, the
living documents and the dated evidence by date, each entry one line; or, larger,
move the dated files under `docs/evidence/` and let the link check above keep the
paths honest. Done when a newcomer to `main` can find the five documents that
matter without opening any of the other 186. Effort: small for the index, medium
for the move. Nothing is changed or authorized by this note.

**Status, September 23, 2026: closed.** #47: `docs/README.md` separates the living documents from dated evidence; kept current by hand since.

O-57, 2026-09-22 (second pass): merges were delegated three times tonight,
and the rule that let it work is not written down. `AGENTS.md` says branch
protection decides what merges, and every pull request body says "merge is
Patrick's". For #38, #39 and #40 Patrick wrote "merge it when green and delete the
branch", and the agent merged by squash after every check had settled (zero
non-green, skipped allowed for docs-only), then deleted the branch only after
reading `MERGED` from the API. Earlier the same night the agent deleted an open pull
request's branch on a spoken "I merged it" and closed #37 by doing so; the gate was
added after that. Candidate follow-up: two sentences in `AGENTS.md`: an agent may
merge a docs-only or chore pull request on Patrick's explicit go for that pull
request, never one that touches `src/`, and only after the checks have settled; and
a branch is deleted only after the API reports the pull request merged. Done when
the rule is in the file the agents read. Effort: small. Nothing is changed or
authorized by this note.

**Status, September 23, 2026: closed.** #45 and #50: the merge delegations are in AGENTS.md; #62, #64 to #68 and #71 to #74 merged under them.

O-58, 2026-09-22 (third pass, after Task 2 steps 2.3 and 2.4 and the
four log items): the task reader parses one region, so prose between task
blocks changes how tasks are read. `spec_tasks.parse_tasks` cuts from the first
`<task` to the last `</task>` and parses that span as one XML document. A bare
`&` or `<` in prose between two blocks, or a `</task>` inside the trailing
state comment, makes the span ill-formed, and the reader drops to its regex
path with a warning: entities stop being decoded, so `a &amp; b` comes back
as written. #43's review found this through the bridge, and the bridge now
parses each block it has already checked, so it is no longer exposed; the
reader itself still is, for any caller of `read_spec` on a plan with prose
between tasks, which is how plans are written. Candidate follow-up: in
`parse_tasks`, find the blocks with the block expression the bridge uses,
parse each on its own, and fall back to the regex path per block; the region
cut and the `<r>` wrapper's entity safety stay as they are. Done when a plan
with `R&D` in the prose between two tasks parses both tasks on the XML path
with no warning, and the 36 existing tests and the differential against the
seven plans still pass. Effort: small. Nothing is changed or authorized by
this note.

**Status, September 23, 2026: open.** Unchanged; the differential against the seven plans has not been rerun since Task 2.

**Status, September 23, 2026 (overnight run): in #98 (open, reviewed): each top-level block is parsed on its own, a rejected block falls back alone, and the split is refused where it cannot be trusted (unbalanced tags, a comment or CDATA in the region). The reviewer's fuzz over 12,000 plans: zero cases where the new reader drops a task the old returned.**

**Status, September 23, 2026 (afternoon): #98 merged (`ab0648e`).**

O-59, 2026-09-22 (third pass): three atomic writers, one with the
Windows retry. `review_store._replace` retries `os.replace` for two seconds
when a reader holds the file, which is the fix that unblocked 0.1.0 on
Windows. `spec_state._atomic_write_text`, carried in #42, and `repair.py`'s
writer each call `os.replace` once. #42's review found a second Windows
defect in the carried writer, newline translation, and it was fixed there;
the retry was left out to keep to the step's three seams. So a reader holding
a plan open on Windows fails `save_state` where the same situation in the run
store is retried. Candidate follow-up: one `features.write_atomic(path,
data: bytes)` with the retry and no newline translation, used by all three,
with the run store's existing Windows test moved beside it. Done when every
`os.replace` under `src/` goes through it. Effort: small, touches `src/`, so
a different-model review. Nothing is changed or authorized by this note.

**Status, September 23, 2026: open.** Three `os.replace` call sites outside `features.py` remain; `features.replace_file` carries the retry for two of them.

**Status, September 23, 2026 (overnight run): in #99 (open, reviewed): the plan-state and Voyage index writers go through `features.replace_file`; an AST guard pins every spelling of a replace under `src/` to `features.py` and the effects host's `dir_fd` replace in `repair.py`, which is POSIX-only by design with `windows_effects.replace_file` as its twin; the retry is exercised on every platform through `RETRY_REFUSED_REPLACE`.**

**Status, September 23, 2026 (afternoon): #99 merged (`5a73aa6`).**

O-60, 2026-09-22 (third pass): the documentation index is generated
once and nothing keeps it complete. #47 added `docs/README.md` with a row for
each of 191 files. The link check from #44 proves every row's link resolves,
and nothing proves that every file has a row: the next results document
lands unindexed. Candidate follow-up: give `scripts/check_doc_links.py`, or a
sibling, a second duty: every tracked `docs/**/*.md` except the index itself
must be linked from the index, and a file that is not fails the
Documentation links job with its path. Done when adding a file under `docs/`
without an index row cannot show green. Effort: small. Nothing is changed or
authorized by this note.

**Status, September 23, 2026: open.** No completeness check yet; `docs/README.md` gained its rows by hand in #69, #74 and #82.

**Status, September 23, 2026 (overnight run): closed by #91 (merged): `scripts/check_doc_links.py` fails the Documentation links job for any tracked `docs/**/*.md` without an index row, names an untracked link target, and the 21 missing rows were added.**

O-61, 2026-09-22 (third pass): each step's independent review found a
defect the author's tests had not, and the reviewer's brief is rewritten each
time. 2.1: a Windows bypass. 2.2: recursion on deep nesting. 2.3: a pattern
that could delete a plan body, twice. 2.4: a second read that changed task
text. In every case the author had run mutations and a differential and
called the step verified. The brief that found these was written fresh for
each pull request, in the prompt to the reviewing agent, and exists nowhere
in the repository. Candidate follow-up: `docs/review-brief.md`, the standing
brief for a different-model review of a carried module: read the original
side by side; try to break the seam the step claims to fix; measure
adversarial input within the declared limit; check the None-versus-raise
contract, Windows, CRLF, 3.10; report verdict, findings by severity with
reproduction, and a held list. Each pull request then cites the brief and
adds only what is specific to the step. Done when the next step's review is
run from the file. Effort: small. Nothing is changed or authorized by this
note.

**Status, September 23, 2026: closed.** #56: `docs/review-brief.md`; #69: `docs/review-findings.md` records what nineteen reviews found, by class.

O-62, 2026-09-22 (third pass): the ladder stacks three deep while it
waits for one merge. #34 (2.2) has been green and reviewed since the morning;
#42 (2.3) is stacked on it and #43 (2.4) on that. Each merge Patrick makes
costs the next branch a rebase, a re-sign and a full CI round, and a review
finding on a lower step ripples upward: #42's fix changed a line in
`spec_bridge.py` that #43 also touches. The plan's rule that steps "cannot
run side by side" was written for changelog conflicts and did not anticipate
this. Candidate follow-up: none in code. Merge #34 first, then #42, then
#43, each after its checks re-run on the rebased branch; and for Task 3,
which the design note sizes at four steps, agree a merge cadence before the
first step opens, so that no more than one step waits at a time. Done when
Task 3's plan says who merges when. Effort: none. Nothing is changed or
authorized by this note.

**Status, September 23, 2026: closed.** #50's shepherd delegation and the practice since: one step waits at a time, and a rebase conflict outside the changelog stops the stack.

O-63, 2026-09-22 (fourth pass): the review gate reads the body once. The
`Classify change` job (#57) fails a pull request that touches `src/` while its
body still says `REVIEW_PLACEHOLDER`, reading the body from the
`pull_request` event payload. A body edit is not one of the activity types the
workflow listens for, so recording the review after the push leaves the gate
red until the next push; #64 and #66 each sat red with the review recorded.
Two things clear it without a commit: close and reopen the pull request
(`reopened` is a default activity type), or record the review before the push
that carries the fix commits, which is now the author's habit. Candidate
follow-up: write the habit and the close-and-reopen fallback into AGENTS.md
beside the review-recording rule, since the runbook does not mention it;
listening for `edited` would re-run the whole qualification on every body
edit, which is the wrong trade. Done when the next author does not have to
rediscover it. Effort: none in code. Nothing is changed or authorized by this
note.

**Status, September 23, 2026: open.** The runbook records the close-and-reopen fallback (#77); AGENTS.md does not yet name the habit. Phase 4, 4.5.

**Status, September 23, 2026 (overnight run): closed by #90 (merged): AGENTS.md carries the habit and the close-and-reopen fallback beside the review-recording rule.**

O-64, 2026-09-22 (fourth pass): a release pull request runs
qualification twice. The workflow triggers on `push` to `main` and
`release/**` and on every `pull_request`, and its concurrency group is keyed
by ref, so a `release/**` branch under a pull request gets a push run and a
pull-request run of the same commit that do not cancel each other. Both must
pass and step 4 of the runbook reads both; 0.3.0 paid for two full matrices
per push to `release/0.3.0`. Candidate follow-up: drop `release/**` from the
push trigger, since the pull-request run covers every commit the release
branch will merge, and make the runbook read the pull-request run; or keep
the push run and skip the pull-request run for `release/**` heads with an
`if` on the job. Done when one push to a release branch produces one
qualification run and the runbook names which. Effort: small; it touches the
workflow the release process depends on, so rehearse on a throwaway branch.
Nothing is changed or authorized by this note.

**Status, September 23, 2026: open.** 0.5.0 paid two qualification runs per push to `release/0.5.0` again. Phase 4, 4.5.

**Status, September 23, 2026 (overnight run): in #93 (open, reviewed): a pull request whose head is a `release/` branch of this repository stops at the classifier and the link check; the push run is the record; the verdict names the reason. The review found the skip spoofable from a fork and the verdict blind to a failed classifier; both fixed there.**

**Status, September 23, 2026 (afternoon): #93 merged (`1dd10a5`); one qualification run per release branch, the verdict consults the classifier, and the skip is repository-bound. `scripts/merge_when_green.sh` still cannot merge a release pull request; that is an unnumbered note below.**

O-65, 2026-09-22 (fourth pass): the append lock's necessity is asserted
only where the tear happens. #61 fixed a JSONL line torn by the Windows C
runtime's seek-then-write append with a cross-process lock in
`command_workspace.jsonl_event_writer`. The four-process test proves the lock
harmless on POSIX; only the Windows job can show it is needed, because POSIX
`O_APPEND` is atomic. During the review an emulation of the Windows append on
POSIX, a seek to the end followed by a write with the lock removed, made the
test fail on all three of its assertions, which is the evidence that the lock
does the work the test sees. That emulation was a probe and was not kept.
Candidate follow-up: keep it as a test double, so that removing the lock
fails a test on macOS and Ubuntu as well as on Windows, and the platform jobs
stop being the only place the writer's reason for existing is checked. Done
when `jsonl_event_writer` with its lock removed fails a test on every
platform. Effort: small, tests only. Nothing is changed or authorized by this
note.

**Status, September 23, 2026: open.** Phase 4, 4.5.

**Status, September 23, 2026 (overnight run): in #95 (open, reviewed): the seek-then-write emulation is a test that fails on every platform with the lock removed; with the lock, 2,000 whole lines; the children are released by a real barrier.**

**Status, September 23, 2026 (afternoon): #95 merged (`7805db2`).**

O-66, 2026-09-22 (fourth pass): a millisecond collision on the run
store's lease reaches a human. `RunStore.lease` takes the writer lock with
`LK_NBLCK` or `LOCK_NB` and raises `PersistenceError('Run is busy; another
owner holds the writer lock')` on the first refusal, with no retry. Thirty-nine functions across eighteen modules take it (the #72 review's
count; this entry first said ten), and every one of them turns a collision that would have
resolved in milliseconds into a refusal the caller must act on: the two-process
gate tests of #59 and #61 kept finding it, and the simultaneous case now lists
"Run is busy" as an acceptable outcome for the loser. Elsewhere in the codebase
a contended resource is retried for a bounded time, `features.replace_file`
and the event writer's `_LOCK_RETRY_SECONDS` both at two seconds, and then
refused with the same words. Candidate follow-up: the same bounded retry in
`lease()`, non-blocking attempts for two seconds and then the existing
refusal, so a short overlap becomes a grant and a wedged holder still fails
closed within the deadline; a test that holds the lock briefly sees a grant,
one that holds it past the deadline sees the refusal, and the refusal's words
do not change. Effort: small, touches `src/`, so a different-model review.
Patrick authorized this one on 2026-09-22 as the next `src/` change after the
`memory serve` verb; the note records the evidence, and the change lands in its
own reviewed pull request.

**Status, September 23, 2026: closed.** #72: `RunStore.lease` retries for two seconds before it reports busy, and a lock no file system grants is reported at once.

O-67, 2026-09-22 (fourth pass): `configure_process` runs twice per
`memory` invocation and rebinds structlog to the stream of the moment.
`memory_cli.main` calls it and `memory_cli.execute` calls it again, and each
call does `structlog.configure(logger_factory=PrintLoggerFactory(file=sys.stderr))`,
capturing whichever object `sys.stderr` is at that instant. Under pytest that
is a capture stream the fixture closes when the test ends, and any later
structlog line in the process raises "I/O operation on closed file", which is
why every in-process CLI test in `test_memory_redis.py` and
`test_memory_scratch.py` stubs the function out (the #67 review named it).
Candidate follow-up: call it once, from the CLI entry that owns process
start-up, and bind to a writer that resolves `sys.stderr` at log time rather
than at configure time, so the binding is idempotent and capture-safe; then
remove the stubs. Done when the CLI tests run with the real
`configure_process` and the suite is clean under capture. Effort: small,
touches `src/`, so a different-model review. Nothing is changed or authorized
by this note.

**Status, September 23, 2026: open.** Three test files still stub `configure_process`. Phase 4, 4.5.

**Status, September 23, 2026 (overnight run): in #100 (open, reviewed): `configure_process` binds structlog once to a writer that resolves `sys.stderr` at write time and drops a diagnostic on a missing or closed stream; called from `main` only; the six stubs are gone; the full suite passed from a snapshot.**

**Status, September 23, 2026 (afternoon): #100 merged (`9e086b3`).**

O-68, 2026-09-22 (fourth pass): `scripts/qualify_pilot.py` installs
extras that no longer add anything. Last changed on 2026-09-15, it installs the
wheel five times, as `core`, `[verify]`, `[rag]`, `[review]` and `[mcp]`, and
checks each. Since #64 those four extras are empty and the base carries their
dependencies, so four of the five installs resolve to the same set and the
script's differences between them are gone; the #64 review listed the script
as dead drift. Nothing in a workflow or a script runs it; the only mention is
the addendum recording that Task 3 dropped it from the list of scripts to
carry. `scripts/check_installed.py`, which the platform jobs and the release
gate do run, covers the same journeys with `--mode core|verify|rag|all|redis`
against the wheel as it is now built. Candidate follow-up: delete the script,
after checking that none of its assertions is absent from `check_installed`;
if one is, move it there first. Done when nothing under `scripts/` installs
an empty extra by name. Effort: small. Nothing is changed or authorized by
this note.

**Status, September 23, 2026: open.** `scripts/qualify_pilot.py` still installs four empty extras and nothing runs it. Phase 4, 4.5.

**Status, September 23, 2026 (overnight run): closed by #92 (merged): `scripts/qualify_pilot.py` deleted; each of its assertions has a current home in the platform jobs or the release gate, listed in the pull request. `check_review_installed.py`, `check_recovery_installed.py` and `check_attune_bridge.py` lost their only caller; see the note below.**

O-69, 2026-09-22 (fourth pass): the CLI's JSON envelopes are pinned by
nothing but the tests that happen to read them. Every verb prints one JSON
object, most with `schema_version`, `operation` and `status`, and the CLI
guide describes them, but no test asserts the set of top-level keys of any
verb, so a key can be renamed or dropped and the suite stays green where no
test read that key. Before 1.0 promises the envelopes stop changing, a change
to one should be a deliberate diff. Candidate follow-up: one test per verb
that runs it against a fixture and compares the sorted top-level keys and
`schema_version` to a checked-in table, with the table doubling as the
compatibility document the 1.0 changelog can point at. Done when renaming a
top-level key in any envelope fails exactly one test that names the verb.
Effort: small to medium, tests only, with the fixtures the existing tests
already have. Patrick authorized this one on 2026-09-22 as the item after the
lease wait; the note records the reasoning, and the tests land in their own
pull request.

**Status, September 23, 2026: closed.** #73: `tests/test_golden_envelopes.py` and `docs/envelopes.md` pin 71 rows; #79 and #82 added the memory host's success rows.

Unnumbered, 2026-09-23 (overnight run): O-43's premise had moved. When the ignore rule for `docs/handoffs/` landed (#89), 22 files under it and `docs/reflections/` were already tracked, added by name for releases and the log. The rule protects the untracked rest; tracked files stay tracked; a new note needs `git add -f`. Nothing to do; recorded so the next reader of O-43 does not think the directory is untracked.

Unnumbered, 2026-09-23 (overnight run): the index gains every document, and two files are listed twice for a while. #91 (O-60) added table rows for `specs/native-memory/decisions-2026-09-22.md` and `specs/spec-authority/addendum-2026-09-22.md`; #88 gave the same two files "Start here" bullets. After both merge each has a bullet and a row; the table rows go in the next docs pull request. Candidate follow-up: none beyond that removal. Effort: trivial.

Unnumbered, 2026-09-23 (overnight run): three scripts lost their only caller when `qualify_pilot.py` was deleted (#92, O-68): `scripts/check_review_installed.py`, `scripts/check_recovery_installed.py` and `scripts/check_attune_bridge.py` (D8 dropped the bridges it checks). They still run by hand. Candidate follow-up: delete the bridge check, and either fold the review and recovery checks into `check_installed.py --mode all` or delete them once their journeys are covered there. Done when every `scripts/check_*_installed.py` has a caller in a workflow or the runbook. Effort: small.

Unnumbered, 2026-09-23 (overnight run): the action pins moved three majors at once (#O-38 PR). `checkout` v4 to v7.0.1, `setup-python` v5 to v7.0.0, `upload-artifact` v4 to v7.0.1, chosen because each release's `action.yml` says `using: node24`. The pull request's own run exercises them in `qualification.yml`; `publish-pypi.yml`'s copies are exercised only by a `publish=false` rehearsal, which is a dispatch and Patrick's. Candidate follow-up: a rehearsal before the next real publish, and a note in the runbook that a pin change on the publish workflow needs one. Done when the rehearsal run passes on the new pins. Effort: one click and one line.

Unnumbered, 2026-09-23 (overnight run): the approval POST's reply is a list. Both release finish scripts died parsing it as an object after the approval had succeeded; `scripts/release_approve.sh` now reads the reply from a file. Its first real use is the next release. Done when a release's approval step runs it without a hand step after. Effort: none further.

Unnumbered, 2026-09-23 (overnight run): sibling docs pull requests go BEHIND under branch protection. #86 needed two rebases in one night (after #85, after #87). The merge helper now calls `gh pr update-branch` when the state is BEHIND. Candidate follow-up: nothing in the repository; a merge queue would need the workflows to run on `merge_group`, which AGENTS.md already notes is not set up. Effort: none now.

Unnumbered, 2026-09-23 (overnight run): the lock's reason for existing now fails a test on macOS. O-65's probe is kept as `test_writer_appends_stay_whole_when_append_is_seek_then_write` (PR for O-65): with `_try_lock` made a no-op the O_APPEND test still passes here and the emulation fails, which is the shape every "only Windows shows it" test should take. Candidate follow-up: apply the same shape to the other place the Windows job is the only witness, `features.replace_file`'s retry (a reader holding the target), by emulating the sharing refusal on POSIX. Done when removing the retry fails a test on every platform. Effort: small, tests only.

Unnumbered, 2026-09-23 (overnight run): the MCP receipt deadline is now a named constant tied to the replace retry (PR for O-42). Nothing records junit timings for it yet; the note's "decide from a few weeks of timings" has no collector. Candidate follow-up: keep the junit XML from the platform jobs as an artifact for 30 days, so the decision can be made from data. Done when a run's junit is downloadable. Effort: small, workflow only.

Unnumbered, 2026-09-23 (overnight run): `scripts/merge_when_green.sh` cannot merge a release pull request. It requires exactly one successful `Qualification` check on the head SHA, and a release branch has two, the push run's and the pull-request run's; the O-64 change halves the work, not the count (the review of the O-64 PR found it). Candidate follow-up: take the newest `Qualification` check, or accept one or more successes and no failures. Done when the helper merges a release pull request whose runs both passed. Effort: small, scripts only.

Unnumbered, 2026-09-23 (overnight run): the required check did not consult the classifier. The verdict's pass branch read only the platform jobs and the full suite, which run whether or not `Classify change` failed, so a `src/` pull request whose review gate refused could still pass `Qualification`; #82 had that shape on September 23 (classifier red, merge state clean). Fixed in the O-64 PR by requiring the classifier's success in the pass branch. Lesson for the log: a gate that is not on the path of the required check is advice.

Unnumbered, 2026-09-23 (overnight run): a name-based skip in a public repository is a fork's to spoof. The first version of the release-branch skip keyed on `head_ref` alone; a fork's `release/x` branch would have skipped the matrix with no push run anywhere. The fix requires the head repository to be this one. Rule worth keeping: every skip in `qualification.yml` is content-based or repository-bound, never name-based alone.

Unnumbered, 2026-09-23 (overnight run): a mutation undone with `git checkout -- file` discards the uncommitted change in that file too. The O-59 branch's second commit lost `features.py`'s new flag that way: the mutation probe edited the file, the clean-up restored it from HEAD, and the commit that followed carried the tests without the code they switch. Two rules the shepherd scripts now follow: mutate a copy or commit first, and gate every commit on the test command's own exit status (`set -o pipefail` when it is piped through `tail`). Candidate follow-up: `scripts/review_prep.sh` could offer a `--mutate FILE` helper that copies the tree before editing. Effort: small.

Unnumbered, 2026-09-23 (morning merges): `tests/test_process.py::test_timeout_stops_descendant_effect` lost a timing race once on the macOS 3.12 platform job (run 35870023849 for #94, a tests-only change to a different file): `assert '' == 'spawned\n'`, the descendant's marker not yet written when the parent was stopped. One of six jobs; the sibling macOS 3.10 job passed. It recurred eight minutes earlier on #95's run (35867154429), the same job, the same assertion: twice in half an hour on macOS 3.12, never elsewhere that day. Each halted a shepherded merge chain, which is what a failing check should do. Candidate follow-up: read the test's wait for the descendant's write; if it polls a file with a fixed budget, give it the same shape as the MCP receipt deadline (a named constant, a message that says how long it waited) and decide from junit timings whether the budget is tight. Done when the test's miss reports its wait and a month of runs shows no repeat. Effort: small, tests only.

Follow-through, 2026-09-23 (afternoon): #103, merged the same day as `cc12ae2`, gives the parent a named 0.75 s stop budget, five times the one that expired, moves the descendant's effect to 2 s and makes a miss report how long the parent took. The flake did not reproduce locally under load, so the platform runs since #103 are the evidence; the month of runs is still to be read.

Unnumbered, 2026-09-23 (morning merges): O-41 has a reproduction now. On #93's morning run (35867142411, windows-latest / Python 3.10) `tests/test_mcp.py::test_sdk_cancellation_retains_started_call_receipt` failed with `PermissionError(13)` inside `features.read_text` opening `record.json`: the test's `observe` polls `read_record` while the server's `save` replaces the file, and on Windows a reader that opens during the replace is refused. The writer has the bounded retry since 0.1.0 (`features.replace_file`); the reader has none. One failure in 966 passing tests, and it halted a shepherded merge for a change to the workflows. Candidate follow-up, which is O-41's: give `read_text` and `read_record` the same bounded retry on `PermissionError` on Windows that the writer has, with the seek-then-write shape of test (an emulated refusal) so it fails on every platform when the retry is removed. Done when a reader polling a record under replacement never sees EACCES on the Windows jobs. Effort: small, touches `src/`, so a different-model review.

Unnumbered, 2026-09-23 (Task 4 step c): no command line verb freezes an effects manifest. The R2 journey freezes it in-process in the test and, in the gate, through a `-c` program run by the checked interpreter, because `plan --request` accepts a frozen `effects` manifest and nothing on the command line produces one; a user following the CLI guide has to write Python for that step. Candidate follow-up: a `plan --freeze-effects` (or `freeze` verb) that takes the scope, parents, protected files, controls and verification probes as a JSON file and writes the manifest, so the journey is the CLI end to end. Done when `docs/journeys/r2-clean-environment.md` has no Python in it. Effort: small, touches `src/`, so a different-model review.

Unnumbered, 2026-09-23 (Task 4 step c): the design note's "from `--no-deps`, `plan --request` and `build` run" was wrong on the build. `build` refuses "Effects require current accepted work authority" until a draft is accepted, and acceptance is the step that needs attune-forms, so from the `--no-deps` wheel the build never starts; the gate asserts that refusal, which is the authority rule doing its job, beside the two install-hint refusals. Corrected in the note's 4.4 by the step c pull request. Lesson: a claim about what runs in a degraded install is checked by running it there, not by reading imports.

Unnumbered, 2026-09-23 (Task 4 step c): from the `--no-deps` wheel, `review` refuses naming attune-verify, not attune-forms. The intake checks the verifier before the forms package, so the first missing base dependency is the one named; the gate therefore asserts the hint's suffix, not the distribution. Candidate follow-up: none; the hint is the same either way ("reinstall with: pip install --force-reinstall attune-harness"). Recorded so that a future reader of `core.json` is not surprised.

Unnumbered, 2026-09-23 (Task 4 step c): Windows completed the R2 build on the first run. Both windows-latest jobs (Python 3.10 and 3.12) record `build completed` in `r2_journey` for #108, through the `windows-feature-effects-v1` profile that `work_effects.freeze` produces on `nt`. Meanwhile `tests/test_golden_envelopes.py:40` skips the build verb off POSIX with "the verb qualifies the POSIX execution profile only", a reason string now narrower than the evidence, and `tests/test_work_build.py` is not in the platform selection at all. Candidate follow-up: decide whether the build verb's golden rows are qualified on Windows (lift the skip and record any envelope differences the Windows profile produces) or keep the skip with a reason that matches what CI shows. Done when the skip's reason string is true. Effort: small, tests only, one Windows run to read.

Unnumbered, 2026-09-23 (Task 4 step c review): the R2 journey cannot tell a required host control from an optional one. The reviewer's M15 made `baseline` optional and the test still passed; after the fix commit pinned that the control ran, it still passes, because an optional control runs too and differs only when it fails. Candidate follow-up: a second journey variant whose protected check fails (`baseline.py` asserting the wrong value), asserting the required build refuses and the optional one completes with the failure recorded. Done when flipping `required` fails a test. Effort: small, tests only.

Unnumbered, 2026-09-23 (Task 4 merges): #106 landed on main with an empty subject line, "  (#106)". The merge queue was built in the tool shell, which is zsh, with `set -- $spec` to split "<pr> <branch>" pairs; zsh does not word-split an unquoted variable, so `$1` was the whole pair, `gh pr view` found no such pull request, and every queue line's subject was empty. The chain merged #106 before the mistake was seen; main is protected, so the subject stays. The body and the review cite are intact. Same lesson as the overnight harness (run helpers under bash; never split with `set --` in zsh), missed a second time. Mechanical fix, done: `shepherd_merge.sh` and `overnight_chain.sh` now refuse an empty subject. Candidate follow-up: the queue builder itself should be a script that reads the titles, not a shell one-liner; and `scripts/merge_when_green.sh` in the repository should take the subject from the pull request title when none is given. Effort: small, scripts only.

Unnumbered, 2026-09-23 (3.2 review): the legacy plan reader's own failure modes are now reachable with any file on the machine. `plan --import-plan PATH --allow-outside-project` (#115) lets a user hand the reader any plan, and the reviewer measured what the carried reader does within its 65,536-byte limit: the tag pattern at `spec_legacy.py:68` is quadratic on unterminated `<task` opens (0.016 s at 8 KB, 0.258 s at 32 KB, 1.02 s at 65,322 bytes, then refused); an unknown child nested 6,000 deep raises `RecursionError` from `ET.tostring`; malformed state-comment JSON surfaces as a bare `JSONDecodeError` and invalid UTF-8 as a bare `UnicodeDecodeError` from `features.read_text`. All four fail closed with nothing written, and none carries a plain next action (R6). `legacy_plan`'s body is byte-identical to main's, so the fix was left out of #115. Candidate follow-up: bound the tag scan linearly (a tokenizer, or a pattern without the lazy quantifier across the whole plan), catch `RecursionError` and the two decode errors in the reader and refuse in the module's words. Done when each of the four inputs is refused with a next action in under 0.1 s. Effort: small, touches `src/`, so a different-model review.

Unnumbered, 2026-09-23 (3.4 review): a plain `memory scratch stash` overwrites what a compare-and-set just wrote, on both backends. #116 takes the file lock only on the compare-and-set path and the Redis plain path is a GET then an unconditional SET; the reviewer raced a plain stash into a compare-and-set holding `.scratch.lock` across a 1.2 s replace, and both reported `ok` at version 2 with the plain writer's value gone. Ruled acceptable under D21.6 (the compare-and-set holds among writers that use it: eight processes at `expected_version=1`, one landed, seven refused) and documented in #116: `version` is exact only when every writer passes an expected version. Candidate follow-up, Patrick's call: take the lock on every file stash and a `WATCH` on every Redis stash, at the cost that a busy lock refuses after 2 s instead of overwriting. Done when two plain writers cannot both report the same version. Effort: small, touches `src/`.

Unnumbered, 2026-09-23 (3.4 review): the scratch reader's expiry parse was carried with two traps a foreign writer would hit. On Python 3.10 an `expires_at` ending in `Z` (what JavaScript's `toISOString` writes) failed `fromisoformat`, read as expired, and `keys()` deleted the record; a stamp without an offset raised `TypeError` past the `except ValueError`, from every read of that key and from `keys()` for the whole namespace, so the key could be neither overwritten nor removed through Harness; a value nested 20,000 levels deep inside `RECORD_LIMIT` raised `RecursionError`. Identical on main; found only because #116's `## Stored formats` section invited other writers to the format. Fixed in #116 (a trailing `Z` accepted, an unparsable stamp treated as foreign, `RecursionError` refused in the module's words). Lesson for the log: publishing a format as a contract is what makes its reader's tolerances a finding; write the contract row from what the reader accepts, then widen the reader, never the other way.

Unnumbered, 2026-09-23 (orchestration): a coordinator's rebase-and-force-push order was refused by two author agents, correctly. AGENTS.md lists "any force-push" under "Ask Patrick first", and a message from the dispatching agent cannot approve an item on that list; both agents proposed a signed merge commit of `origin/main` pushed fast-forward instead, which the squash folds away. Rule worth keeping in the coordinator's briefs: bring a branch up to date with a merge commit, never a rebase, unless Patrick names the branch. Effort: none; it is a habit.

Unnumbered, 2026-09-23 (orchestration): the desktop app's relaunch killed every background agent of the session, mid-review and mid-suite; the transcripts survived and each agent resumed from a message, but two reviews restarted from scratch and the signing agent's CI waits were lost. Candidate follow-up: a review agent should write its report incrementally (findings as they are confirmed) to its scratch file, so a relaunch loses minutes and not the review. Effort: a line in the review dispatch.

Unnumbered, 2026-09-23 (D29.1): the first push of the plugin signing cycle (#118, c926223) failed both windows-latest platform jobs while ubuntu, macOS and the windows-2022/2025 effects jobs passed; the Windows platform receipt recorded `native_process_and_recovery: failed`. That is the fact D29.1 was ruled to surface this week rather than after three cycles were built on it. The probe commit (d334eac) that followed adds gpg discovery beyond PATH (Git for Windows ships gpg.exe outside it), a probe test in the platform selection with no skips, and the child bootstrap with its finder, with receipts in the platform artifact.

Unnumbered, 2026-09-23 (4.3 cycle 1 review): a signature file inside its own size bound can cost the verifier 27 seconds per check. #118 bounds `artifact.sig` at 16 KiB and then hands it to `gpg --verify`; the reviewer stored 6.9 GB of zeros as a bzip2-compressed OpenPGP message of 16,270 bytes, and gpg spent 27.12 s inflating it before `NODATA` refused it, 2.9 s under the verifier's timeout, on every check the host makes (enable, catalog, before and after every call), with the file outside the artifact digest so it can be swapped under a registered bundle. Fails closed, at the price of time. Fixed in #118 by walking the packet headers before gpg runs. Lesson for the log: a size bound on an input that a parser inflates is not a bound; measure the parser at the limit (brief step 3), which is what found it.

Unnumbered, 2026-09-23 (4.3 cycle 1 review): a signature carries a digest across machines, so Windows trap 6 reaches bundles. A bundle signed with LF files fails `enable --registry` on a `core.autocrlf` checkout with "Plugin artifact changed after it was signed", because the manifest and skill bytes differ; on main the digest was only ever compared on the machine that computed it. Documented in #118 (byte-exact bundle; `-text` for the manifest and skill in a bundle kept in Git); hashing over LF-normalised bytes is Patrick's call. Candidate follow-up for docs/windows-traps.md: a trap 6 sentence about anything hashed on one machine and checked on another.

Unnumbered, 2026-09-23 (4.3 cycle 1 review): two more Windows traps found by reading, worth the traps page. `shutil.which` on Python 3.10 and 3.11 prefers the working directory on Windows, so a `gpg.exe` or `gpg.bat` in the host's cwd is chosen over the real gpg on PATH; and Git for Windows' MSYS gpg treats a backslashed `--homedir` and `C:/` paths as relative (the agent could not start), which is what failed #118's first two Windows runs. Both fixed in #118 (PATH searched directly for an absolute result; the build's path style read from `gpg --version`). Candidate follow-up: add both to docs/windows-traps.md when #118 merges. Effort: docs.

Unnumbered, 2026-09-23 (4.3 cycle 1 review): the verifier read the user's gpg options although the docs said they play no part. The `--version` probe ran with no `--homedir` and no `--no-options`, so it parsed the invoking user's `gpg.conf` (an invalid line there printed a warning); `--import` and `--verify` passed `--homedir` but not `--no-options`, so the system-wide `gpg.conf` still applied. Harmless to the verdict on gpg 2.5.21, false as a claim. Fixed in #118 (`--no-options` on all three calls, asserted by the spy test). Lesson: a "plays no part" sentence is a claim about every argv, and the test that pins it is the argv spy, not the verdict.

Unnumbered, 2026-09-24 (4.3 cycle 1, after the review): a mutation that removes a `--homedir` guard must run under a sandbox that denies the real keyring. Re-running the reviewer's M25 (the verifier's `--homedir` dropped) unsandboxed on the maintainer's machine let the verifier fall back to the default gpg home for about 24 seconds: it imported the tests' scratch public keys into `~/.gnupg` and verified against it. Public keys only, user IDs under `example.invalid`, no secret key left a scratch home, and no shipped code path does this; the reviewer had run the same mutation under a `sandbox-exec` profile that denied `~/.gnupg`, which is why it found nothing. The strays are listed by `gpg --list-keys example.invalid` and deleted by fingerprint; the maintainer does that, not an agent. Candidate follow-up: `scripts/review_prep.sh`'s mutation scaffold names the guards whose removal reaches outside the tree (a home directory, an environment allow-list, a path root) and says to mutate them only under the deny profile; the profile itself goes beside the brief. Done when the scaffold carries the warning and the profile is in the repository. Effort: small, scripts and docs.

**Status, September 24, 2026, end of the review session:** the strays are not yet removed; still the maintainer's step.

Unnumbered, 2026-09-24 (second review of #118): the pre-gpg packet walk checks a decoding gpg does not use. `signature_packets` dearmours only the lines between the first `BEGIN PGP SIGNATURE` and the first `END PGP SIGNATURE`, while `inspect_signature` hands gpg the original file, which gpg reads to the end. A good detached signature followed by an armoured compressed message (773 bytes, well inside the 16 KiB bound) passed the walk and cost gpg 0.69 s against 0.03 s before `NODATA` refused it; by inference a message near the bound runs each check into the 10 s `VERIFIER_TIMEOUT`, at enable and before and after every call. #118 merged with this open by Patrick's decision. Candidate follow-up: write `dearmour(signature)` into the private home as a binary `artifact.sig`, so gpg reads exactly the packets the walk validated, and add the 773-byte case to `test_only_definite_signature_packets_reach_gpg`; the cross-review's fail-closed case (an `END` line before the `BEGIN`) goes away with it. Done when a trailing armoured message is refused without gpg running. Effort: small, touches `src/`, so a different-model review. Patrick's call whether it is wanted before the next plugin cycle.

**Follow-through, October 21, 2026 — journey/review:** candidate source `51692f8`
decodes one complete signature envelope, checks its entire binary packet buffer,
and writes those exact bytes for GPG. Trailing messages, duplicate blocks and
malformed armor refuse before GPG discovery; valid binary, LF/CRLF armor,
headers and optional checksums retain real-GPG verification. New fixtures test
the same boundary without recreating or relabeling the historical 773-byte
artifact or its timings. The original byte-binding regression failed before
the fix; 114 focused checks passed afterward, with three additional header and
delimiter cases in `cffc999`. Five author mutation controls were caught.
Independent review requested/configured as GPT-6 Astra approved the immutable
source with no actionable findings; separately attested runtime identity was
unavailable. See [the design note](design-plugin-signature-input.md) and
[review record](review-findings.md). Full-suite, installed-wheel and native
Windows evidence belong to the candidate PR; local parsing checks do not
qualify Windows. Historical evidence above remains unchanged. The first user
benefit is refusal of trailing armor at plugin enable, before GPG starts.
Next: review the draft and its CI evidence; merge remains Patrick's decision.
This follow-through authorizes no additional implementation or merge.

Unnumbered, 2026-09-24 (review of #124): whether option values are on the frozen list. The surface guard records verbs, subcommands, positionals with their arity, required options, one-of groups and every option string, but not an option's `choices` or its default; dropping `independent-review` from `--plan` or changing `retrieve --k`'s default passes the guard, caught only where another test happens to use the value. D25.2 names "required arguments" for the CLI and does not say either way. `docs/compatibility.md` states the gap. Candidate follow-up, if Patrick rules them in: record `choices` (and, if wanted, `default`) in `cli_surface.describe`, regenerate the fixture, and say so on the page. Done when the ruling is recorded and the page matches it. Effort: one line and a fixture rewrite; the decision is Patrick's, before `rc1`.

Unnumbered, 2026-09-24 (#116, #125): what the file scratch store's lock orders. After #125 the lock orders compare-and-sets against each other and against the expiry cleanup in `keys()`. `forget` takes no lock, so a forget between a compare-and-set's compare and its replace is not seen on the file store, where Redis's `WATCH` refuses the same case; and a stash without an expected version takes none, so it can overwrite a record a compare-and-set just landed, which is why `version` is documented as exact only when every writer passes an expected version (#116's Left open). Both are stated in the docstrings and the envelopes page. Candidate follow-up: take the lock in `forget` when the lock file exists, and decide whether every file stash takes it (every stash then pays the lock and can be refused as busy after the two-second bound instead of overwriting; `.scratch.lock` appears in every store). Done when Patrick has ruled on each and the code and docs match. Effort: small to medium, touches `src/`.
