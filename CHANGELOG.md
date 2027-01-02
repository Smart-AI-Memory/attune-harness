# Changelog

## Unreleased

## 1.10.1

- Update the optional Voyage Arrow dependency to 26.0.1 to address
  CVE-2026-111497. Base installation requirements remain unchanged.
- Reject observed imports of a changed module from the wrong source copy during
  pytest validation. Recheck retained import evidence on saved-result inspection
  and resume; this guard does not sandbox hostile test code.
- Inspect supported earlier Review profiles read-only and preserve Saved Tasks
  link destinations when printing a scrolled worksheet.
- Preserve qualification coverage through bounded Windows and macOS orchestration
  improvements, without omitting selected tests or weakening per-operation guards.
- Check the captured runs again when you reopen a review with **`improve show`**.
  A new `evidence` block names a run that is missing or has changed, lists files
  that the capture didn't record, and suggests the next step. In 1.10.0, `show`
  could repeat a saved pass after its test report was deleted. Existing output
  keys, exit codes and saved records stay the same. See
  [Review a measured improvement](docs/cli-guide.md#review-a-measured-improvement).

## 1.10.0

Requires Python 3.12 or later. See the [release notes](docs/release-notes-1.10.0.md)
and [readiness record](docs/release-readiness-1.10.0.md).

- Identify the saved revision in assessment draft exports.
- Reject an explicitly empty participant before MCP workspace startup.
- Retain legacy command environment inheritance through 1.10.0. The earliest
  removal is 1.11.0.
- Update Attune RAG from 1.2.0 to 1.2.2 for retrieval and file memory.
  The published Harness 1.9.0 still requires RAG 1.2.0. Use **`status`** to
  [inspect earlier assessments and repairs](docs/recovery-workflow.md#operator-commands)
  without resuming them.
- Serve local memory from authorized file roots by default when Redis is
  unconfigured. Startup and prompted recall return eligible source references.
  A configuration that selects Redis continues to use that service.
- Prepare a coding assistant’s read-only search task with `retrieval-task --corpus`.
  Search local Markdown through the CLI or MCP using the base package. The
  existing Voyage route accepts `--config` and `--generation`.
- Review a proposed change with `attune-harness improve`. The review uses two
  captured pytest runs, holds the checks fixed, and records an explicit decision.
  See [Review a measured improvement](docs/cli-guide.md#review-a-measured-improvement).

## 1.9.0

Requires Python 3.12 or later. See the [release notes](docs/release-notes-1.9.0.md)
and [readiness record](docs/release-readiness-1.9.0.md).

- Show unmapped context when importing a legacy work plan. Approval waits
  until the requirements have been mapped and the plan has been reimported.
- Update Attune Verify to 0.6.1. Use read-only inspection for supported
  records created with Verify 0.6.0 and the original runtime to resume them.
- Extend installed Windows checks for offline memory recall, resolution and
  refresh, saved-store history, repair and captured-test handoff.
- Keep full parent environment inheritance for legacy command participants
  through 1.9.0. The earliest removal release moves to 1.10.0.

## 1.8.1

Requires Python 3.12 or later. See the [release notes](docs/release-notes-1.8.1.md)
and [readiness record](docs/release-readiness-1.8.1.md).

- Preserve literal Windows paths in prepared PowerShell commands, including
  spaces, dollar signs, backticks, apostrophes and Unicode characters.
- Keep following options intact when a path with spaces ends in a backslash
  in Windows PowerShell 5.1. Retain PowerShell 7 native argument handling.
- Give the complete Windows installed-qualification suite measured headroom
  without changing individual operation deadlines or failure checks.
- Make the Help Center and reporting course easier to find and follow, with
  explicit setup, readable lessons and preserved versioned evidence.

## 1.8.0

Requires Python 3.12 or later. See the [release notes](docs/release-notes-1.8.0.md)
and [readiness record](docs/release-readiness-1.8.0.md).

- Retain full parent environment inheritance for legacy command participants
  through 1.8.0. Move the earliest removal from 1.8.0 to 1.9.0. The first notice
  shipped in 1.6.0.
- Compose internal guarded memory hydration preparation, including four-layer
  projection and source freshness checks (#351). Continue using existing
  writers and host hooks for publication and startup delivery.
- Reduce repeated pattern scans in memory secret checks while retaining
  detection of supported bare credential patterns (#342).

## 1.7.0

Prepared for release; publication and exact-main qualification remain separate
gates. Requires Python 3.12 or later. See the [release notes](docs/release-notes-1.7.0.md)
and [readiness record](docs/release-readiness-1.7.0.md).

- Retain legacy command participants' full parent environment inheritance.
  Explicitly postpone its earliest removal from 1.7.0 to 1.8.0; the first notice
  remains 1.6.0. Keep runtime notices, the active register and migration guidance
  aligned without weakening the overdue-deprecation guard.
- Add internal hydration-writer primitives for authorized source capture,
  complete-record secret checks and generation-payload accounting (#318).
  Hydration commands, Redis generation publication/cleanup and automatic
  fresh-session delivery remain unfinished; keep existing writers and host hooks.
- Clarify the first plan/build procedure and its separate scope acceptance,
  execution permission, checkpoint corrections and result inspection (#337).

- Add the explicit `openai-plan` subscription adapter alongside API funding,
  app-owned OAuth/Keychain profiles, and a bounded one-request HTTPS/SSE worker.
  Profile inspection stays local; live account/model qualification remains
  separately gated. API seats still require fresh spending authority.

- Add an explicitly selected OpenAI API adapter with per-call, persisted funding
  admission and fresh `--allow-api-spend` authority. Retain usage with unknown
  billing, redact credential echoes, and preserve legacy/default envelopes.
  Direct API configuration never replaces an existing native participant.
- Accept optional native participant funding configuration for Claude/Codex
  subscriptions and Codex API use. Preserve legacy configurations. Explicitly
  funded native Claude/Codex participants currently refuse execution before provider dispatch until
  invocation-level route enforcement is qualified; configuration support alone
  does not enable a funding route or authorize API spending.
- Return a structured unsupported funding report and exit 2 from consultation
  **`check`** for explicitly funded native Claude/Codex seats. Skip their unqualified authentication
  probes; inspection remains advisory and starts no model call.

## 1.6.0

Requires Python 3.12 or later. Legacy command configurations remain accepted;
the new environment policy is opt-in.

- Add the opt-in `command-env-v1` environment policy for command participants.
  Pass only named variables from the dispatching process, use temporary home
  and temp directories, and retain names-only policy audit metadata. Existing
  configurations without the policy retain full inheritance and show migration
  notices. The selected first notice release is 1.6.0; removal is no earlier than
  1.7.0. The runtime NOTICE and machine-readable register use that schedule.
  No 1.5.2 release is planned, and the legacy form remains accepted.
  See [Command participant environments](docs/command-environments.md).

- Require Python 3.12 or later for the upcoming 1.6.0 release. Published 1.5.1
  retains its original minimum.
- Preserve unknown-effects shutdown recovery guidance, correct installed
  collection-skip accounting and isolate per-worker pytest caches (#320).
- Read explicitly selected `harness-v1` Redis generations with snapshot and
  source traceability. Legacy recall remains the default; the new writer and
  automatic session-start delivery remain outside this release (#311).
- Document operation-specific Redis requirements and bounded disposable-service
  verification, retaining each tested artifact's identity and limits (#323).
- Update installation, migration, Windows workflow and Help guidance; restore
  the checked first-run README example (#324).

## 1.5.1

Maintenance release after 1.5.0. See the [release notes](docs/release-notes-1.5.1.md)
and [readiness record](docs/release-readiness-1.5.1.md) for preparation evidence,
publication gates and retained platform limits.

- Verify plugin signatures using exactly the binary bytes checked by the packet
  guard. Refuse trailing messages, additional armor blocks and malformed armor
  before GPG starts; preserve valid binary signatures and supported armored
  signatures, including optional checksum validation (#289).
- Show recorded evidence for completed document assessments in **`status`**
  Markdown and HTML reports: accepted goals and criteria, checker outcomes,
  retrieved-source identities and separately attributed participant judgments.
  Default JSON and saved records are unchanged; inspection does not rerun checks
  or establish semantic acceptance or current source freshness (#292).
- Clarify installation, workflow selection, Windows reliability requirements
  and saved-work guidance. Retain browser timeout diagnostics for form-test
  failures (#288, #290).
- Check local documentation fragments, source-file targets and source line
  ranges, retaining explicit historical exceptions (#291). Add bounded tests
  that follow selected refusal guidance through the next command without
  authorizing work or calling a model (#293, #295).
- Run two supervised Windows full-source test partitions per matrix cell,
  checking complete collection, disjoint selections and case journals. Keep the
  existing deadlines and give each child its own system-temporary namespace
  (#298).
- Confirm dangling Windows raw-memory targets without freezing unrelated
  ancestor contents for the whole target walk. Keep exact path bindings,
  missing-parent snapshots, link metadata and metadata-only access checks (#303).
- Document the complete pause-and-return procedure and verify its printed
  commands. Preserve native Windows paths in its Python wrapper with raw string
  literals; retain assisted observations separately from full human acceptance
  (#296).

## 1.5.0

Ship verified merged changes while deferring full Windows parity. The merged
captured-test, file-memory reader, offline native-memory and saved-store
checkpoints retain their documented limits. Full storage acceptance, the
historical eight-writer busy-failure cause, strict arbitrary-descendant stop
and recovery, live native-memory acceptance, Windows 11 standard-user desktop
journeys and Windows shell qualification remain open. Hosted Server CI results
cover only their recorded source and artifacts. See the
[release notes](docs/release-notes-1.5.0.md) and
[preparation readiness record](docs/release-readiness-1.5.0.md).

## 1.4.0

Prepared candidate; publication and final combined-source qualification are pending.
See the [release notes](docs/release-notes-1.4.0.md) and
[readiness record](docs/release-readiness-1.4.0.md).

- Run independent first-round consultation seats concurrently, retain partial
  rounds and gate round two on a complete first round (#233). Operation limits
  admit seats before dispatch. Explicit checkpoint-bound `reconcile
  --retry-refused` permits one retry with saved launch/refusal evidence;
  unknown effects remain guarded and prior attempts stay retained.

- Clarify intent review with **Approve this work request** and **Keep as draft**,
  each with its own explanation. Approval records the reviewed request; neither
  choice starts work. Decision bindings and execution safeguards are unchanged.

- Restore the current intake or review form after a same-page reload when the
  browser can verify the view's ownership. Restoration preserves the live
  collector and saved answers without submitting or approving. Different views,
  stale decisions and unconfirmed submissions retain deliberate reopening.

- Add saved-request inspection and read-only accepted answers, direct opening of
  the only registered draft form, and saved-answer context above remaining intake
  questions (#242, #243, #255). The selected refinement pairs bold
  **Saved goal:** and **Done when:** inline with their literal values and uses
  **Still needed** for remaining instructions. Browser actions still cannot
  build or dispatch.
- Preserve entered wording and use the reading font for prose; keep technical
  values in monospace. Instructions name the next control (#254).
- Add a shared recovery cursor and interruption fixtures that preserve saved
  state and ownership. Unknown effects still prohibit automatic retry.
- Retain per-test and phase timing plus slow-test Python stacks for full coverage
  measurement. Unfinished receipts remain unusable; process budgets and source
  coverage boundaries are unchanged.

- Add opt-in `--format markdown` to consultation `prepare`, `status` and
  `evidence` for both verbs (#246). Prepare omits full frozen source text;
  status/evidence show retained identities, answers and numbered citations.
  JSON stays the default with unchanged v1 envelopes, bytes and exit statuses.
  The compatibility fixture adds the six optional format arguments deliberately.

- Allow 25 minutes for the instrumented Windows coverage process, with matching
  enclosing limits; ordinary qualification and non-Windows limits are unchanged.
- Allow 25 minutes for ordinary Windows qualification, with a 30-minute hosted
  job for setup and evidence upload. POSIX and supplemental coverage limits,
  individual operation deadlines and qualification evidence guards are unchanged.
- Add `init --for roundtable` to write a validated explicit-model seat config,
  report no-spend preflight and print the next prepare command (#240).
- Run Windows installed-wheel qualification in fresh virtual environments to prevent runner-wide package conflicts.
- List the `roundtable` skill in the Claude Code marketplace entry. The skill
  shipped in the v1.3.0 tag but the entry named only the Harness skill,
  `cross-review` and `smart-test`, so Claude Code never loaded it.
- `assess-citation --decisions FILE` records several citation decisions made
  against one evidence view in one call: all of them or none, with one
  checkpoint advance (#238). Single-decision calls behave as before. Those five
  options are no longer argparse-required: a call that omits one still exits 2,
  now with a JSON refusal naming the missing options instead of a usage error.
  The surface fixture is rewritten for the new `--decisions` option.
- Add no-spend `roundtable check` and `source-review check` with per-seat local binary/login checks, fixes and explicit model-access uncertainty (#237).

## 1.3.0

`plan` and `fix` start from a command: `init --for plan` and `init --for fix`
write the starter files each verb reads (O-70). See the
[release notes](docs/release-notes-1.3.0.md).

- Include browser draft intake, preview and explicit intent approval in 1.3.0,
  retaining the existing CLI/agent forms and owner authority. The local server
  serves form assets and registered-task navigation only; build grants, dispatch,
  resume and general snapshot navigation are deferred to 1.4.0. Direct HTTP
  execution routes and the build launch flag refuse before owner execution.
- Distinguish confirmed browser form saves and intent acceptance from unconfirmed
  submissions. Retained read-only forms show the owner’s success message; accepted
  cards no longer display a draft-only warning. Stale checks, disabled controls
  and no-replay behavior remain unchanged.
- Lead browser cards with the saved or accepted state, keeping the work goal
  beneath it. The list is headed “Saved work”; confirmed forms update their
  headings, and partial drafts remain labeled as needing more answers.
- Keep browser intake and Refresh usable when session storage is unavailable.
  Private launcher links still authenticate the current page and remove the
  fragment; reopening the complete link restores access after a page reload.
- Explain the next form after saving with a bold Tip and a Continue form or
  Review your answers button in Saved work, selected from saved state. Accepted cards
  explicitly say intake and intent review are complete.
- Retain native-memory failure receipts when a provider returns a non-object
  content entry; reject malformed entries through the structured refusal path.
  Add offline regression coverage for native responses, Spec evidence handoff
  and saved-history integrity.
- Prepare Codex plugin onboarding without relying on helpers outside the installed
  plugin, and include the shared roundtable skill in its package.
- Count forced probe backups before starter writes, preserving the existing
  entry bound. Retain qualification timing and slow-stack diagnostics.
- Preserve generated native-memory status, staleness and provenance in bounded
  recall/refresh context and document resolution, including known-WRONG
  tombstones. Source and verdict changes still invalidate old handles. Expire
  raw rows with nonfinite timestamps.
- Make installed qualification reject editable, copied-source and optimized
  Python runs before effects. Record the final aggregate exit separately from
  the pytest exit so later memory/plugin failures cannot leave a zero receipt exit.

- Add consultation `evidence` inspection of frozen cited lines and checkpoint-bound
  `assess-citation` judgments without rewriting answers or dispatching a model.
  Preserve assessed answers when cancellation interrupts saved replay.
- Add explicit Antigravity consultation seats with frozen model/effort, bounded
  single-use supervision and correlated session/finish stream checks. These checks
  do not establish tool isolation. Codex seats can request explicit reasoning effort.

- Add bounded `source-review` and `roundtable` CLI preparation, dispatch,
  inspection and abandonment over immutable selected source bytes. Both host
  skill integrations use the same contract; Codex packaging includes both.
- Preserve requested versus reported model identities, per-turn process evidence,
  replay protection, call budgets and unresolved dispatches. Offline checks do
  not qualify live host/model behavior.
- Correct Claude refusal classification for completed nonzero exits; uncertain
  supervision failures still refuse retry classification.

- `init --for fix` removes what it wrote when a later write refuses: the
  registry if it wrote one, and the `probe.json.bak` it made under `--force`.
  The old probe stays in place (O-78), as `init --for plan` already does.
- `build` refused participants that carry review tools or a `review_mode`
  ("Build proposals cannot carry review tools or policies") with a generic
  next action. That covers every profile `init` writes. The refusal now names
  the participants and says to plan the work again with participants that can
  propose files. `init --for plan`'s `next_action` says up front that its own
  participants cannot build (O-77). The message, type and exit code are
  unchanged. The check now runs before `build` asks for dispatch flags, so a
  registry whose participants carry tools gets this refusal without
  `--allow-external` or `--allow-native`, where it used to get the
  dispatch-authority refusal first. The CLI guide says the starter journeys
  run from a checkout of this repository with a virtual environment activated.
- The Claude Code plugin is served from the latest release tag, pinned by
  commit, instead of from `main`. The marketplace entry's source is `github`
  with the tag as `ref` and its commit as `sha`. Users get the released skills
  while `main` moves on, and `main`'s version can move ahead of PyPI. The
  catalog changes only at a release, after the tag exists (runbook step 9).
  Probed live on Claude Code 2.1.284.
- `init --for fix --scope FILE… --interpreter PY --tests PATH…` writes the
  trusted probe `fix` reads, `probe.json`, and the participant registry if
  there is none (starter-files T2). The probe runs the named tests with
  pytest; it is checked by the repair module's own rules before anything is
  written, and `init` runs nothing. The envelope adds `files`, every path
  written, and its `next_action` previews the repair; a symlinked `--project`
  is written resolved. New options on `init`: `--for`, `--scope`,
  `--interpreter`, `--tests`. `init` without `--for` prints what it did
  before, with one exception: `--f` and `--fo`, which argparse used to read as
  `--force`, are now ambiguous; spell `--force` (or `--forc`).
- `init --for plan --goal TEXT --scope FILE… --interpreter PY --tests PATH…
  [--task-dir DIR]` writes a work request `plan --request` accepts as written
  (starter-files T3): the goal, the scope, the named tests as acceptance, one
  task, distinct worker and reviewer from the registry, and an effects manifest
  frozen over the checkout with the tests protected. It goes beside the task
  directory, as `<task-dir>.work.json`, outside the checkout (default
  `~/harness-tasks/<project>-plan`), and is checked by every validator `plan`
  and `build` apply before it is written; a refused `init` removes what it
  wrote. Writing it accepts nothing. New options on `init`: `--goal`,
  `--task-dir`; `--t` is now ambiguous between `--tests` and `--task-dir`.
  A request over the 1 MiB `plan --request` reads is refused. `init` with
  `--scope`, `--interpreter`, `--tests`, `--goal` or `--task-dir` but no
  `--for` is refused in new words: "… need --for".
- `examples/starter/participants.json` (starter-files T4): two command
  participants, `lead` and `reviewer`, that finish the CLI guide's
  `plan-starter` and `fix-starter` journeys with no model call. `lead` applies
  one declared replacement; `reviewer` approves without judging. Example code,
  carried inline as `python -c` (a readable copy is `examples/starter/worker.py`),
  so it needs `python` on PATH. Both journeys now run as printed in CI.
- A refusal for a path through a symlink now names the outermost link and
  the path to use (#190, starter-files T5, O-76), for example "Task storage
  cannot traverse a symlink: /tmp links to /private/tmp; use
  /private/tmp/my-work". This covers task storage, the `fix` checkout, and a
  saved task whose project no longer resolves. The rule, the exception type
  and the exit codes are unchanged. The CLI guide's task directories move
  from `/tmp` to `~/harness-tasks`.
- When the checkout changed after `init --for plan` froze it, the preview's
  "Effect preimages disagree with work evidence" refusal names
  `init --for plan --force`, and `plan`'s stale-work `next_action` names
  `init --for plan` with a new `--task-dir`.

## 1.2.0

A refused native Claude turn no longer strands a review task (#182). See the
[release notes](docs/release-notes-1.2.0.md).

- A native Claude participant turn that the CLI refuses before any model runs,
  for example an expired login or no usage credits, no longer leaves a review
  or assessment task stuck (#182). When the CLI exits with a structured error
  result that reports no model usage, the Harness saves that result on the
  failed turn as `native_refusal`. `reconcile-task --retry-refused` (and
  `reconcile-review --retry-refused`) then authorizes one retry of that turn,
  and `resume` continues without repeating completed turns. Diagnostic text
  alone never qualifies; a turn without this evidence still reconciles by
  reply or closes with `cancel-task`.
- `init --profile claude|codex` now says a review needs `--allow-external` and
  only `plan` and `build` also take `--allow-native`.

## 1.1.0

Every task verb is reachable from a fresh install (the first-run journey,
#171 to #178). See the [release notes](docs/release-notes-1.1.0.md).

- Publish Attune Harness as a Claude Code plugin from
  `.claude-plugin/marketplace.json`. It carries the Harness skill (the same
  source Codex uses), `cross-review` and `smart-test`, with no MCP server. The
  Spec workspace skill and the maintainer release skills are not included. The
  Codex plugins and the Python package are unchanged.
- The Harness skill no longer names the 0.6.0 CLI. A test checks every command
  and option it shows against the CLI surface of the version it ships with.
- The README gains "Your first five minutes" (init, a test preview and the
  review intake). The CLI guide's review section opens with the bundled
  runnable example. Both, and the guide's `init` block, are journey-tagged
  and run in CI as written. The plan/build and fix sections say why they have
  no copy-and-paste example yet. A draft of the 1.1.0 release notes is added.
- One refusal shape for the task verbs. A rejected combination of valid
  options for `review` or `fix`, such as `fix --goal` alone, now prints a JSON
  refusal envelope with `error` and `next_action` on stdout and still exits 2;
  it was an argparse usage message on stderr. Unknown flags and malformed
  arguments remain argparse errors. Refusals from review and fix intake, the
  saved-task controls and `test` now always carry `next_action`. New golden
  rows are `fix-incomplete` and `test-refusal`.
- Add `--format json|markdown` (default `json`) to `plan`, `build`, `review`,
  `fix`, `test` and `resume`. Markdown prints the same envelope for people,
  with the same exit code. `status --format markdown|html` now works for every
  task profile, not only `feature-work-v1`. **Behaviour change:** in 1.0.1
  that combination refused non-feature tasks with exit 2; it now renders and
  exits 0. JSON output is unchanged.
- Review intake path refusals now say how each path was read: the value given,
  whether it resolved against `--project` or was absolute, and the resolved
  path, plus the rule (`--document`, `--context` and `--corpus` against
  `--project`, `--config` against the working directory). A missing registry
  names its absolute path. The CLI guide documents the bundled review example's
  working command, which the cold-start test runs as written.
- Add `attune-harness init`, which writes a starter `participants.json` from
  the `demo` (offline, deterministic), `claude` or `codex` profile. It refuses
  to replace an existing registry unless given `--force`, which keeps a
  backup. `review`, `fix` and `plan` without a registry now refuse with a
  `next_action` that names `init`. New golden rows are `init` and
  `init-refusal`, and the compact `--help` gains a "Getting started" section.
  Existing envelopes, exit codes and defaults are unchanged.
- Add a cold-start journey test to every installed-wheel platform job. It runs
  the CLI guide's journey-tagged blocks as written, from an empty directory
  with no participant registry. Journeys that do not work from a fresh install
  yet are strict expected failures, each naming the first-run journey task that
  fixes it.

## 1.0.1

- Repair links in the PyPI-rendered README by pointing to release-specific
  repository pages. Keep the published package's runtime and dependency pins
  identical to 1.0.0.
- Check that future README Markdown links work when rendered by PyPI.

## 1.0.0

- Publish the v1 compatibility contract from the rc2 candidate with no runtime
  or saved-state format change. The rc2 fix to the unconstrained `[all]` and
  `voyage` dependency resolution is included.
- Make 1.0.0 the default stable installation on PyPI. Document the supported
  journeys and limits, including experimental native model work and host
  integrations that still need observed use.

## 1.0.0rc2

- Pin `httpx2` in the `voyage` extra (and therefore `all`) to the version
  required by the signed plugin import closure. A fresh unconstrained
  `attune-harness[all]` install no longer selects a newer incompatible
  transitive version. This candidate supersedes rc1 for installation testing;
  rc1 remains published and its evidence is retained.

## 1.0.0rc1

- Support release candidates on production PyPI while preserving exact-commit,
  qualification and unused-version checks. Simplify the README introduction,
  link the worked example, and recommend the complete `[all]` installation.

- Prepare `1.0.0rc1` package metadata and capture the candidate saved-state
  fixture from a clean, installed local writer wheel. The fixture retains exact
  record bytes and reader/replay/refusal cases; publication and the observed
  candidate period are separate release steps.

- Pin each CLI argument's accepted choices and default in the 1.0 surface
  fixture, including the working-directory default for `spec intake --project`.
  Reconcile current-main signed-plugin and Voyage qualification claims with
  their bounded platform and recorded-response evidence.

- Read a single memory configuration with both native recall roots and saved
  storage: `memory recall` sets aside the saved section while `memory saved`
  continues to use it.

- Executable plugins can read selected installed wheel metadata through the
  bounded import closure, supporting offline Voyage SDK and compiled dependency
  imports without exposing site-packages or undeclared distribution metadata.

- Preserve the host-owned `dispatching` stage when a provider adapter reports
  an interrupted subprocess, refusing automatic replay without exposing child diagnostics.

- Legacy Codex build timeouts can retain an explicit operator stop observation
  for one bounded retry, without inventing historical process evidence.

- Add a signed Python plugin `run` binding with explicit grants, a declared
  import closure, bounded subprocesses, and unresolved receipts when host
  evidence changes. MCP and review wrap results as untrusted data.
  Network plugins await host-owned provider journals; platform qualification
  claims remain unchanged.

- Add the empty active deprecation register and opt-in envelope notice helper
  for the stable compatibility promise. Pin actual retrieval MCP listings by
  protocol version and the A2A local profile. No current form is deprecated;
  the candidate saved-state freeze remains pending executable-plugin completion.

- End the legacy memory adapter transition (D28): `reader: adapter` is now
  refused with "Memory reader must be 'native'". Native formats remain frozen
  as read; offline worker and native read envelopes replace adapter fixtures.

- Preserve optional deferred opportunity-review checkpoints on saved tasks,
  with visible resume guidance and `memory saved list --pending-review`.
  Task completion does not clear a pending review.

- Add explicit `memory saved` save, inspect, search, revise, withdraw, complete
  and reindex commands. Local POSIX files retain history and retry identities;
  optional Redis indexing reports pending work without losing durable saves.

- Codex build proposals isolate user configuration and plugin integrations.
  Stopped native timeouts retain process evidence and support one explicit,
  checkpoint-bound retry while preserving the failed attempt.

- Raise the complete-checkout snapshot limit to 2,048 entries for build and
  repair, consistently across capture and validation. Files, directories and
  Git metadata remain checked; the 16 MiB tree and 64 KiB edit limits remain.

- Preserve attributed design feedback and a current discussion question in task
  briefings, with consistent section labels and accessible definition controls.
  Keep presentation revision, task inspection time and report time distinct;
  historical/stale/completed tasks withhold the retained question.

- Add a Saved Tasks entrance through explicit `status --include-task` inputs.
  Human briefings separate context, goal, desired end state and current focus;
  optional attributed summaries stay bound to their continuation revision.
  Local reply controls prepare text for an assistant without sending, approving
  or executing it. Default JSON and saved task authority remain unchanged.

- Add opt-in `status --format markdown|html` return-to-work views for saved
  feature-work tasks. `--continuation FILE` adds an explicitly supplied stopping
  point, attributed external progress and a comparison with retained request scope.
  Current task guidance takes precedence; supporting evidence stays inspectable.
  Default JSON output and task execution semantics remain unchanged.

- Add the workspace MCP profile, Spec intake/presentation CLI, and local Claude
  and Codex plugin candidates. Lifecycle gates remain a separate prerequisite;
  the Spec skill stops at that boundary. No marketplace release is claimed.

## 0.6.0

- Memory serving checks active curated membership and configured-root file
  verdicts before display. `memory serve --for PROMPT` adds bounded prompt
  search; banners carry source/trust framing and an influence-disclosure
  reminder. File pointers with no authorized or readable verdict scope are
  omitted, while diagnostic `memory redis` reads retain their contracts.

Changes since 0.5.0, each `src/` change with its different-model review
recorded in its pull request. The three lines after the first three landed
together after the overnight run of September 23, 2026, so that three
sibling pull requests did not conflict on this section.

- Fixed: `memory scratch keys` on the file store no longer deletes a record
  that a compare-and-set wrote after the listing read the expired one. The
  listing removed a lapsed file without looking again, so a
  `stash --expected-version` that replaced it in between reported `ok` for a
  record that was then gone (reproduced: 35 in 34,555 compare-and-sets over
  20 seconds against a looping `keys`). The removal now takes the store's
  lock in one attempt and reads the file again under it; when the lock is
  busy or cannot be taken, the lapsed file stays for a later listing and is
  still never served. `.scratch.lock` therefore also appears in a file store
  after the first expired file is removed. The stored stamp grammar now
  accepts ASCII digits only and no trailing newline, as "Stored formats"
  documents. `forget` and a stash without an expected version still take no
  lock (second review of #116).
- Added: plugin bundles, the first of plan task 4.3's four cycles under the
  approved executable plugins spec (D22, decisions 1 to 3): a manifest with
  `grants` (`secrets`, `paths`, `scratch`, `time`, `output`) or `declares`
  (`imports`, `network`, `reads`, `writes`, `subprocess`, `vendored`) is a
  plugin, any other name in either field refused as manifest schema version 2
  material. A plugin enables and is called only against the accepted
  registry, whose `extensions` section gains `signers` (fingerprints and
  public key blocks) and `revoked` (artifact digests) beside the
  registrations, and whose registration may carry a `grant`, checked to be a
  subset of the manifest's grants. The bundle carries `artifact.sig`, a
  detached OpenPGP signature over the artifact digest's 64 hex characters,
  its packets walked before gpg runs so that only Signature packets of
  definite length reach the verifier,
  verified inside the lease at `enable` (`extension enable --registry`) and
  before and after every call by `gpg --verify` in a bounded subprocess, in a
  private home the host creates and removes, against the registry's key
  blocks only, with the verdict read from the status lines and never from
  the exit status; unsigned, unlisted, no public key, tampered, revoked
  artifact, expired key, revoked key, absent `gpg` and a verifier that fails
  or says nothing are each their own refusal. Enable and call receipts carry
  `plugin`: the signer, the effective grant, the acknowledged declarations,
  and the words that a signature means this exact bundle was reviewed under
  the brief and that declarations are recorded, not enforced. Data-only
  bundles are unchanged. No plugin code runs yet: the `run` binding, the
  bootstrap and Voyage are the later cycles, and the README's protocols row
  still lists executable plugins as unqualified. Tested with scratch keys on
  all three platforms (`tests/test_plugin_signing.py`, in the platform
  selection); the envelope table gains `extension-enable-plugin`. Under
  D29.1 the Windows unknowns are probed inside this cycle:
  `tests/test_plugin_probe.py` finds gpg on each platform job (PATH first,
  then the known install locations, Git for Windows' among them), verifies
  by status line, produces the refusals, and launches the child bootstrap
  with its finder; its receipt lands in the platform artifact as
  `plugin_probe`. Every receipt carries `verifier`, the gpg path, version,
  path style and status keywords used. First findings: Git for Windows'
  MSYS gpg treats a backslashed or a `C:/` path as relative, so the
  verifier reads the build's style from `gpg --version`'s `Home:` line and
  hands such a build `/c/...` paths; and every gpg call on Windows costs a
  worker, a Job Object and an agent start, so the verifier probes a build
  once per process and the tests start one agent per scratch home.

- Changed: the `memory scratch` record is a named, versioned format,
  `attune-harness/scratch` version 2, its header first: the format's name
  and version, the `writer` (the package and its version, read from the
  metadata) and a per-record `version` that counts successful stashes.
  `stash --expected-version N` is a compare-and-set that refuses a lost
  update with `failed`, what was expected and what was found, and nothing
  written, under a bounded lock on the file store and `WATCH`/`MULTI`/`EXEC`
  or `SET NX` on Redis; a write whose effect cannot be known is reported as
  `uncertain` with the version and the stamp it carried, never retried and
  never diverted. A stored stamp may end in `Z`, and a record whose stamp
  or nesting the reader cannot read is foreign, skipped rather than
  raised. The record 0.4.0 and 0.5.0 wrote is read in place and reported
  as version 1; the first stash over it writes the current format. The
  `stash` and `retrieve` envelopes gain the header keys, the refusal and
  uncertain envelopes are pinned, and `docs/envelopes.md` gains "Stored
  formats", the compatibility list's first entry (native memory Task 5,
  plan task 3.4, D21.6).
- Fixed: the task reader parses each top-level `<task>` block on its own, so
  prose between two tasks (a bare `&`, a `<`) no longer drops the whole plan
  to the regex path where entities stop being decoded; a block the parser
  rejects falls back alone and is reported as dropped if neither path can
  read it; orphaned content between blocks is still reported; a plan whose
  task tags do not balance, or that carries a comment or CDATA section in
  the task region, keeps the whole-plan path as before. The regex path also
  accepts `</task >` (O-58, #98).
- Fixed: the plan-state writer and the Voyage index writer replace their
  target through `features.replace_file`, which retries for a bounded time
  on Windows while a reader holds the file, as the run store already did; a
  reader holding a plan open no longer fails `save_state` there. A guard
  test pins every spelling of a replace under `src/` to `features.py` and
  the effects host's `dir_fd` replace in `repair.py` (O-59, #99).
- Changed: the `memory` command binds structlog to stderr once per process,
  through a writer that resolves the current stream on every line and drops
  a diagnostic on a missing or closed stream instead of failing the command;
  `main` owns the binding and `execute` no longer rebinds it (O-67, #100).

- Added: `plan --import-plan PATH --allow-outside-project` accepts a plan
  file outside the project when it is named explicitly (spec authority Task
  5, plan task 3.2; D4, D20.3): the plan is read once through `spec_state`
  (schema versions 1 and 2; any other refused with the next action) and
  `spec_legacy`, converted exactly as the implicit import is, and the
  conversion leaves one receipt line in `import-receipts.jsonl` beside
  `record.json`, the path as given (normalised) and resolved, the file's
  SHA-256, the state comment read or whether one was present and ignored,
  what was mapped, what was not (the reader's disclosures by count, kind and
  digest; the record keeps them in full), and the time, the line's room
  checked before the record is saved; a `--reimport` of such a task, one
  whose bound plan lies outside the project, appends a second line. A plan
  the flag names inside the project is refused. The original is only read.
  The implicit import and its refusals are unchanged. Fixtures under
  `tests/fixtures/plans/`, one plan from attune-ai's own `.claude/plans` and
  the seven Harness plans of the Task 2 differential, each with its origin
  recorded; the journey with its envelope, receipt and refusals is
  `docs/journeys/r4-legacy-spec-state.md`.
- Added: the `all` extra, `pip install 'attune-harness[all]'`, installs the
  two qualified extras, `redis` and `voyage`, in one word; it is
  self-referential so the pins stay where they are. `memory-native` stays
  explicit because it is experimental and POSIX-only. The base install is
  unchanged.
- Added: the R2 clean-environment journey, plan, accept, build, review and
  status with `attune` absent and no model called, runs three ways (spec
  authority Task 4, step c; D23.1): as `tests/test_r2_journey.py` in the
  platform selection, so the Windows jobs run it too and fail rather than
  skip on an outcome the test does not name; as the `journey` section of
  `scripts/check_installed.py`, in every mode, the whole journey where
  attune-forms is installed and the install-hint refusals from the
  `--no-deps` wheel, with the adapters and model calls read from the
  evidence; and in the release gate, whose build job now also installs the
  wheel with its base dependencies from the index under the lock files and
  asserts on both reports. The platform receipt carries the section's
  outcome as `r2_journey`, on Windows the build's refusal in the platform's
  own words if it refuses. The sequence and its envelopes are in
  `docs/journeys/r2-clean-environment.md`.

- Changed: the work-acceptance host and the plan import moved from
  `spec_bridge` to `work_accept`; `WorkSpecBridge` is `WorkAcceptance`. Every
  refusal text, the readiness check and the import receipts are unchanged,
  and the legacy plan reader that remained is now `spec_legacy` (spec
  authority Task 4, step a and step b's rename; D20.1, D23). The gate tests
  are `tests/test_work_accept_gate.py` and the reader's
  `tests/test_spec_legacy.py`.
- Changed: `plan --accept` and `plan --decision` walk the workspace's
  execution stages instead of opening at the task gate: `approval`, then
  `start_execution`, then the execution boundary's lifecycle gate with
  Harness's readiness checks as its receipts (the planner assignment and the
  required controls), then the task and its result, which is the gate the
  human decides at, as before. A draft whose required control no runner
  supports now stops at the blocked gate: `plan --decision` retains that gate
  as the decision, and `plan --accept` refuses with the receipt's words, the
  same words the bind refused with. The refusal for missing intent is
  unchanged and still precedes the walk; every accept and decision envelope
  keeps its keys. `chair_required` is wired and has no Harness source yet
  (spec authority Task 4, step b, second half; D23.2, D24).
- Changed: the envelope table's recorded gaps are closed, additively. The
  feature-work envelopes, `plan`, `build`, `status`, `resume` and
  `reconcile-task` on work and their refusals, and every result
  `memory scratch` returns, carry `schema_version: 1`; `triage-check`,
  `repair-economics` and `github-checks` carry `status: completed` on
  success and `schema_version: 1` on their refusals, which the table now
  pins as two refusal rows. `code-config` keeps no `status`: its envelope is
  the retrieval config that `index plan --config` reads back, and a test now
  runs that round trip. Fifteen golden rows change or are added; nothing is
  renamed or removed (the first freeze cycle, 4.1; D27.2, with `code-config`
  the one exception it did not foresee).
- Removed: the five empty extras, `tokens`, `verify`, `rag`, `review` and
  `mcp`, kept since 0.4.0 so that an existing `pip install
  'attune-harness[review]'` went on working. The README promised their
  removal at 1.0 and D27.6 put it in the first freeze cycle. An install that
  still names one gets pip's warning that the extra does not exist and the
  base install, which carries everything they installed; drop the bracket.
- Added: the compatibility list, `docs/compatibility.md`, and the first of
  its guards. The command line's surface, twenty-eight verbs with their
  subcommands, positionals and their arity, required options and every
  option string, is read from the parsers
  by `attune_harness.cli_surface` (the parser is now built by
  `cli.build_parser`), committed as `tests/fixtures/compatibility/surface.json`
  and rendered as the list's table; `tests/test_compatibility_surface.py`
  fails when any of the three disagree, and `scripts/compatibility_surface.py`
  rewrites the fixture and the rows on purpose. The Python API's seven names
  are pinned by parameter in `tests/fixtures/compatibility/public_api.txt`,
  and `tests/test_public_api.py` runs the README's example as written with
  its two variants (the interface freeze, 4.1, first cycle; D27.1, D27.4).


## 0.5.0

Memory is native. `attune-harness memory recall`, `resolve` and `refresh`
read explicit `raw`, `personal` and `curated` roots with Harness's own
reader by default, nothing from attune-ai on the path: the standard library
for the raw tier and attune-rag's keyword retriever, already in the base
install, for the document tiers (native memory Phase 2, D19). The reader
reproduces the adapter's contract, its refusal texts, the strict content
gate carried verbatim from the sanitizer's patterns, and the provenance and
staleness metadata on document items; a differential against attune-ai's
adapter, run where its checkout exists, agrees on statuses, result order,
texts, versions and every item's metadata. `"reader": "adapter"` keeps that
adapter selectable as the rollback until the transition ends. The import
guard's known list is empty; the release gate reads a raw root from the
`--no-deps` wheel and asserts on the receipt; the golden envelope table pins
the native shapes. The reader is POSIX-only until the Phase 4 decision; on
Windows it reports the refusal. Interfaces may still change before 1.0; the
README's qualification table says what is and is not covered.

- Changed: the native reader is the default, Phase 2 step 2.4 (D19).
  `memory capabilities|recall|resolve|refresh` read the roots with Harness's
  own code unless the memory config says `"reader": "adapter"`, which keeps
  attune-ai's adapter selectable as the rollback until Task 9. The import
  guard's known list is empty; the adapter import is allowed only inside
  that branch, and a test constructs the default host and shows nothing from
  attune loads. The installed checks read a raw root through the reader in
  every mode, the `--no-deps` release gate included, and record the POSIX
  refusal on Windows; the golden table pins the native success envelopes.
- Added: the native reader's document items carry the adapter's provenance
  and staleness metadata, Phase 2 step 2.3 (D19): `provenance` (tier,
  source, author class, the instruction-shape flags and the
  `<recalled_memory>` envelope) and `unverified_days`, `staleness` and
  `status` from the file's age, its `verified:` date and the `.verdicts.jsonl`
  sidecar, computed as the curated audit computes them. `memory_controls`
  carries the patterns, the digest, the verdict loader, the age basis, the
  tiers and the labels from attune-ai's source. The differential against
  the adapter now compares item metadata and adds an adversarial corpus;
  both agree completely. The adapter's telemetry write is not reproduced.
- Added: the native memory reader, Phase 2 step 2.2 (D19). With `"reader":
  "native"` in the memory config, `memory capabilities|recall|resolve|refresh`
  read the `raw`, `personal` and `curated` roots with nothing from attune-ai:
  the standard library, plus attune-rag's keyword retriever, already in the
  base install, for the document tiers. The reader reproduces the adapter's
  contract as the Phase 2 design note records it: the config validation and
  its words, the binding, the descriptor walk (POSIX-only, as the adapter),
  the 8 MiB, 4,096-file, 64 MiB and 30-day bounds, the raw tier's ranking
  and exact `cwd` scope, the document tiers' ranking over a snapshot that
  keeps mtimes, the frontmatter authority check, the strict content gate
  carried into `memory_controls.py` (the sanitizer's blocking secret and
  personal-data patterns, verbatim; a match refuses in the adapter's words),
  the four statuses and the refusal texts the differential covers. The provenance fields and staleness
  annotations follow in 2.3 with the differential harness; the default stays
  `adapter` until 2.4. A differential test against the adapter runs where
  `ATTUNE_TEST_ADAPTER_ROOT` names the checkout.
- Native memory Phase 2, step 2.1 (D19): the compatibility fixture
  `tests/fixtures/memory_compatibility.json` is on `main`, byte identical to
  the accepted one and pinned by digest and shape on every platform; the
  success envelopes of `memory capabilities|recall|resolve|refresh` are in
  the golden table over an in-process double of the adapter's four-member
  contract; the Phase 2 design note carries the measured dependency (40
  attune-ai modules, 455,609 bytes, on the read path) and the fixture's
  coverage gaps for 2.2.
- Docs: findings-log rows for the `memory serve` and lease reviews and the
  tally over eight full records; the 1.0 plan links the envelope table now
  that it is on `main`; the release runbook records what automating 0.4.0's
  steps taught, including the empty-index flake on a platform job and the
  `dist/` prefix in `SHA256SUMS`.

## 0.4.0

The install is batteries-included and memory is served. `pip install
attune-harness` carries the review, test, acceptance and MCP journeys (D15);
`pip install 'attune-harness[redis]'` adds `memory redis`, read-only reads of
the Redis Stack keyspace a hydration keeps warm, the Redis backend for
`memory scratch` working memory, and `memory serve`, the recall digest as
plain text for a session-start hook that fails open (native memory Task 4,
D16 to D18). The run store's lease waits a bounded two seconds before it
reports busy. Every CLI verb's envelope is pinned by a golden table ahead of
the 1.0 freeze, the review loop is recorded as data with a Windows traps page,
and `docs/plan-1.0.md` lays out the four phases to 1.0.0. Interfaces may
still change before 1.0; the README's qualification table says what is and
is not covered. attune-ai cannot share an environment with this release
(`mcp` 2.2.0 against its 1.29.1); use `pipx` or a separate venv.

- Docs: `docs/plan-1.0.md`, the four phases between 0.4.0 and 1.0.0, twenty
  tasks with their acceptance receipts, the decisions each needs, and
  measured cycle estimates; nothing in it is authorized by itself.
- Pinned: the envelope of every CLI verb, ahead of the 1.0 freeze.
  `tests/test_golden_envelopes.py` runs each verb, and each subcommand of
  `extension`, `index`, `memory redis` and `memory scratch`, in-process on the
  cheapest deterministic fixture that yields an envelope and compares the
  sorted top-level keys, `schema_version`, `status` and exit code to a
  checked-in table; renaming or dropping a key now fails exactly the case
  whose id names the verb. Where a success envelope is reachable offline it
  is the one pinned; `build` before acceptance, `index build|update|inspect`
  and `retrieval-task` without a generation or `--allow-provider`, and the
  memory host route without attune-ai pin their refusal or `unavailable`
  envelope instead, and `mcp-serve` is not pinned because its stdout is the
  MCP protocol stream. `docs/envelopes.md` carries the same table as the
  compatibility surface the 1.0 changelog will point at, and a test keeps the
  two in step. The pass also recorded, without changing them, that the
  feature-work (`plan`, `build`, their `status`) and `memory scratch`
  envelopes carry no `schema_version`.
- Changed: the run store's writer lease waits a bounded time, two seconds
  like the record replace and the event writer's lock, before it reports
  `Run is busy; another owner holds the writer lock`. Two callers touching
  one run in the same moment no longer turn a millisecond overlap into a
  refusal a human has to act on; a holder that keeps the lock past the
  bound is refused in the same words, and nothing runs unlocked. Only a lock
  another owner holds is retried; a file system that cannot grant one is
  reported at once, as `Run lock cannot be taken here`, where it used to be
  called busy. Tests that hold a lease and expect the refusal now see it
  after the bound; the bound is `review_store.LEASE_RETRY_SECONDS`, read
  when the lease is taken.
- Added: `attune-harness memory serve [--limit N] [--chars N]`, the recall
  digest as compact plain text for a session-start hook: a header with the
  count, the hydration stamp and the host, one line per curated node, and a
  footer saying the memory is untrusted evidence and how to read one node or
  search. Node lines are dropped from the end to fit `--chars` and the header
  then says how many are shown. It fails open: with no digest, for any reason
  from a missing `redis` section to an unreachable server, it prints one
  `skipped` line on stderr, nothing on stdout, and exits 0; a console that
  cannot encode a character gets a replacement, never a traceback. The
  installed checks confirm the fail-open path on every platform.
- Tooling and docs for the review loop: `scripts/review_prep.sh <branch>`
  makes the read-only archive a different-model review works from, the diff
  against the base and a mutation-table scaffold; `docs/review-findings.md`
  logs what each of the fourteen reviews so far found that the author had
  missed, sorted into eleven classes; `docs/windows-traps.md` records the
  five Windows differences that cost a finding or a failed job in September
  2026, with the fix for each, and the review brief points at both.
- Qualified: the memory verbs from an installed wheel, the third and last
  step of native memory Task 4 (D18). Every platform job installs the
  `redis` extra with a new `requirements-redis.lock` and, with no server,
  confirms that `memory redis status` and a Redis-backed scratch report
  unreachable, that the file scratch store round-trips, and that nothing is
  written to it when Redis is refused; the release gate's offline check does
  the same with the extra absent, where the report names the extra. The CLI
  guide gains a Memory section documenting the config's `redis` and
  `scratch` sections, the verbs, and the statuses.
- Added: `attune-harness memory scratch capabilities|stash|retrieve|forget|keys`,
  working memory behind one small backend interface, the second step of
  native memory Task 4 (D18). Values are JSON up to 64 KiB under keys of up to
  128 characters, with an optional time to live. Two backends, chosen once at
  startup from the memory config's `scratch` section: a stdlib file store in
  the base, one file per key under a directory the config names, which
  declares neither sharing nor signals; and, with the `redis` extra, a Redis
  store under `attune:harness:scratch:<namespace>:`, outside the keyspace a
  hydration rebuilds, which declares sharing across processes and machines.
  A configured Redis that cannot be reached makes scratch `unavailable` and
  is never replaced by the file store; no `scratch` section means `disabled`.
- Added: `attune-harness memory redis status|digest|related|node|search`,
  behind a new `redis` extra (`redis` 5.3.1), the first step of native memory
  Task 4 (D16, D18). It reads the Redis Stack keyspace a hydration keeps warm,
  `attune:memory:*` with the `idx:attune_memory` index and the `recall_digest`
  and `recall_related` functions, and issues no write. Every answer is an
  evidence packet with an authority binding (host, index, hydration stamp)
  and the untrusted-evidence guidance; the `text` body of a file, lesson or
  rule pointer is never served, a curated node's own record is what its reads
  return. Every id `search` hands back is one `node` accepts, bare for a
  curated node and family-qualified for a pointer; `related` follows the
  hydration's function and refuses a lesson or rule id rather than answering
  that it does not exist. The backend is chosen at startup from the memory config's
  `redis` section (a URL or the variable that holds it, an optional password
  variable); a configured Redis that is unreachable, or without the index or
  the `attune_memory` function library, is `unavailable` with the reason,
  nothing is diverted to a file, and no `redis` section means `disabled`.
- Changed: `pip install attune-harness` now installs what the review, test,
  acceptance and MCP journeys need: `attune-forms`, `attune-verify`,
  `attune-rag`, `mcp` and `tiktoken`, pinned exactly, where before each was an
  extra a user had to know to ask for (D15). `voyage` and `memory-native` stay
  extras because they make paid calls. The old extra names `verify`, `rag`,
  `review`, `mcp` and `tokens` still install as empty extras until 1.0, so an
  existing command line keeps working. Every dependency still loads on first
  use through the same gate, so a wheel installed without its dependencies
  reports each missing piece instead of failing; the report for a piece of the
  base now gives the reinstall command rather than naming an extra. One
  consequence, decided with eyes open (D15, amended): Harness pins the MCP
  SDK's 2.x line and attune-ai its 1.x line, so the two cannot share one
  environment, and `pip install attune-harness` over attune-ai replaces its
  SDK and exits 0. The README leads with an isolated install (`pipx`, `uv
  tool`), and `mcp-serve` prints a notice on stderr when it starts beside an
  attune-ai whose MCP requirement this install does not meet.

## 0.3.0

Spec support is Harness's own, alpha. The plan reader, the state reader and
writer, the path validator, the command workspace host and the Spec adapter
are carried from Attune AI and adapted, and `plan --accept` runs with the
`review` extra and no Attune AI installed. The two modules that plugged
Harness into Attune AI's plugin registry and MCP server are removed;
`attune-harness mcp-serve` serves repository evidence over MCP. Interfaces
may still change before 1.0; the README's qualification table says what is
and is not covered.

- Changed: `plan --accept` no longer needs Attune AI. The bridge hosts the
  decision with Harness's own `command_workspace` and `spec_workspace`, the
  fourth and last step of Task 3 of the spec authority, so the runtime import
  check's known list is down to `memory_context.py`. What acceptance needs is
  the `review` extra, which supplies the forms package that renders the
  decision; without it the command reports the install hint. Two events, a
  render and an accept, are now written beside the task's `decision.json` in
  `workspace-events.jsonl`; they never carry the action nonce, and a sink
  that fails never blocks the decision. The task gate is exercised in CI with
  Attune AI blocked: two processes against one task directory end with one
  acceptance, and every wired action is refused without its nonce, on a
  drifted view, when replayed, and without confirmation where the view
  requires it. The connected journey's Spec control runs in CI for the first
  time for the same reason.
- Added: `attune_harness.spec_workspace`, the Spec adapter that gives each
  stage, action and event of a spec its meaning: `SpecWorkspaceAdapter`,
  `SpecWorkspaceState` and the receipt types, carried from Attune AI as the
  third step of Task 3 of the spec authority. Every import is now Harness's
  own, including the test-evidence check by relative import, which ends the
  one place the two products imported each other. The forms package loads on
  first use, so importing the module needs nothing installed. One behaviour
  differs: a resume refuses a plan whose state comment Harness's reader could
  not use, where the original's parser read it and a later check failed;
  without the refusal the plan would restart from zero. Comments the reader
  refuses itself, such as one without a `schema_version`, are refused with
  the reader's own words, as before. Nothing in Harness calls it yet; the
  bridge switches to it in the next step.
- Added: `attune_harness.command_workspace`, the host that turns an adapter's
  state into one rendered, one-shot decision: `CommandWorkspaceHost`, the
  adapter protocol, the projection, transition, record and render types, and
  `jsonl_event_writer`. Carried from Attune AI as the first step of Task 3 of
  the spec authority. Three things differ. Its two events, a render and an
  accept, go to a sink the caller names instead of Attune AI's telemetry file,
  and never carry the action nonce. A workspace that reaches a terminal state
  is evicted, with its id remembered so a replay is still refused, so a
  long-lived host no longer grows without bound. The forms package loads on
  first use at the pinned version, so importing the module needs nothing
  installed. Nothing in Harness calls it yet.
- Added: `attune_harness.spec_intake`, the four names the Spec workspace
  takes from Attune AI's spec intake: `OTHER`, `existing_spec_slugs`,
  `area_candidates` and `compose_spec_contract`, carried as the second step
  of Task 3 of the spec authority. The intake form, its provider
  registration and the line that wrote into a global registry at import
  time stay behind. `area_candidates` now looks at every package under
  `src/`, not only `src/attune/`. Nothing in Harness calls it yet.
- Changed: importing a legacy plan no longer needs Attune AI. `spec_bridge`
  parses the plan's task blocks with Harness's own `spec_tasks` reader, so the
  read path is exercised in CI, where Attune AI is not installed. Output is
  identical on every existing plan; on malformed input the new reader is
  stricter and decodes entities, where the old one was regex-only. The file is
  read once, and a task block that is not well-formed XML is refused with what
  to do, where before the parser's own error escaped. Accepting a plan still
  needs Attune AI's Spec runtime until Task 3.
- Added: `attune_harness.spec_state`, the reader and writer for the execution
  state a plan file carries in its trailing `<!-- spec-state: ... -->` comment:
  `SpecState`, `load_state`, `save_state`, `clear_state` and
  `find_resumable_plans`, carried from Attune AI as the third step of making
  spec support part of Harness. Three things differ from the original. A
  `schema_version` other than 1 or 2 is refused with what to do next, where
  the original loaded any version. The plans directory is an argument with no
  default. And the comment must be the single trailing one, which is what the
  Spec bridge already requires, so the writer never produces a file the reader
  refuses; the writer also refuses a result over the 65,536-byte plan limit
  rather than writing one the reader would refuse. Plans found by
  `find_resumable_plans` come back in file name order. Nothing in Harness
  calls it yet.
- Added: `attune_harness.spec_tasks`, the reader for the `<task>` blocks a plan
  file is written in: `DecomposedTask`, `parse_tasks` and `read_spec`, carried
  from Attune AI as the second step of making spec support part of Harness. It
  uses the standard library XML parser and adds no dependency: only the
  `<task>` region of a file is parsed, never the file, so an entity declaration
  can never reach the parser, and the hostile cases in its tests show nothing
  expands. Output is identical to Attune AI's reader for every existing plan.
  Nothing in Harness calls it yet.
- Added: `attune_harness.paths.validate_file_path`, carried from Attune AI's
  path validation as the first step of making spec support part of Harness. It
  resolves a path and refuses one that leaves an allowed directory or lands in
  a system directory. On Windows it compares whole path components from the
  drive's root, where the original matched substrings and so refused legitimate
  paths such as `C:\repo\etc\plans\x.md`. Nothing in Harness calls it yet.
- Changed: an input over its size limit is refused with a fuller message. It
  now gives the file's actual size beside the limit and says the file was
  refused whole, because Harness never shortens an input to fit. The error is
  still a `ValueError`, so the `error.type` in the CLI's JSON output is
  unchanged. For an imported plan, the message adds what to do: split it into
  smaller plan files and import each one as its own task. That check now runs
  before Attune AI is loaded, so it is reported either way. The 65,536-byte
  limit for plans is unchanged.
- Removed: `attune_harness.attune_bridge` and `attune_harness.memory_bridge`, the
  two modules that plugged Harness into Attune AI's plugin registry and MCP
  server. Harness is replacing Attune AI and no longer plugs into it; two other
  modules still import it and are being reworked. Nothing else in the package
  used the removed modules. For repository evidence over MCP, use
  `attune-harness mcp-serve`, which serves the same retrieval session. The
  `memory` command is unchanged; memory had no other MCP surface, and one served
  by Harness itself is not written yet.

## 0.2.0

Adds an experimental Windows effects backend, alpha. `fix` and the work runtime
now run on Windows instead of refusing. This is new code passing its own native
tests, not a qualified platform: read the limits before using it on a checkout
you care about.

- Added: a Windows file-effects backend (`windows-existing-utf8-v1` and
  `windows-feature-effects-v1` profiles). It is used only on a Windows host; off
  Windows the module is inert and reports the feature as unavailable. It works
  through retained handles and requires a fixed local NTFS drive-letter volume,
  so network, removable and non-NTFS volumes are refused. Reparse points, files
  with more than one hard link, alternate data streams and path aliases are
  refused before writing. Files are limited to 64 KiB and the checkout to 1,000
  entries and 16 MiB.
- Added: explicit probe environments on Windows. `process.invoke()` passed an
  `environment` only on POSIX and raised `NotImplementedError` on Windows. It
  now reaches the supervised child, and keys that collide ignoring case are
  rejected.
- Tested: the backend's native tests pass in CI on windows-2025 with Python 3.10
  and 3.12 and on windows-2022 with Python 3.12. They cover replacing existing
  files, observing a lost acknowledgement, retrying only when the original bytes
  remain, creating a directory and a file, and an accepted `fix` running a
  failing then passing probe.
- Not qualified: deletion and renames as effects, files with their own ACL or
  nonstandard attributes, process-crash recovery, concurrent writers, power-loss
  durability, and any run against a real project. The
  [design note](docs/design-windows-effect-backend.md) lists the rest. POSIX
  behavior, profiles and saved records are unchanged.
- Fixed: the README's link to the September 18 native comparison results
  returned 404, on PyPI and on GitHub. The document and the receipts it cites
  are now in the repository.
- Changed: a clean checkout can run the test suite. The receipt fixtures the
  tests read are now tracked; tests that need Llama-derived files, which are not
  redistributed, skip with a reason.

## 0.1.0

First PyPI release, alpha. The 0.1.0rc1 runtime plus one fix, with the final
version, a README written for the PyPI page, and per-command usage moved to
docs/cli-guide.md. Qualified on Ubuntu, macOS and Windows with Python 3.10 and
3.12. What is and is not qualified is listed in the README.

- Fixed: on Windows, saving a run record failed with `PersistenceError` whenever
  another process (`status`, an indexer, antivirus) briefly had `record.json`
  open, which stopped all further dispatch in the session. The save now retries
  the replace for up to two seconds before failing closed as before. A record
  held open for longer than that still fails the run.

## 0.1.0rc1

Provisional TestPyPI publishing rehearsal using the qualified release-gap
runtime snapshot. This checks package distribution, clean installation and CLI
behavior. Windows feature-effect support and final native release journeys
remain under qualification; this is not the production release.
