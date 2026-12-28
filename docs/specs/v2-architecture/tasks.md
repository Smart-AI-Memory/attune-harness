# Attune Harness v2.0 migration tasks

This checklist orders the strangler-fig migration from `v1.10.0` to `v2.0.0`
into **11 pull requests grouped into 3 standalone value milestones** on `main`
(mitigating `W3` marathon fatigue). Each milestone ends at a clean stopping
boundary with immediate engineering payoff, and every pull request keeps the
full test suite and installed-wheel qualification passing across Linux, macOS,
and Windows Server. See [README.md](README.md) for approved decisions and
[design.md](design.md) for layer contracts and `W1`–`W5` mitigations.

## Prerequisite observation: 1-week Redis-free local memory trial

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

## Milestone 1 — Clean & self-dogfoodable (`v1.11`–`v1.12` · 4 PRs)

*Value checkpoint: captures ~80% of daily engineering wins—fixes P0 bugs, drops
dead code and unfinished hydration groundwork, breaks the 47-module cycle, and
unblocks **`fix`**/**`build`** dogfooding on `attune-harness` itself.*

- **M1.1 — P0 fixes, dead-code removal, 1.11.0 deprecation, and CI ratchets:**
  - Guard `os.killpg` against `ProcessLookupError`/`PermissionError` in
    [`src/attune_harness/plan_oauth.py`](../../../src/attune_harness/plan_oauth.py#L61-L64)
    (or route worker execution through `process.invoke`).
  - Enforce `self._lease_token is not None` inside
    [`RunStore.save()`](../../../src/attune_harness/review_store.py#L124-L153)
    and stop `finally` cleanup blocks and
    [`RetrievalSession.dispatch()`](../../../src/attune_harness/mcp_server.py#L157-L165)
    from masking root `PersistenceError` details.
  - Move `boundary()` and `authenticated()` before mode checks in
    [`Handler.do_POST()`](../../../src/attune_harness/gui.py#L266-L276), and
    add explicit `anyio.CancelScope(shield=True)` in
    [`src/attune_harness/mcp_server.py`](../../../src/attune_harness/mcp_server.py#L218-L220).
  - Delete unreachable
    [`src/attune_harness/gui_build.py`](../../../src/attune_harness/gui_build.py)
    and `_development_profile()` from
    [`src/attune_harness/gui.py`](../../../src/attune_harness/gui.py#L64-L67),
    and execute the scheduled `1.11.0` removal of legacy full parent environment
    inheritance (`docs/deprecations.json`).
  - Add `tests/test_architecture_layers.py` pinning current SCC size (`47`),
    deferred imports (`484`), and raw `Popen` calls as non-increasing ceilings,
    and expand Ruff in [`pyproject.toml`](../../../pyproject.toml#L77-L78) to
    include `F401`, `F841`, `B`, and `SIM` across `src/` and `scripts/`.
- **M1.2 — Salvage `core/secrets.py` and drop unfinished hydration groundwork:**
  - Move the secrets-only scanner, span-scoped placeholder exemptions, and
    cycle-safe nested walker from
    [`src/attune_harness/memory_hydration_secrets.py`](../../../src/attune_harness/memory_hydration_secrets.py)
    into `src/attune_harness/core/secrets.py` and wire into local memory
    controls (keeping PII opt-in).
  - Remove the unfinished `memory_hydration_*.py` groundwork (~1,400 LOC) while
    retaining read-only
    [`src/attune_harness/memory_redis.py`](../../../src/attune_harness/memory_redis.py)
    through the 1-week trial.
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
- **M1.4 — Ship `services/effects/` and Effects v2 (`W2`):**
  - Unify POSIX and Windows manifest validation behind `WorkspaceBackend`.
  - Implement Git-aware `effects-v2` (control-plane hash + working-tree diff +
    `.gitignore` Python/test-config guard + `PYTHONSAFEPATH=1` + module-origin
    verification) and linked Git worktree support.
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
  - Add the path-filtered secondary CI job building and verifying both wheels'
    `RECORD` hashes without polluting core's base `qualify_platform.py` lane.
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
    `requirements-redis.lock`), and v1 flat re-export shims.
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
  - Archive retired historical Windows probe workflows under
    `experiments/archive/workflows/` with superseding index notes, move dated
    historical docs into `docs/archive/`, and prune stale remote branches after
    explicit approval.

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
