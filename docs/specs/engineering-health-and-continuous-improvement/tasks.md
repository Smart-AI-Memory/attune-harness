# Phase 1 tasks

> **Patrick approved Phase 1 implementation on January 1, 2027. He reviews each PR before any merge.**

The [spec](README.md) records the scope. Start with T1, then T2 and T3.
Each fix depends on the measurement method. Keep them in separate changes
based on current `origin/main` and preserve release isolation. Approval to
implement a task does not mark it complete or authorize a merge.

## T1. Reproduce the baseline

```xml
<task id="T1" name="Reproduce advisory baselines">
  <objective>Give maintainers reproducible package counts and a consistent way to compare changes using the method in baselines.md.</objective>
  <files-to-create>
    <file path="scripts/engineering_health.py">Report import, source and advisory lint metrics locally without changing product dependencies, CI or repository settings.</file>
    <file path="tests/test_engineering_health.py">Check nested imports, relative and absolute names, repeated edges, cycles, conditional imports and tool failures on small fixtures.</file>
  </files-to-create>
  <files-to-modify>
    <file path="docs/specs/engineering-health-and-continuous-improvement/baselines.md">Document the verified invocation and append the measurement record while retaining the reference.</file>
  </files-to-modify>
  <validation>
    <check>Two separate clean readings at the reference revision agree with the scorecard and each other. Report any discrepancy before comparison.</check>
    <check>Report versions, scope, per-rule counts and sorted component members. A nested import counts once. A missing analyzer cannot produce a clean result.</check>
    <check>Produce a comparable reading for the actual implementation base. Leave configured lint and CI enforcement unchanged.</check>
  </validation>
  <risks><risk severity="medium">Using different scopes or tool versions can create a false improvement.</risk></risks>
</task>
```

## T2. Validate timing consistently

```xml
<task id="T2" name="Align planning and build timing validation">
  <objective>Apply one finite, nonnegative duration rule to both metrics in planning and build. Preserve each profile's validation message and valid stored values.</objective>
  <files-to-modify>
    <file path="src/attune_harness/work_contract.py">Own a narrowly scoped shared timing rule, including controlled conversion overflow.</file>
    <file path="src/attune_harness/work_runtime.py">Use the shared rule in validate_planning.</file>
    <file path="src/attune_harness/work_build.py">Use the shared rule in validate_build.</file>
    <file path="tests/test_work_response_contract.py">Exercise the timing matrix in validation.md using disposable original owners and scripted runs.</file>
  </files-to-modify>
  <validation>
    <check>Show the planning nonfinite and both oversized integer regressions on the unchanged base before changing production code. Exercise both timing keys separately.</check>
    <check>Run the direct, save, read, history and status cases. Require controlled ValueError results for invalid durations and unchanged bytes after failed saves and inspection.</check>
    <check>Retain normal values, valid historical records, JSON errors, exit codes, permissions, budget and recovery behavior. Compare with the T1 baseline.</check>
  </validation>
  <risks><risk severity="medium">An invalid digest can mask the validator under test. A previously readable oversized planning duration will now be refused.</risk></risks>
  <dependencies><dep>T1</dep></dependencies>
</task>
```

## T3. Validate indexes across the stream

```xml
<task id="T3" name="Require integer stream indexes">
  <objective>Require exact integer positions wherever the isolated worker currently checks indexes, preserving valid output, ordering and transport behavior.</objective>
  <files-to-modify>
    <file path="src/attune_harness/plan_worker.py">Tighten index checks in read_stream within the current standalone file.</file>
    <file path="tests/test_plan_worker.py">Exercise the per-event matrix in validation.md with offline fixtures and simulated transport.</file>
  </files-to-modify>
  <validation>
    <check>Demonstrate the currently accepted boolean and float substitutions before the change. Verify each required index independently afterward, including positions zero and one.</check>
    <check>Keep valid results identical. Preserve refusal of incomplete, conflicting and repeated completion. No partial success, second request or live transport is allowed.</check>
    <check>Verify isolated startup, new installed worker identity and rejection of a stale identity. Report the T1 comparison without inferring live qualification.</check>
  </validation>
  <risks><risk severity="high">Changing the worker changes its source-derived identity. A different failure earlier in a fixture can conceal a missing index check.</risk></risks>
  <dependencies><dep>T1</dep></dependencies>
</task>
```

## Evidence required for review

- Record the base and head, exact checks, failures before each fix, passing
  cases afterward, skips and unresolved evidence. Distinguish new regressions
  from controls that passed before the fix. Keep a case count for each.
- For each proposed change, run the relevant checks and full suite. For
  shipping changes, build the wheel and qualify the installed artifact under
  the [repository rules](../../../AGENTS.md). Report Windows results from
  Windows CI separately. Require the applicable independent review for
  each source revision. A consultation about the design cannot satisfy it.
- Report acceptance evidence to Patrick. Stop on a new authorization
  requirement or a proposed scope change. Merge, workflow dispatch, paid
  calls and release decisions remain separate.
