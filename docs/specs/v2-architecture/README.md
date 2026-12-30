# Attune Harness v2.0 target architecture and migration specification

**Status:** Draft specification recording Patrick Roebuck's approved architectural
decisions (`D1`–`D5`, `A`–`C`, and risk mitigations `W1`–`W5`) from the
December 27, 2026 architecture review against `main` (`1458216`, `v1.10.0`). This
specification defines target boundaries, risk mitigations, and ordered migration
milestones; it does not by itself authorize code changes, merges, workflow
dispatches, live paid calls, or package publication.

Use [design.md](design.md) for layer rules, Effects v2 safeguards, plugin
packaging seams, and CI fitness tests, and [tasks.md](tasks.md) for the
three implementation milestones. For independent evaluation of the
user-facing 2.0 experience, see
[Review Harness 2.0](../../harness-2.0-review.md).

## Purpose and preserved principles

Attune Harness's defining property is **host-owned authority and fail-closed
evidence**: models and plugins propose structured data; the host validates exact
schemas, journals side-effect boundaries with `fsync` before dispatch, never
implicitly retries unknown effects, and separates software qualification from
model-quality claims.

The v2.0 redesign preserves that execution philosophy and the 7-symbol Python
API in [`src/attune_harness/__init__.py`](../../../src/attune_harness/__init__.py)
(`Task`, `Output`, `Check`, `Status`, `Participant`, `Receipt`, `run`) while
removing structural drag accumulated during v1:

- **Flat coupling:** 135 modules in one flat package forming a 47-module import
  cycle held together by 484 function-local deferred imports.
- **Snapshot scalability ceiling:** Full `.git/` recursive hashing capped at
  16 MiB and 2,048 entries, preventing **`fix`** and **`build`** from running on
  `attune-harness` itself (~30 MiB) or on linked Git worktrees.
- **Surface and vertical sprawl:** 34 top-level CLI verbs, 66 nested
  subcommands, 300 options, exact `==` runtime dependency pins, unreachable
  `gui_build.py`, and half-finished or unqualified peripheral verticals.

## Approved decision record

| ID | Topic | Approved direction |
| --- | --- | --- |
| **D1** | **v2.0 compatibility boundary** | Keep v1 compatibility shims through Milestones 1–2, then make a clean **v2.0.0** break in Milestone 3 to consolidate the CLI surface and relax exact `==` runtime dependency pins in [`pyproject.toml`](../../../pyproject.toml) to compatible ranges while keeping exact `requirements-*.lock` files for CI qualification. |
| **D2.1** | **Local A2A (`a2a.py`)** | Archive and drop [`src/attune_harness/a2a.py`](../../../src/attune_harness/a2a.py) in v2.0 (zero internal callers). Rebuild on the Layer 3 `Transport` protocol only if a multi-host consumer emerges. |
| **D2.2** | **Anthropic native memory (`memory_native.py`)** | Drop [`src/attune_harness/memory_native.py`](../../../src/attune_harness/memory_native.py), the `memory-native` extra, and its separate Anthropic-SDK qualification split in v2.0. Any future model-proposed memory updates run over the unified Layer 3 `Transport`. |
| **D2.3** | **Plan OAuth (`plan_*.py`)** | Move all nine `plan_*.py` modules and their `Authlib`, `joserfc`, `cryptography`, and `certifi` dependencies into an in-repo optional entry-point package (`packages/attune-harness-plan-oauth/`) behind Layer 3 `TransportProvider` and `FundingProvider` hooks, qualified by a path-filtered secondary CI wheel job. Quarantine as-is during Milestone 2; relax the exact CPython `3.12.2` lock and run separately authorized S6 live qualification in a post-refactor slice. |
| **D3** | **Effects v2** | Replace full `.git/` recursive packfile hashing with a Git-aware control-plane, scoped working-tree, and ignored-executable/config verification profile (`effects-v2`) plus linked Git worktree support and module-origin checks so **`fix`** and **`build`** run cleanly on `attune-harness` itself and large repositories. Add host-normalized patch/hunk replies alongside whole-file mode. |
| **D4** | **Browser GUI & unreachable Ollama reviewer** | Remove the unreachable `src/attune_harness/gui_build.py` module in M1.1 ([PR #547](https://github.com/Smart-AI-Memory/attune-harness/pull/547)) and keep the local companion focused on forms and read-only inspection until the unified `ExecutionKernel` and `ViewModel` land. Align with `trustworthy-evidence` `T4` to remove the unreachable local Ollama reviewer (`ollama.py`, `ollama_review.py`, `llama_tokens.py`, `passage_review.py`), `tiktoken`, and `requirements-tokens.lock` while keeping `grounded_review.py` text/source helpers intact. |
| **D5** | **Memory, Redis, MCP, and SQLite** | 1. Remove unfinished `memory_hydration_*` writer groundwork after salvaging [`src/attune_harness/memory_hydration_secrets.py`](../../../src/attune_harness/memory_hydration_secrets.py)'s secrets-only mode, span-scoped placeholder exemptions, and cycle-safe nested walker into shared Layer 1 `core/secrets.py` (keeping PII scrubbing opt-in).<br>2. Run a 1-week Redis-free local trial of **`memory serve`** across daily sessions (measuring hook latency, recall sufficiency, and writer independence), then remove Redis memory (`memory_redis.py`, `memory_saved_index.py`, Redis scratch, and the `redis` extra) in v2.0.<br>3. Add a local `stdio` **`mcp serve --memory`** profile under the unified MCP server and rely on private Git sync for cross-machine portability (no internet-facing HTTP/auth MCP server in core).<br>4. Defer SQLite FTS5 through Milestones 1–2; define a Layer 3 `MemoryIndex` seam so a rebuildable local `.gitignore`d SQLite FTS5 index (Option C1) can plug in later only if measured scan latency or ranking requires it. |
| **CLI** | **v2.0 verb consolidation** | Preserve every capability, JSON envelope, and exit-code contract while consolidating duplicate lifecycle verbs (34 top-level verbs to ~20 coherent commands, retaining **`roundtable`** as a thin alias to **`consult`** `--mode roundtable` and enforcing a zero-stale-verb CI gate on docs/skills/training). |

## Trust-before-restructure gate and reconciliation with `trustworthy-evidence`

Verify the `v1.10.x` evidence checks before moving modules in M1.2.
[PR #545](https://github.com/Smart-AI-Memory/attune-harness/pull/545) added
the lost-evidence check and the [four evidence tasks](https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/docs/specs/trustworthy-evidence/tasks.md).
[PR #544](https://github.com/Smart-AI-Memory/attune-harness/pull/544) covers
imports from the wrong checkout. Test both changes together before evaluating
a maintenance release. Tasks T2 through T4 still require separate approval.

| Item | Origin | Disposition in unified roadmap |
| --- | --- | --- |
| **Wrong-copy pytest pass blocking** | PR #544 (`_pytest_imports.py`, `test_execution.py`) | **Pre-Milestone 1 (`v1.10.1` baseline):** closes in-process wrong-copy, worker-thread, caught-exception, and dynamic-root false passes; structural lessons fold into `M1.4` (`Effects v2` process isolation + fail-closed ambiguity). |
| **`T1`: `improve show` lost-evidence check** | PR #545 (`docs/specs/trustworthy-evidence/tasks.md`) | **Pre-Milestone 1 (`v1.10.1` baseline):** re-measures captured runs, propagates unreadable-directory scan errors, and refuses dangling symlinks at recorded deletions. |
| **`T2`: `improve` refusal tests & golden envelopes** | `trustworthy-evidence` `T2` (tests/docs only) | **Milestone 1 (`M1.1b`):** standalone zero-`src/` verification PR adding mutation-verified refusal coverage and `improve` golden envelopes before module moves begin. |
| **`T3`: Archive finished saved-store experiment** | `trustworthy-evidence` `T3` | **Milestone 1 (`M1.1c`):** moves the finished experiment (9 workflows, 13 tests, 10 fixtures) to `experiments/platform/saved_store_t2/` early so lockfile updates no longer break retired proofs; supersedes deferring that cleanup to `M3.3`. |
| **`T4`: Remove Ollama reviewer and `tiktoken`** | `trustworthy-evidence` `T4` (aligned with **D4**) | **Milestone 1 (`M1.2` or standalone after `T3`):** removes dead Ollama modules, `tiktoken`, and `requirements-tokens.lock` while leaving `grounded_review.py` helpers intact. |

## Walk the local memory trial

Use the [local configuration example](../../cli-guide.md#serve-local-memory-to-a-session)
in `memory.json`. Set the personal root to the canonical absolute path of a
new local directory with one regular file, `quartz.md`, containing
`Quartz inspection policy.` Leave Redis unconfigured and keep the worker
enabled. Use a fresh directory outside the root for the JSON files. Run
each command from there with the candidate installation.

| Command | What the owner refuses | How to verify the handoff |
| --- | --- | --- |
| `attune-harness memory --config memory.json serve` | [Unauthorized or linked roots](../../../src/attune_harness/memory_reader.py#L86-L125), [invalid limits or reader](../../../src/attune_harness/memory_serving.py#L125-L142) and [ineligible sources](../../../src/attune_harness/memory_serving.py#L145-L174). | Use the single personal root and default limits. Require a file banner with source `notes:quartz.md` and a version. [A skipped hook also exits 0](../../../src/attune_harness/memory_cli.py#L165-L189). |
| `attune-harness memory --config memory.json recall quartz --k 1` | [Invalid result bound](../../../src/attune_harness/memory_reader.py#L404-L406), [blank query or missing retrieval dependency](../../../src/attune_harness/memory_reader.py#L606-L618) and [invalid context budget](../../../src/attune_harness/memory_context.py#L42-L54). | Query the filename stem with the same configuration, the pinned retrieval package and default context budget. Require `available` and one match for the source and version above. Save only `items[0].handle` as JSON in `handle.json`. |
| `attune-harness memory --config memory.json resolve handle.json` | [Foreign authority, changed identity or stale version](../../../src/attune_harness/memory_reader.py#L446-L480). | Pass the complete handle from the previous step with the same configuration and unchanged file. Check the full text. Change the temporary file and verify that the old handle now fails. |
| `attune-harness memory --config saved.json saved save --request request.json` | [Missing store configuration](../../../src/attune_harness/memory_saved_cli.py#L36-L49), [unsafe root](../../../src/attune_harness/memory_saved.py#L198-L215), [invalid record](../../../src/attune_harness/memory_saved.py#L107-L129) or [request ID conflict](../../../src/attune_harness/memory_saved.py#L366-L384). | Check writer independence in a separate empty local store. Use the files below and verify that `record.revision` is `1`. |

In `saved.json`, set `saved.root` to an absolute path to the new writable
directory outside repository metadata, with no symbolic links. For example,
replace the path in `{"saved":{"root":"/absolute/path/to/saved"}}`.
Use the following `request.json` once in that empty store.

```json
{
  "request_id": "quartz-trial-1",
  "kind": "memory",
  "scope": {"kind": "global"},
  "title": "Quartz",
  "content": "Quartz inspection policy.",
  "source": {"author": "tester", "reference": "quartz.md"}
}
```

This check exercises the command handoffs. Measure latency and recall
separately over the [one-week trial](tasks.md#prerequisite-gate-2-1-week-redis-free-local-memory-trial).

## Before and after target profile

| Dimension | Baseline (`v1.10.0`) | Target (`v2.0.0`) |
| --- | --- | --- |
| Package layout | 135 flat `.py` files in `src/attune_harness/` | 5 strictly acyclic layers (`core`, `kernel`, `services`, `workflows`, `surfaces`) |
| Import cycles | 47-module strongly connected component (484 deferred imports) | 0 cycles (<50 lazy imports, enforced in CI) |
| Base dependencies | Exact `==` pins including `cryptography`, `certifi`, and `tiktoken` | Lean base with compatible ranges; exact lockfiles retained for CI qualification |
| Effect snapshots | 16 MiB / 2,048 entries including `.git/` (blocks self-dogfooding) | Git-aware `effects-v2` + ignored-file Python/config guard + linked Git worktrees |
| Memory runtime | Local files + read-only Redis + hydration groundwork + Anthropic SDK | 100% zero-daemon local files + `stdio` MCP memory + Git sync + `MemoryIndex` seam |
| Top-level CLI surface | 34 verbs / 300 options / 3 duplicate lifecycle families | ~20 coherent verbs (retaining **`roundtable`** alias) with zero-stale-verb check |
| Active CI workflows | 18 workflows (including 9 finished saved-store probes) | ~6 active operational workflows + path-filtered `plan-oauth` wheel job |

## Compatibility and deprecation discipline

Milestones 1 and 2 remain additive or behavior-preserving under
[The compatibility list](../../compatibility.md). Every v2.0 removal or verb
consolidation receives a one-minor deprecation notice in
`docs/deprecations.json` during Milestone 2 (`M2.4`, `1.14.0`) before removal in
`2.0.0`. Retained receipts and frozen experiment campaigns remain untouched;
retiring historical workflows adds superseding index entries rather than editing
past evidence.
