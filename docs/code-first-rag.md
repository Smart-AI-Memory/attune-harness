# Retrieve local documentation or repository code

Use the base Harness installation to search local Markdown. The optional Voyage
integration indexes repository code and requires separate provider authorization.

## Search local Markdown with a coding assistant

Use the base Harness installation to search Markdown in a directory. The
keyword retriever runs locally and needs no service, credentials or persistent
index. To search without creating a task, run:

```sh
attune-harness retrieve "retention policy" --corpus /absolute/path/to/docs --k 3
```

The accepted local Markdown request below is **2.0 preview only**. It
requires the wheel identified in the [2.0 review brief](harness-2.0-review.md),
not the published 1.9.0 wheel. To give a coding assistant a bounded search
tool, prepare its request:

```sh
attune-harness retrieval-task --corpus /absolute/path/to/docs \
  --objective "Find the retention policy" --participant coding-agent --max-calls 2 > task.json
```

Review the objective, corpus path, participant and call limit. To approve that
request, change only `accepted` to `true`. The request identifies the selected
Markdown by a snapshot digest. A corpus change requires a newly prepared and
accepted request.

```sh
attune-harness retrieve "retention policy" --request task.json \
  --participant coding-agent --session-dir /absolute/path/to/new-session --k 3
```

Each standalone `retrieve` command starts a session and writes its receipt.
Choose a new, unused `--session-dir` path for each query. A match returns
the source path, excerpt and content hash with exit code 0. A query with
no matches returns `no_results`, an empty source list and exit code 1.

To ask multiple questions in one session, configure an MCP client with
this stdio server command:

```sh
attune-harness mcp-serve --request task.json --participant coding-agent \
  --session-dir /absolute/path/to/another-new-session
```

The server exposes the read-only `harness.retrieve` tool. Its calls share the
session's `--max-calls` budget.

To index source code with the optional Voyage integration, follow the steps below.

## Select code, tests and configuration

```sh
attune-harness code-config --repo /absolute/path/to/application \
  --repo-id application --index-dir /absolute/path/to/index \
  --structured-path pyproject.toml \
  --structured-path schemas/settings.json > retrieval-config.json
attune-harness index plan --config retrieval-config.json
```

The generated selection covers supported code extensions, including tests.
Add `--include-docs` for repository Markdown. Repeat `--structured-path` for
specific JSON, TOML, YAML, INI, CFG, XML or Go module files. These must be exact
repository-relative paths, not globs. JSON receipts and state ledgers are not
automatically included. Explicit exclusions also apply to structured files.
Environment files/directories remain excluded, and source symlinks are rejected.

Inspect the plan's exact files, hashes and estimated cost. Selected dirty files
require `allow_overlays: true`; selected untracked files independently require
`allow_untracked: true`. The defaults refuse both. Structured text is contextual
evidence; actual schema validation, field lookups and status decisions remain
deterministic operations.

Load your local key in the shell that will run Harness:

```sh
set -a
source /absolute/path/to/attune-harness/.env.voyage
set +a
attune-harness index build --config retrieval-config.json --allow-provider
```

The key file is not scanned or loaded automatically by Harness. Provider calls
use only the exported `VOYAGE_API_KEY`. No key belongs in a task or index config.

## Accept a task and retrieve

```sh
attune-harness retrieval-task --config retrieval-config.json \
  --generation GENERATION_FROM_BUILD --objective "Find the implementation and its tests" > task.json
```

Review the scope and budget; set `accepted` to `true`. Then:

```sh
attune-harness retrieve "Where is the cart saved?" --request task.json \
  --session-dir NEW_SESSION_DIRECTORY --allow-provider
```

Each result carries source revision, path, line/byte range and hashes.
`evidence_basis.source_integrity` describes the byte check.
`answer_support: not_established` means these are candidates to inspect, not a
verified answer. If they do not support the answer, say insufficient evidence.
An empty result has `answer_support: insufficient_evidence`. There is no
calibrated semantic abstention threshold yet. Behavioral claims require tests.
The system neither creates a new document collection nor generates an answer.

## Use inside Attune AI: removed

Versions 0.1.0 and 0.2.0 shipped `attune_harness.attune_bridge`, which served
`code_evidence_query` from inside Attune AI's own MCP server. It was removed
after 0.2.0: Harness is replacing Attune AI and no longer plugs into it. See D8 in the
[spec authority addendum](specs/spec-authority/addendum-2026-09-21.md).

Use `attune-harness mcp-serve` in the [current Harness environment](installation.md), which pins MCP 2.2.0. It serves the
same accepted retrieval grants from the same RetrievalSession, so scope, budgets
and evidence reuse are unchanged. The tool is named `harness.retrieve` there, not
`code_evidence_query`; see the [MCP workflow](mcp-workflow.md).

## Migration boundary

Use `harness.retrieve`, served by `attune-harness mcp-serve`, for implementation
evidence. The existing
`rag_knowledge_query`, `rag-code-gen`, help and personal-memory paths keep their
existing contracts. Their legacy package still owns model settings and other
consumers, so it has not been uninstalled or had its collection deleted.
The new code path never falls back to that collection after a Voyage failure.
Switching the active desktop MCP configuration and routing old generation
workflows are separate work.

See [design](design-code-first-rag.md), [implementation receipt](code-first-rag-receipt.md),
and the [earlier live accuracy check](voyage-accuracy-receipt.md).

The subsequent [98-file evaluation](voyage-full-code-evaluation.md) records
20 frozen questions, comparative retrieval coverage, actual provider usage and
remaining gaps in implementation/test retrieval and missing-answer handling.

The [100-question evaluation](voyage-100-question-evaluation.md) reuses that index
with 80 fresh answerable questions and 20 missing-answer controls. It includes
frozen expected evidence, paired baseline comparisons, per-capability results,
measured API costs, and qualifications for scoring misses.
