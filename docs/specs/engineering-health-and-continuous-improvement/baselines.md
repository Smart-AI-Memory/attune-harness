# Engineering health baselines

> **Patrick approved Phase 1 implementation on January 1, 2027. He reviews each PR before any merge.**

**Reference snapshot.** The earlier review measured [`514c533463b9368b4cd1526196b7bd88bb939d8f`][base]
with CPython 3.12.2, NetworkX 3.5 and Ruff 0.14.4. These values describe the
source package on that revision. They are neither quotas nor release gates.

## Scorecard

| Measure | Reference result | What to compare |
| --- | ---: | --- |
| Tracked Python files and physical lines | 134 files, 37,778 lines | Explain changes to the population before interpreting other counts. |
| Internal import graph, all scopes | 633 directed edges, 5 cyclic groups of 47, 4, 3, 2 and 2 modules | Report group membership as well as size. |
| Internal imports outside function bodies | 389 directed edges, 0 cyclic groups | Investigate a new cycle. Record the actual path. |
| Function-local imports | 564 statements, 468 internal | Explain intentional delayed loading. Do not move imports just to reduce this count. |
| Modules importing `review_contract` | 79 | Count distinct consumers, regardless of how many names they import. |
| Private internal names imported | 60 occurrences, including 59 relative | Separate explicit imports from attribute access. |
| Direct `fields(...)` calls | 202 | Retain exact-key checks at input boundaries. |
| Configured Ruff checks | 0 findings | Keep the existing configuration and enforcement. |
| Expanded Ruff checks | 788 findings | 564 PLC0415, 160 C901 and 64 others. Report by rule, separately from configured checks. |
| Four C901 scores | 64, 57, 40, 32 | Respectively `plan_worker.read_stream`, `windows_reads.observe`, `work_build.validate_build` and `consultation.run`. Use the same counter. |
| Behavioral discrepancies | 2 confirmed classes | Report remaining failing cases and denominators per class, with separate passing controls. Target zero inconsistent cases in the [approved matrix](validation.md). |

The previous review ran 349 focused tests in two groups of 207 and 142.
All passed with six legacy command-environment warnings. Separate probes
exposed the two validation gaps. The count describes that selection only.
It provides no full-suite, installed-wheel, platform or live-provider verdict.

## Repeatable method for T1

1. Record Git revision, source tree ID, OS, interpreter, analyzer versions and
   configuration. Use a clean checkout of the reference revision. On a newer
   base, preserve these numbers and add a separately labeled row. Never
   overwrite the reference to make a comparison pass.
2. Enumerate tracked `.py` files recursively below `src/attune_harness/`.
   Read UTF-8 Git blobs, count physical lines with `splitlines()` and parse
   each file once with Python's `ast`. Count a call only when its function
   is the bare name `fields`. Exclude tests, scripts and generated files
   outside the package.
3. Count each `Import` or `ImportFrom` node once, even inside several nested
   functions. Mark it local if any ancestor is a function or async function.
   Count it as internal if at least one imported target is in the package.
   Count private names per imported alias using the original leading underscore.
   Exclude module targets and self-imports from that private-name count.
   For example, if `p/_helper.py` exists, `from .p import _helper` adds
   an edge to `p` and contributes zero private symbols.
4. Build a directed graph with a vertex per package file, including
   `__init__`. Resolve relative and absolute package imports. For
   `from . import x`, use the module `x` if present, otherwise the package
   initializer. For `from .x import y`, use `x`. Collapse duplicate edges,
   omit self-edges, include conditional imports and exclude dynamic imports.
   Build a second graph without function-local statements. Count strongly
   connected components with at least two members and sort their sizes in
   descending order. A component means mutual reachability, not a demonstrated
   runtime import failure.
5. Run the configured and expanded lint checks separately from the repository
   root. Keep the full per-rule output and C901 scores. An advisory finding
   is data. Record a tool failure or missing output as an incomplete measurement.
6. Repeat on a second clean checkout of the same revision. Require identical
   counts, sorted component membership and rule totals across the two readings.
   Report differences before using the method for further comparisons.
   For each later change, compare its actual base and head with the same
   versions and file selection. Report unrelated churn separately.

### Measurement commands

```sh
git rev-parse HEAD HEAD:src/attune_harness
git ls-tree -r --name-only HEAD -- src/attune_harness
ruff --version
ruff check --no-cache src/attune_harness
ruff check --no-cache --select C90,F,B,SIM,TID,PLC0415 --statistics src/attune_harness
ruff check --no-cache --select C901 --output-format concise src/attune_harness
```

The last two commands report findings on the reference tree. To reproduce
the complete report, run the [local script](../../../scripts/engineering_health.py)
from the repository root with Git, CPython 3.12.2 and Ruff 0.14.4 on your path.

```sh
python3 scripts/engineering_health.py --revision 514c533463b9368b4cd1526196b7bd88bb939d8f
```

Omit `--revision` to measure the current commit. The script prints a single
JSON report. Findings leave the exit code at 0. Missing inputs, unresolved
internal modules, failed analyzers or unreadable results produce an error on
stderr and exit 2. The script requires no network access or changes to CI.

The report records the package path, source tree and Git blob ID of the
root `pyproject.toml`. Only regular Git files can supply Python sources and
configuration. The method requires a self-contained root configuration.
It refuses additional Ruff configuration files along the package path,
nested project configurations, `extend` and `force-exclude = true`.
Before counting findings, the script checks Ruff's directory selection
against the tracked Python files in the snapshot. If the two sets differ,
the script exits with code 2 and emits no report. Exclusions that affect
only files outside the package leave the measurement unchanged.
Review the method before comparing revisions that require those features.

## Measurement design

Read committed Git blobs at one resolved commit for both AST analysis and
Ruff. Exclude uncommitted and untracked files. Scan the same package paths
with the revision's Ruff configuration in a temporary directory. A working
tree scan could mix revisions or pick up generated files.

The earlier analysis used NetworkX. The local tool can find the same groups
by intersecting forward and reverse reachability for each remaining module.
At 134 files, this keeps the method inspectable without adding a dependency.
Compare sorted members against the reference and repeat across clean checkouts.
A missing compiler input, unreadable configuration or failed analyzer must
stop measurement instead of producing a partial scorecard.

## T1 measurement record

Two clean checkouts of the reference commit, also the T1 implementation
base, produced byte-identical JSON on macOS with CPython 3.12.2 and Ruff
0.14.4. Both used source tree `ae86f715bd2e589f5fbfe34d594b179327fb8693`.
The initial report SHA-256 was
`03e8f2e524630b853087f5719949aff253731b8ab3d9227186ebaeec975ce41a`.
After adding the package and configuration fields, two clean readings
of the same reference produced SHA-256
`80b3dc21d02ce27c0fb77d22467310822482624bfc9c8f49a5bd465c9278a687`.
Both identified `src/attune_harness` and `pyproject.toml` blob
`7818d17b6dbbd2a7043a2b47bcc8c949a9824f27`. All earlier fields were identical.
Every source count and the four complexity scores matched the table.
All five groups matched the earlier NetworkX membership. Configured checks
reported zero findings. The 788 advisory findings break down as follows.

| Rule | Count | Rule | Count | Rule | Count |
| --- | ---: | --- | ---: | --- | ---: |
| B007 | 1 | C901 | 160 | SIM112 | 1 |
| B018 | 1 | F401 | 13 | SIM113 | 3 |
| B023 | 10 | PLC0415 | 564 | SIM117 | 8 |
| B904 | 3 | SIM102 | 3 | SIM300 | 3 |
| B905 | 9 | SIM105 | 8 | SIM905 | 1 |

## Evidence to retain

Record the revision pair, exact selection, tool versions, raw counts, deltas,
per-case results, reasons for exclusions and the location of supporting output.
Keep the original run and add the comparison beside it. Use existing local
evidence conventions. Never commit machine paths, private inputs or credentials.
Report partial results as partial. A change in counts alone cannot establish
an engineering productivity gain.

[base]: https://github.com/Smart-AI-Memory/attune-harness/commit/514c533463b9368b4cd1526196b7bd88bb939d8f
