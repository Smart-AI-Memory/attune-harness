# Phase 1 validation criteria

> **Patrick approved Phase 1 implementation on January 1, 2027. He reviews each PR before any merge.**

The [spec](README.md) covers two inconsistencies. This matrix distinguishes
prior observations at [`514c533`][base] from proposed checks. No fixes or
post-change results are claimed. Use disposable records and offline streams.
Never alter retained evidence.

## Timing

Check both `first_useful_seconds` and `elapsed_seconds` independently in
each profile. Change one field at a time. Hold the request, ownership,
permissions, events and all other metrics constant.

**Proposed rule.** Require the existing exact key set. A duration must be a
built-in integer or float, nonnegative and finite when represented as seconds.
Reject a conversion that overflows. Preserve the original value and JSON type.
The exact error is `ValueError("Invalid planning timing")` for planning and
`ValueError("Invalid build timing")` for build. Keep existing missing or extra
field errors separate. No new ordering rule between the two durations.

| Input | Before, direct validation | Required result after the change |
| --- | --- | --- |
| `0`, `0.5` | Both accept | Accept. Also cover `0.0`, `-0.0`, a positive integer, the largest finite float and a large representable integer. |
| `-1`, `true`, negative infinity | Both refuse | Refuse. Also cover `false`, a negative fraction, strings and null. |
| `NaN`, positive infinity | Planning accepts. Build refuses. | Both refuse with their respective timing errors. |
| `10**400` as a JSON integer | Planning accepts. Build raises `OverflowError`. | Both refuse with their respective timing errors. No uncaught conversion exception. |
| Missing key, extra key or non-object metrics | [Exact key check][fields] in both validators | Preserve the existing schema refusal. |

### Verify each boundary separately

1. **Direct validation.** Use [planning][plan] and [build][build] records
   with valid bindings. Before editing production code, show that assertions
   for the two inconsistent rows fail for the expected reasons. Cover both
   keys. Keep already passing controls green.
2. **Save.** The [store][save] checks JSON serialization and integrity. It
   can save a finite but invalid timing value. Keep that distinction. A
   nonfinite float must still raise `PersistenceError` and leave the previous
   file byte-identical. Use a fresh copy of the in-memory fixture each time.
3. **Read.** Save serializable mutations with the normal store and writer
   lease in the original temporary directory. Confirm a valid digest before
   calling [`read_task`][read]. Check current and [historical runs][history].
   A bad digest must continue to fail independently. Raw `NaN`, `Infinity`
   and `1e999` were already refused on read. Do not count those earlier
   refusals as proof of the timing fix.
4. **Inspect.** With `10**400` in `elapsed_seconds`, the prior probe saw
   exit 0 for planning and exit 2 with `OverflowError` for build. Require
   exit 2, `status=failed`, `error.type=ValueError` and the profile's timing
   detail for each key and profile. A valid control must exit 0 and retain its
   previous JSON. Verify that inspection never writes, dispatches or retries.

**Compatibility decision.** An old planning record with a duration
too large to represent as finite seconds would now be refused. Do not repair
it silently or modify its digest. No such production record was observed.

## Stream indexes

Use [the scripted server-sent event lifecycle][fixture]. Start with a complete
valid answer, change exactly one occurrence and encode it as JSON. This avoids
a false pass caused by an earlier malformed event. Record the event, field,
mutated value and first failing check. Retain the existing format and order.

| Event, in fixture order | Required index rule | Prior evidence and proposed checks |
| --- | --- | --- |
| `response.created`, optional progress | Preserve the [sequence and identity checks][sequence]. | No new index fields. Keep valid progress and refusal of invalid sequence values. |
| `response.output_item.added` | [`output_index`][item] is an exact integer equal to the next item position. | Already rejects `false` and `0.0` at position 0. Keep this control. |
| `response.content_part.added` and `.done` | [`output_index`][bound] matches the open item. [`content_index`][content] is integer zero. | The added event accepted `false` and `0.0` for content. Check both fields on both events. |
| `response.output_text.delta` and `.done` | [`output_index`][bound] matches the open item. [`content_index`][text] is integer zero. | The delta accepted `false` and `0.0` for each field separately. Check the done event too. |
| `response.output_item.done` | [`output_index`][item] matches the added item's integer position. | Accepted `false` and `0.0` at position 0. Require rejection. |
| Reasoning items, when present | Keep the [bound item position][bound]. Preserve the [exact nonnegative integer][reasoning] rule for the applicable `summary_index` or `content_index`. | Use a separate valid reasoning fixture. Check summary parts, summary text and reasoning text. Do not force a reasoning index to zero. |
| `response.completed` and stream end | Keep [final ordering, identity, text and completion checks][final]. | Require the same completed payload including usage when supplied. Missing, repeated or conflicting completion, partial frames and events after completion must still fail. |

**Mutation set.** For every required index above, cover a missing field,
null, booleans, a numerically equal float, a numeric string, a negative
integer and a wrong position where the protocol fixes a position. Include
`true` and `1.0` at position 1 in a valid multi-item fixture. Verify that
integer 0 and 1 still succeed in their proper positions. Do not introduce a
new sequencing rule for reasoning content.

**Worker boundary.** Require a controlled parser error and no successful
partial output. With [fake HTTPS][fake], an invalid response after dispatch
must use exactly one request and no retry. At the [worker entry point][entry]
retain exit 2, `plan_request_failed` on stderr and no answer on stdout.
Keep valid output equivalent. Use no real account, token or network.

Preserve the [isolated file launch][launch] and standard-library-only worker.
Editing the worker changes its [source-derived identity][identity]. Verify
that the installed worker matches the new source and [stale identity][stale]
still prevents dispatch. Do not reuse a prior qualification claim for changed
bytes or weaken a pin to make a check pass.

[base]: https://github.com/Smart-AI-Memory/attune-harness/commit/514c533463b9368b4cd1526196b7bd88bb939d8f
[fields]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/review_contract.py#L32-L35
[plan]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/work_runtime.py#L603-L663
[build]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/work_build.py#L315-L369
[save]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/review_store.py#L124-L166
[read]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/task_contract.py#L232-L241
[history]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/work_contract.py#L666-L703
[fixture]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/tests/test_plan_worker.py#L34-L61
[sequence]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/plan_worker.py#L114-L139
[item]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/plan_worker.py#L143-L158
[bound]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/plan_worker.py#L159-L163
[reasoning]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/plan_worker.py#L162-L174
[content]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/plan_worker.py#L175-L187
[text]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/plan_worker.py#L188-L197
[final]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/plan_worker.py#L198-L221
[fake]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/tests/test_plan_worker.py#L68-L91
[entry]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/plan_worker.py#L255-L270
[launch]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/plan_exchange.py#L81-L95
[identity]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/plan_exchange.py#L20-L27
[stale]: https://github.com/Smart-AI-Memory/attune-harness/blob/514c533463b9368b4cd1526196b7bd88bb939d8f/src/attune_harness/plan_funding.py#L84-L88
