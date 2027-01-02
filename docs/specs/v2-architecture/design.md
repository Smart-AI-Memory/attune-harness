# Attune Harness v2.0 architecture design

This document defines the five-layer target package structure, service seams,
risk mitigations (`W1`–`W5`), CLI consolidation map, and mechanical CI fitness
tests for the v2.0 redesign. See [README.md](README.md) for the approved
decision record and [tasks.md](tasks.md) for the migration sequence
across three milestones.

## Five-layer acyclic topology

Every module belongs to one of five layers. Dependencies flow strictly downward;
no lower layer may import a higher layer, and no two modules may form an import
cycle.

```text
src/attune_harness/
  __init__.py                 # Unchanged 7-symbol public Python API
  core/                       # Layer 1: pure stdlib primitives
    contracts.py              # canonical, digest, parse_json, fields, versioned, bounded_text
    models.py                 # TypedDict / dataclass models for persisted records and events
    io.py                     # read_text, output_path, write_report, replace_file, symlink guards
    secrets.py                # Secrets-only scanner, span placeholders, cycle-safe walker
    errors.py                 # FeatureUnavailable, PersistenceError, UnresolvedOperation, ProcessShutdownError
    features.py               # require_feature, report envelope, deprecation helpers
  kernel/                     # Layer 2: workflow-agnostic execution engine
    store.py                  # RunStore (mandatory active lease), ProjectionStore, read_record
    journal.py                # RecoveryCursor, stable_id, capture_runtime_origin, validate_events
    process.py                # Single POSIX killpg / Win32 Job Object subprocess supervisor
    environment.py            # command-env-v1 policy and secret redaction
    windows.py                # Lazy Win32 Job Object and non-following lock-file primitives
  services/                   # Layer 3: reusable domain services and plugin seams
    effects/                  # WorkspaceBackend (POSIX + Win32), Git-aware effects-v2, patches
    transports/               # Transport & FundingProvider protocols, CLI/API workers, registry
    plugins/                  # GPG detached-signature verification, ZIP/import-closure runner
    views/                    # Unified Status/Evidence ViewModel -> JSON, Markdown, HTML
    memory_index.py           # MemoryIndex protocol (file scan default; optional SQLite FTS5 seam)
  workflows/                  # Layer 4: independent vertical workflow profiles
    work/                     # plan, build, fix, test, improve
    review/                   # evidence review, grounded text/source helpers, consult
    spec/                     # Spec workspace, intake, tasks, state, presenter, handoff
    memory/                   # local reader, saved, saved_windows, scratch (file-only), serving
  surfaces/                   # Layer 5: thin host interfaces
    cli/                      # entry, help, v2 verbs (+ v1 shims during 1.x)
    mcp/                      # unified stdio server: workspace, retrieval, and memory profiles
    gui/                      # loopback companion server (forms and inspection only)

packages/
  attune-harness-plan-oauth/  # Independent in-repo optional entry-point plugin for openai-plan
```

### Layer import rules

| Layer | Permitted imports | Prohibited imports |
| --- | --- | --- |
| **L1 `core/`** | Python standard library only | Any higher layer, third-party packages, subprocess/network I/O |
| **L2 `kernel/`** | `core/`, stdlib, lazy OS primitives | `services/`, `workflows/`, `surfaces/`, domain record profiles |
| **L3 `services/`** | `kernel/`, `core/`, optional extras | `workflows/`, `surfaces/`, concrete workflow store subclasses |
| **L4 `workflows/`** | `services/`, `kernel/`, `core/` | Direct imports between sibling workflows (link via typed receipt references) |
| **L5 `surfaces/`** | `workflows/`, `services/views/`, `kernel/`, `core/` | Direct persistence mutations or business rules inside CLI, MCP, or HTTP handlers |

## Key structural changes and risk mitigations

### 1. Safe shim migration rules (mitigating `W1`: 127 test `monkeypatch` sites)

Static inspection found 127 `monkeypatch.setattr` / `patch()` sites in `tests/`
mutating attributes on `features`, `process`, `review_store`, `recovery`, and
`command_environment`. Naive re-export shims split module `__dict__` state and
break those patches silently. Milestone 1 therefore enforces three rules:

1. **1:1 file relocations use `sys.modules` aliasing:** For modules moved whole
   (`process.py` → `kernel/process.py`, `windows.py` → `kernel/windows.py`), the
   v1 shim binds `sys.modules[__name__] = target_module` so old and new paths
   point to the exact same module object.
2. **Split modules update test patch targets in the same PR:** When splitting
   `features.py` (`core/io.py` + `core/features.py`) or `review_store.py`
   (`kernel/store.py`), update affected monkeypatch targets in that PR rather
   than duplicating mutable module globals.
3. **Eliminate mutable globals as primary test seams:** New `core/` and
   `kernel/` functions accept explicit optional parameters (e.g.,
   `retry_seconds`, `retry_refused`, `clock`) matching
   [`replace_file`](../../../src/attune_harness/features.py#L205).

### 2. Unified store projections and mandatory lease checks

Replace the four near-identical wrapper classes
([`TaskExecutionStore`](../../../src/attune_harness/task_policies.py#L57-L69),
[`PlanningStore`](../../../src/attune_harness/work_runtime.py#L587-L600),
[`EffectStore`](../../../src/attune_harness/work_runtime.py#L122-L130), and
[`BuildStore`](../../../src/attune_harness/work_build.py#L701-L709)) with one
generic `kernel.store.ProjectionStore(base_store, field, budget_key)`. Enforce
`self._lease_token is not None` inside `RunStore.save()` so unlocked writes fail
closed, and ensure cleanup handlers in `finally` blocks never mask root
`PersistenceError` diagnostics.

### 3. Effects v2: Git-aware verification, linked worktrees, and fail-closed import isolation (mitigating `W2` and #544 lessons)

Current [`src/attune_harness/repair.py`](../../../src/attune_harness/repair.py#L91-L118)
and [`src/attune_harness/effect_limits.py`](../../../src/attune_harness/effect_limits.py#L1-L3)
hash every entry in a checkout—including `.git/objects` and `.git/pack`—up to
16 MiB and 2,048 entries, blocking self-dogfooding (~30 MiB) and linked Git
worktrees. However, relying only on `git status` with `--exclude-standard` would
leave a blind spot for `.gitignore`d Python or test-configuration files.

PR #544 (`_pytest_imports.py`) also demonstrated a structural limit of
in-process import-hook heuristics: trying to prove negative import-origin
properties inside a shared Python process requires chasing an unbounded set of
frame-stack and cache edge cases (wildcard imports, relative `__import__`,
`ThreadPoolExecutor` workers dropping caller frames, `functools.partial` /
`lru_cache` fixtures, failed imports evicted from `sys.modules`, and temporary
`sys.path` mutations).

`services/effects/` therefore implements a three-layer `effects-v2` model behind
a unified POSIX + Windows `WorkspaceBackend` protocol, combining structural
isolation with fail-closed origin rules:

1. **Git control-plane hash:** Hash `.git/HEAD`, `index`, `config`,
   `packed-refs`, `refs/**`, and `hooks/**` (for linked worktrees, validate the
   `.git` file's `gitdir:` target and hash both worktree and common control
   files), skipping only immutable `objects/pack/*` and loose
   `objects/[0-9a-f]{2}/*`.
2. **Working-tree diff and OS-native handle verification:** Verify
   `git ls-files --stage -z` and
   `git status --porcelain=v2 -z --untracked-files=all`, plus non-following
   `dir_fd` / `CreateFileW` SHA-256 checks on every `allowed` and `protected`
   file before and after every write and probe (including refusing dangling
   symlinks at recorded deletions and propagating unreadable-directory errors,
   preserving PR #545's invariants).
3. **Ignored executable/config guard and fail-closed import isolation:**
   Snapshot paths and SHA-256 hashes of any `.gitignore`d Python or
   test-configuration files (`*.py`, `*.pth`, `conftest.py`, `pytest.ini`,
   `pyproject.toml`, `setup.cfg`) outside explicit virtualenvs (`.venv/`), and
   run probes with `PYTHONSAFEPATH=1` (`-P`) and process-level path isolation
   paired with fail-closed module-origin checks (unattributable caller frames,
   non-main threads, failed-import evictions, and dynamic original-checkout
   roots block pass claims rather than exempting `startup_only`).

Alongside whole-file JSON replies, `services/effects/patches.py` adds
host-normalized hunk/patch replies keyed by host-assigned file identifiers so
models never need to echo 64-character SHA-256 preimages.

### 4. Unified transports and in-repo `plan-oauth` packaging (mitigating `W4`)

Define `Transport`, `TransportProvider`, and `FundingProvider` protocols in
`services/transports/`:

- Deduplicate OpenAI Responses API parsing and redaction currently repeated
  across [`src/attune_harness/openai_exchange.py`](../../../src/attune_harness/openai_exchange.py#L99-L128)
  and [`src/attune_harness/plan_exchange.py`](../../../src/attune_harness/plan_exchange.py#L97-L117).
- Route all subprocess workers—including OAuth and Keychain helpers—through
  `kernel/process.py`, eliminating raw `subprocess.Popen` and the unguarded
  `os.killpg` path in [`src/attune_harness/plan_oauth.py`](../../../src/attune_harness/plan_oauth.py#L48-L65).
- Package `packages/attune-harness-plan-oauth/` as a standard independent Python
  distribution with its own `pyproject.toml`
  (`dependencies = ["attune-harness>=1.13.0.dev0,<2.0", "Authlib==1.9.3", "joserfc==1.8.0", "cryptography==50.0.2", "certifi==2026.10.23"]`)
  declaring `project.entry-points."attune_harness.transports"` and
  `project.entry-points."attune_harness.funding"`.
  Use this range for the transitional Milestone 2 plugin. The lower bound
  admits the first 1.13 development wheel with the M2.1 entry points. For
  development and release candidate builds of the v2 plugin, use
  `attune-harness>=2.0.0.dev0,<3.0`. Qualify the final v2 wheel pair again
  with `attune-harness>=2.0,<3.0` before release.
- **Qualify the plugin separately.** Keep the
  [core wheel check](../../../scripts/qualify_platform.py#L27-L50)
  independent of the plugin. Select the plugin job for changes under
  `packages/attune-harness-plan-oauth/**` or
  `src/attune_harness/services/transports/**`, or to the core
  `pyproject.toml`. Test the filter with a change to
  `src/attune_harness/services/transports/registry.py` alone.
  Build both wheels from the same revision. In a fresh environment, install
  both by file path in one resolver run with the locked dependencies.
  Run `python -m pip check`, check both installed versions against the wheel
  metadata, verify both `RECORD` files and run the offline plugin tests.
  Reject a missing entry point, an incompatible pair or a substituted core.

### 5. Local-first memory, shared secret scanning, and `stdio` MCP

- **`core/secrets.py`:** Salvage the three upgrades from
  [`src/attune_harness/memory_hydration_secrets.py`](../../../src/attune_harness/memory_hydration_secrets.py)
  (secrets-only blocking, span-scoped placeholder exemptions, and iterative
  cycle-safe nested traversal) into Layer 1 so memory writes, saved receipts,
  and status exports share one hardened gate. Keep PII detection in
  `workflows/memory/controls.py` as an opt-in tier policy.
- **Unified `stdio` MCP server (`surfaces/mcp/`):** Combine retrieval and Spec
  workspace profiles with a new local `--memory` profile (`memory.recall`,
  `memory.save`, `memory.scratch`). Keep Harness strictly local `stdio` with no
  remote HTTP auth server; use private Git repositories for cross-machine and
  cloud-VM synchronization.
- **`MemoryIndex` seam (`services/memory_index.py`):** Default to direct local
  file scanning during Milestones 1–2. If the 1-week Redis-free trial or later
  usage shows scan latency above 200 ms or BM25 ranking needs, plug in a
  rebuildable, `.gitignore`d local SQLite FTS5 index (Option C1) while keeping
  Markdown and JSON authoritative.

### 6. Consolidated v2.0 CLI surface and rename guard (mitigating `W5`)

Preserve all machine-readable JSON envelopes, exit codes, and recovery
capabilities while consolidating redundant verb families. Retain **`roundtable`**
as a thin CLI alias to **`consult`** `--mode roundtable` to preserve muscle
memory and minimize churn across skills and tutorials:

| Group | v2.0 commands | Consolidates or retires |
| --- | --- | --- |
| **Core workflows** | **`init`**, **`plan`**, **`build`**, **`fix`**, **`test`**, **`improve`**, **`review`**, **`consult`** (plus thin **`roundtable`** alias) | **`consult`** merges **`roundtable`** and **`source-review`** (`--mode`); retires **`review-form`** |
| **Unified lifecycle** | **`status`**, **`resume`**, **`reconcile`**, **`cancel`**, **`transfer`** | Works uniformly across all profiles; retires the 6 legacy `*-review` verbs and `-task` suffixes |
| **Platform tools** | **`spec`**, **`memory`**, **`mcp`** (`serve`, `inspect`), **`extension`**, **`verify`**, **`retrieve`** | Merges **`mcp-serve`** and **`mcp-inspect`**; optional plugins register **`index`** (Voyage) and **`funding`** (`plan-oauth`) |
| **Operational utilities** | **`ops`** (`github-checks`, `triage-check`, `repair-economics`) | Groups niche JSON utilities off the top-level command list |

In Milestone 3 (`M3.2`), add an automated stale-verb check alongside
[`scripts/check_doc_links.py`](../../../scripts/check_doc_links.py) and
`scripts/check_reporting_course.py` that fails if any retired v1 verb appears in
`help/`, `training/`, `.agents/`, `plugin/`, or `README.md` (outside
`docs/archive/` and `CHANGELOG.md`).

## Mechanical CI fitness tests

Add `tests/test_architecture_layers.py` (target runtime under 2 seconds) to
enforce:

1. **Cycle and deferred-import ratchet:** Records current SCC size (`47`) and
   deferred internal import count (`484`) as strict upper bounds that lower at
   each milestone until reaching `0` cycles and `<50` lazy imports.
2. **Layer directionality:** Fails if any module in `core/`, `kernel/`,
   `services/`, or `workflows/` imports upward or violates sibling boundaries.
3. **Single process supervisor:** Fails if any module outside `kernel/process.py`
   (and an explicit read-only `git` allowlist) invokes `subprocess.Popen`,
   `subprocess.run`, or `os.killpg`.
4. **Expanded lint and progressive typing:** Expand Ruff in
   [`pyproject.toml`](../../../pyproject.toml#L77-L78) to include `F401`,
   `F841`, `B`, and `SIM`, and enforce strict static type-checking layer by
   layer starting with `core/` and `kernel/`.
