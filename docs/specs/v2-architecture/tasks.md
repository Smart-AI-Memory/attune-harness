# Attune Harness v2.0 migration tasks

This checklist orders the strangler-fig migration from `v1.10.0` to `v2.0.0`
into **3 standalone value milestones** on `main` (mitigating `W3` marathon
fatigue) gated behind the `v1.10.1` evidence-trust baseline. Each milestone
ends at a clean stopping boundary with immediate engineering payoff, and every
pull request keeps the full test suite and installed-wheel qualification
passing across Linux, macOS, and Windows Server. See [README.md](README.md) for
approved decisions and `trustworthy-evidence` reconciliation, and
[design.md](design.md) for layer contracts and `W1`–`W5` mitigations.

## Prerequisite gate 1: `v1.10.1` evidence-trust baseline (PRs #545 and #544)

Finish establishing trust in `v1.10` evidence before relocating modules in
`M1.2+`:

1. **PR #545 (`trustworthy-evidence` `T1`):** Re-measure captured runs in
   **`improve show`**, propagate unreadable-directory scan errors via `os.walk`
   (`onerror`), and refuse dangling symlinks at recorded deletions in
   `test_scope.check_copy()` and `improvement._unlisted()`.
2. **PR #544:** Block pytest passes that imported the wrong copy of a changed
   module, including non-main-thread (`ThreadPoolExecutor`) imports, caught
   import exceptions evicted from `sys.modules`, and original checkout paths
   added at startup by an editable install or temporarily at import time.
   Check both fresh results and saved evidence.
3. **Evaluate a narrow `v1.10.1` maintenance release** from `main` carrying
   these evidence-integrity repairs (without dead-code churn or module moves).

## Prerequisite gate 2: 1-week Redis-free local memory trial

Run local file-backed **`memory serve`** across daily Claude Code and Codex
sessions for one week (target review date: **January 4, 2027**) before removing
read-only Redis support in Milestone 3. Record three concrete checks:

1. **Hook latency:** Session-start **`memory serve`** completes within ~200 ms
   on real local memory roots.
2. **Recall sufficiency:** Curated descriptions plus explicit **`memory recall`**
   and **`memory resolve`** cover daily retrieval needs without Redis graph-edge
   traversal (`recall_related`).
3. **Writer independence:** Local writes (**`memory saved`** and Markdown/JSONL
   files) stay clean without invoking `hydrate.py`.

## Milestone 1 — Clean, trustworthy & self-dogfoodable (`v1.11`–`v1.12`)

*Value checkpoint: captures ~80% of daily engineering wins—locks in P0
lease/persistence/auth fixes and CI ratchets, closes `trustworthy-evidence`
`T2`–`T4`, drops dead code and unfinished hydration groundwork, breaks the
47-module cycle, and unblocks **`fix`**/**`build`** dogfooding on
`attune-harness` itself.*

- **M1.1 — P0 fixes, dead `gui_build` removal, and CI ratchets (Draft PR #547):**
  - Guard `os.killpg` against `ProcessLookupError`/`PermissionError` in
    [`src/attune_harness/plan_oauth.py`](../../../src/attune_harness/plan_oauth.py#L61-L64).
  - Enforce `self._lease_token is not None` inside
    [`RunStore.save()`](../../../src/attune_harness/review_store.py#L124-L153)
    (and acquire `store.lease()` in `StageJournal._save()`), and stop `finally`
    cleanup blocks and
    [`RetrievalSession.dispatch()`](../../../src/attune_harness/mcp_server.py#L157-L165)
    from masking root `PersistenceError` details.
  - Move `boundary()` and `authenticated()` before mode checks in
    [`Handler.do_POST()`](../../../src/attune_harness/gui.py#L266-L276), and
    add explicit `anyio.CancelScope(shield=True)` in
    [`src/attune_harness/mcp_server.py`](../../../src/attune_harness/mcp_server.py#L218-L220).
  - Delete unreachable
    `src/attune_harness/gui_build.py`
    and its `/build/` routes (retaining `_development_profile()` until
    `/snapshot` tests migrate; deferring the scheduled `1.11.0` removal of
    legacy full parent environment inheritance until version opens `1.11.0`).
  - Add `tests/test_architecture_layers.py` pinning current SCC size (`47`),
    deferred imports (`484`), and raw `Popen` calls as non-increasing ceilings,
    and expand Ruff in [`pyproject.toml`](../../../pyproject.toml#L77-L78) to
    include `F401` and `F841` (`B` and `SIM` follow once existing findings are
    cleaned in `M1.2`–`M1.3`).
- **M1.1b (`trustworthy-evidence` `T2`) — `improve` refusal tests and golden envelopes:**
  - Zero-`src/` verification PR adding mutation-verified coverage for all 23
    refusals in `tests/test_improvement.py` plus golden-envelope scenarios for
    `improve propose`, `assess`, `show`, and `decide` in
    `tests/test_golden_envelopes.py` and `docs/envelopes.md`.
- **M1.1c (`trustworthy-evidence` `T3`) — Archive finished saved-store experiment out of CI:**
  - Move the finished Windows saved-store experiment (9 workflows, 13 test
    files, 10 fixtures) to `experiments/platform/saved_store_t2/` with a
    superseding `README.md` so dependency and lockfile updates no longer break
    completed proof harnesses (confirm branch protection rules before merge).
- **M1.2 — Salvage `core/secrets.py`, drop unfinished hydration groundwork, and execute `T4` + `1.11.0` deprecation:**
  - Move the secrets-only scanner, span-scoped placeholder exemptions, and
    cycle-safe nested walker from
    [`src/attune_harness/memory_hydration_secrets.py`](../../../src/attune_harness/memory_hydration_secrets.py)
    into `src/attune_harness/core/secrets.py` and wire into local memory
    controls (keeping PII opt-in).
  - Remove the unfinished `memory_hydration_*.py` groundwork (~1,400 LOC) while
    retaining read-only
    [`src/attune_harness/memory_redis.py`](../../../src/attune_harness/memory_redis.py)
    through the 1-week trial.
  - Execute `trustworthy-evidence` `T4` (aligned with **D4**): remove the
    unreachable Ollama reviewer (`ollama.py`, `ollama_review.py`,
    `llama_tokens.py`, `passage_review.py`), `tiktoken`, and
    `requirements-tokens.lock` (updating the plugin probe sample dependency to
    `cryptography`, and keeping `grounded_review.py` helpers intact).
  - Execute the scheduled `1.11.0` removal of legacy full parent environment
    inheritance (`docs/deprecations.json`) once `pyproject.toml` advances to
    `1.11.0.dev0`.
- **M1.3 — Extract `core/` and `kernel/`, break the 47-module SCC:**
  - Move pure primitives and typed core models into `core/`, and move
    `RunStore`, `RecoveryCursor`, `process.invoke`, `command_environment`, and
    `windows.py` into `kernel/`.
  - Apply `W1` shim rules: `sys.modules` aliasing for 1:1 moves (`process.py`,
    `windows.py`), same-PR monkeypatch updates for split modules (`features.py`,
    `review_store.py`), and explicit keyword defaults instead of mutable module
    globals.
  - Replace `TaskExecutionStore`, `PlanningStore`, `BuildStore`, and
    `EffectStore` with generic `ProjectionStore`; inject registry validation
    hooks; untangle `memory_serving.py` from `memory_redis.py` constants.
  - **Exit gate:** Largest SCC drops from `47` → `<= 5`; deferred imports drop
    by `> 75%`; strict type-checking passes on `core/` and `kernel/`.
- **M1.4 — Ship `services/effects/` and Effects v2 (`W2` + #544 isolation lessons):**
  - Unify POSIX and Windows manifest validation behind `WorkspaceBackend`.
  - Implement Git-aware `effects-v2` (control-plane hash + working-tree diff +
    `.gitignore` Python/test-config guard + `PYTHONSAFEPATH=1` + fail-closed
    module-origin verification) and linked Git worktree support.
  - **Exit gate:** **`fix`** and **`build`** dogfood cleanly on a linked
    worktree of `attune-harness` itself (~30 MiB).

## Milestone 2 — Clean seams, plugin extraction & local MCP memory (`v1.13`–`v1.14` · 4 PRs)

*Value checkpoint: zero import cycles across the entire package, `plan-oauth`
and `cryptography`/`certifi` cleanly out of core, and local `stdio` MCP memory
live.*

- **M2.1 — Host-normalized patches and unified `services/transports/`:**
  - Add structured hunk/patch worker replies in `services/effects/patches.py`
    alongside whole-file mode.
  - Unify transports under one `Transport` protocol, deduplicate OpenAI
    Responses parsing, route all worker subprocesses through `kernel/process.py`
    (zero raw `Popen` outside kernel), and define `TransportProvider` /
    `FundingProvider` entry-point hooks.
- **M2.2 — Extract `packages/attune-harness-plan-oauth/` (`W4`):**
  - Move all nine `plan_*.py` modules and `Authlib`/`joserfc`/`cryptography`/
    `certifi` into the independent in-repo package with entry points; remove
    every `if adapter == 'openai-plan':` branch from core.
  - Run the [plugin checks](design.md#4-unified-transports-and-in-repo-plan-oauth-packaging-mitigating-w4)
    against the actual Milestone 2 core wheel. Verify that a transport-only
    change selects the job and that the core check runs independently.
- **M2.3 — Consolidate `services/views/`, `MemoryIndex` seam, and `workflows/`:**
  - Consolidate status and evidence rendering into one `ViewModel` shared by CLI
    and GUI, and introduce the 1-method `MemoryIndex` seam (file-scan default).
  - Organize `workflows/work/`, `workflows/review/`, `workflows/spec/`, and
    `workflows/memory/` over a shared `WorkflowRegistry`.
  - **Exit gate:** Lower the CI ratchet to **0 import cycles (`SCC = 0`)**.
- **M2.4 — Unified `surfaces/mcp/` with local `stdio` `--memory` and v1.x deprecations:**
  - Merge retrieval and Spec workspace MCP servers and add the local `--memory`
    profile; derive `Server(version=...)` from package metadata; document
    private Git sync for cross-machine portability.
  - Publish one-minor deprecation notices in `docs/deprecations.json` for legacy
    `*-review` verbs, **`review-form`**, `a2a.py`, `memory_native.py`, Redis
    memory (conditional on the 1-week trial), and renamed v2.0 verbs.

## Milestone 3 — Lean `v2.0.0` cut & repository hygiene (`v2.0.0` · 3 PRs)

*Entry gate: 1-week Redis-free local trial reviewed and signed off.*

- **M3.1 — Remove retired v1 verticals and flat shims:**
  - Drop `a2a.py`, `memory_native.py` (`native-memory-offline.yml`), Redis
    memory (`memory_redis.py`, `memory_saved_index.py`, Redis scratch,
    `requirements-redis.lock`), `_development_profile()`, and v1 flat re-export
    shims.
- **M3.2 — Activate v2.0 CLI, relax runtime pins, and enforce zero-stale-verb gate (`W5`):**
  - Activate the consolidated v2.0 CLI surface (`consult` with thin
    **`roundtable`** alias, `reconcile`, `cancel`, `transfer`, `mcp`, `ops`) and
    refresh compatibility fixtures.
  - Update `help/`, `training/reporting/`, `.agents/skills/`, `plugin/`, and
    `README.md` in lockstep, guarded by an automated zero-stale-verb check.
  - Relax runtime pins in [`pyproject.toml`](../../../pyproject.toml) to
    compatible ranges while retaining exact lockfiles for CI qualification.
- **M3.3 — Single canonical plugin manifest and repository hygiene:**
  - Generate `.claude-plugin/` and Codex manifests from one canonical `plugin/`
    source (deleting duplicate `plugins/`).
  - Archive any remaining retired historical docs into `docs/archive/` with
    superseding index notes, and prune stale remote branches after explicit
    approval.

## Post-v2.0 evidence-gated follow-ups

- **Option C1 (Optional SQLite FTS5 index):** Implement a rebuildable local
  `.gitignore`d SQLite FTS5 index behind `services/memory_index.py` only if
  measured local scan latency or BM25 ranking warrants it; keep Markdown and
  JSON authoritative.
- **`plan-oauth` unpin and S6 live qualification:** In
  `packages/attune-harness-plan-oauth/`, relax `3.12.2` to `>=3.12,<3.13` and
  run separately authorized S6 live account/model qualification.
- **Browser companion M2 execution (optional):** Re-evaluate after Milestone 2's
  `ViewModel` and `ExecutionKernel` land.
