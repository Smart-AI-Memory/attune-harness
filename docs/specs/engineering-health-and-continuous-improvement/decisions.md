# Design choices and deferred work

> **Patrick approved Phase 1 implementation on January 1, 2027. He reviews each PR before any merge.**

The [Phase 1 plan](tasks.md) defines the approved scope.
The later ideas below have no task IDs, budget or start date.

## Phase 1 choices

| Choice | Reason | Tradeoff |
| --- | --- | --- |
| Share one timing rule within the work contract. Keep the two contextual error messages. | Copying the build check would reproduce its large-integer conversion failure. A shared check gives both profiles the same input domain. | A previously accepted, unrepresentable planning duration becomes unreadable. Retain the original bytes and report the cause. |
| Make the smallest index checks inside the isolated worker. | Equality alone accepts `false` and `0.0` as position zero. A local check preserves the standalone launch and keeps the event order visible. | The source-derived worker identity changes. Recheck it against the installed artifact. |
| Record a reproducible advisory baseline. | Counting the same nested import twice inflated the earlier estimate. The measured 788 expanded lint findings include intentional delayed loading. | Measurements take time and require stable definitions. Changing methodology requires a new labeled comparison. |

Keep the two fixes independently reviewable. A generic persistence layer,
a common execution engine, a package reorganization, exception rewrites,
a schema migration, a parser rewrite and blocking lint expansion are excluded.
Preserve the [funding owner and lease checks][funding], [interruption handling][interruption]
and [journal replay rules][replay]. Do not change release or qualification policy.

## Later opportunities requiring separate decisions

**Phase 2 candidate.** Evaluate saved-task guidance and retry classification.
An inspection must never authorize work. Keep existing exit codes, JSON
error names, checkpoint checks and explicit retry permission. Decide whether
the user benefit warrants a separate spec.

**Phase 3 candidate.** Test whether moving shared helpers reduces actual
maintenance friction. A prior static simulation reduced the largest
all-scope component from 47 to 35 both for all 76 helper consumers and for
the 10 below. There were already zero module-level cyclic groups. That
result cannot establish a faster startup, easier edits or lower costs.

| Consumers in the limited simulation | Imports to redirect |
| --- | --- |
| `command_environment` | `digest`, `fields` |
| `consultation_evidence` | `bounded_text`, `canonical` |
| `execution_evidence`, `test_scope` | `digest` |
| `grounded_review` | `fields` |
| `plan_oauth`, `plan_profiles`, `spec_legacy` | `parse_json` |
| `review_store` | `digest`, `parse_json`, `versioned` |
| `work_review_handoff` | `bounded_text`, `digest`, `fields` |

### Conditions for considering that pilot

- Use an extraction-only comparison first. Keep a single implementation of
  [the six helpers][helpers] and [the duplicate-key hook][unique] in a module
  with no project imports. Exclude domain logic. Preserve callable identity
  at the original paths, including `adapters._unique_object`.
- Audit direct imports and places where tests replace a callable. A re-export
  can initially point to the same object while a later replacement reaches
  only one binding. Verify both paths without weakening tests.
- Redirect only the ten named consumers incrementally. Establish the exact
  file list in a future proposal. Compare canonical bytes, digests, error
  types, messages, byte limits, old records and imports. Check duplicate keys
  that decode to the same string, including escaped keys nested in objects
  inside arrays. Preserve rejection of overlong text and current Unicode
  semantics.
- Check fresh-process import orders, applicable serialization round trips,
  missing optional dependencies, isolated worker identity and installed
  behavior. Preserve CLI, JSON, authority, leases, journal and recovery
  behavior. Stop on behavioral drift, an unexpected consumer, a new cyclic
  group or a module-level cycle. Do not widen the migration to meet a number.

### Optional maintenance-cost study

Use frozen baseline and candidate snapshots, identical neutral maintenance
tasks, matched model settings and the same held-out checks. Include changes
inside and outside the selected consumers and changes to the helpers themselves.
Counterbalance order. Record success against the checks, files read, context
tokens, edit and test iterations, wrong import paths, time and cost. Report
paired outcomes, failures and spread. A mean alone can hide regressions.
This study is separate from qualification and requires its own scope and
any applicable spending authorization.

**Phase 4 candidate.** Consider decomposing one complex subsystem only after
its behavioral checks establish what must survive. Reassess the need for
that change using measured maintenance evidence.

## Review provenance

A design consultation based on a summary of the analysis challenged the
later pilot. That consultation identified the gap between a
graph measurement and real maintenance effort, the risk of two import paths
and the risk of accumulating unrelated helpers. The conditions above address
those concerns. The consultation did not inspect the repository, reproduce
the measurements or serve as an independent review of implementation code.

[funding]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/participant_funding.py#L217-L258
[interruption]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/consultation.py#L526-L540
[replay]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/work_build.py#L408-L540
[helpers]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/review_contract.py#L16-L46
[unique]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/adapters.py#L47-L53
