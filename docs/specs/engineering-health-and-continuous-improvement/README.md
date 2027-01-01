# Attune Harness Engineering Health and Continuous Improvement

> **Patrick approved Phase 1 implementation on January 1, 2027. He reviews each PR before any merge.**

**Scope.** The approval covers three separate changes in order. Preserve the
existing release and review gates. Later ideas require separate decisions.

**Outcome.** A person inspecting a saved task gets the same answer about
invalid timing data in planning and build. A streamed answer can succeed only
when its event indexes have the required integer types and values. Maintainers
can reproduce the starting measurements and explain what changed.

## Phase 1

| Task | What we observed | What would count as done |
| --- | --- | --- |
| T1. Record [advisory baselines](baselines.md) | The import count changes when nested functions are counted twice. Different complexity tools give different scores. | Two clean readings of the same revision agree. Each change reports its delta with the same method. Existing checks keep their current enforcement. |
| T2. Align [timing validation](validation.md#timing) | Planning admits some nonfinite values in memory. For a saved extreme integer, inspection succeeds in planning and reports `OverflowError` in build. | Both timing keys follow one rule. Normal values and valid old records keep working. Invalid data gets a controlled refusal without rewriting the record. |
| T3. Make [stream indexes consistent](validation.md#stream-indexes) | The worker rejects `false` and `0.0` when adding an item but accepts them for some later indexes equal to zero. | Every required index has the correct integer type and value. Valid output stays identical. Malformed streams yield no partial answer or automatic retry. |

**Why start here?** Both inconsistencies were reproduced offline. The existing
save path already rejects nonfinite floats. The extreme integer and malformed
events were deliberately constructed. The evidence establishes inconsistent
checks, with no observed incident involving a user's record or a live provider.

## Decisions

1. **Accept nonnegative, finite durations.** Accept ordinary integers and
   floats that can be represented as finite floating-point seconds. Exclude
   booleans and handle conversion overflow explicitly. Preserve the original
   number. Avoid an arbitrary maximum duration or a change in timing precision.
2. **Require exact integer indexes.** Apply the existing item-creation rule
   to subsequent positions. Preserve the different value rules for message
   content and reasoning events. Never coerce a value to make it fit.
3. **Measure before setting targets.** Report counts, exceptions and deltas.
   A lower complexity score alone says nothing about correctness, maintenance
   time or cost. Phase 1 introduces no new CI threshold.

The [task plan](tasks.md) covers these three tasks. The
[decision record](decisions.md) explains the alternatives and keeps later
work outside this phase. No new product commands, provider calls, funding changes,
release work or changes to existing PRs belong here. Keep the separate
[trustworthy evidence work](../trustworthy-evidence/README.md) and the
1.10.1 release scope independent.

## Walk the inspection paths

These are read-only checks. Each path starts with its own inputs.
There is no need to start, resume or retry real work to review this spec.

| Step | Refusal or failure condition | How the inputs satisfy it |
| --- | --- | --- |
| 1. Read the plan with **`spec present tasks`** | [Path checks][path], [bounded file reads][read] and [plan state][state] reject unsafe paths, non-files, oversized inputs or a malformed state marker. The [list view][present] rejects task and test-run options. | Use the regular UTF-8 [tasks.md](tasks.md) below the [64 KiB limit][limit], with no state marker or extra options. Expect T1, T2 and T3 in order. |
| 2. Inspect one task with **`spec present task`** | The [detail view][detail] requires a unique task ID and refuses a test run. | Use the same file and one ID from step 1. Each occurs exactly once. The view records no acceptance. |
| 3. Prepare a disposable saved task for the future regression checks | [Storage][storage] and [task loading][task] refuse symlinks and repository metadata. The [work owner][owner] refuses copied records, unaccepted effects and planning attached to accepted work. | Use separate original directories from the [planning][planning] and [build][build] fixtures. Keep the planning parent in draft and the build parent accepted with frozen effects. Start from readable, completed runs. |
| 4. Inspect each original directory with **`attune-harness status TASK_DIR`** | [JSON options][options] exclude continuation and additional tasks. [Record checks][record] reject a bad digest before [planning][plan-time] or [build][build-time] can check timing. [Work inspection][inspect] translates failures to an [error response][error]. | Use default JSON and the original directory. For a serializable test value, save through the fixture store to produce a matching digest. Expect exit 0 for valid data and exit 2 for a timing refusal. Compare the bytes before and after inspection. Exercise nonfinite save failures separately. |

The stream check uses the [offline event fixture][stream] directly. Its
[validation matrix](validation.md#stream-indexes) follows the event sequence
and identifies the checks that refuse each malformed input.

## How to inspect the plan

Read the two matrices and the baseline table, or inspect the approved work
from the repository root.

```sh
attune-harness spec present tasks --plan docs/specs/engineering-health-and-continuous-improvement/tasks.md
attune-harness spec present task --plan docs/specs/engineering-health-and-continuous-improvement/tasks.md --task T2
```

The CLI displays the plan. Project approval came directly from Patrick.
The plan has no Harness completion state or execution receipt. Follow the
[repository review and qualification rules](../../../AGENTS.md) for each change.

[path]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/paths.py#L81-L104
[read]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/features.py#L92-L115
[state]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/spec_state.py#L104-L121
[limit]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/spec_tasks.py#L33
[present]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/spec_cli.py#L50-L65
[detail]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/spec_cli.py#L66-L73
[storage]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/task_contract.py#L89-L101
[task]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/task_contract.py#L232-L241
[owner]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/work_contract.py#L626-L663
[planning]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/tests/test_work_planning.py#L36-L65
[build]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/tests/test_work_build.py#L86-L244
[options]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/task_cli.py#L249-L261
[record]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/review_store.py#L124-L166
[plan-time]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/work_runtime.py#L656-L659
[build-time]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/work_build.py#L362-L369
[inspect]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/work_cli.py#L779-L785
[error]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/work_cli.py#L707-L740
[stream]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/tests/test_plan_worker.py#L34-L61
