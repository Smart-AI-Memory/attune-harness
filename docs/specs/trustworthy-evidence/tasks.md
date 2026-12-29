# Trustworthy evidence, smaller package: tasks

**Status: draft. Patrick authorized T1 on December 27, 2026. T2 to T4 wait for
his approval.** The [spec](README.md) has the outcome, the questions and the
evidence.

## Order

T1, T2, T3, then T4.

- T2 follows T1 because both edit `tests/test_improvement.py`, and T2 pins the
  output that T1 adds.
- T4 follows T3 because deleting `requirements-tokens.lock` fails six of the
  experiment's tests while they're still in the suite.

Use one pull request for each task, from current `origin/main`. Line numbers are
from commit `1458216`, so check them first. T1 and T4 change `src/`, so each needs
a review by a different model or by Patrick. Merging and releasing stay with
Patrick.

One Harness plan can name at most 64 paths, so T3 gives its 32 moved files as
three patterns.

T4 is written for the recommended answer to Q5. If Patrick keeps the reviewer,
delete only `llama_tokens.py`, its test and its two scripts. Remove the
`--tokenizer-file` option from the reviewer and from `scripts/pilot_review.py`,
and make the `tiktoken` and lock-file edits listed in T4.

## T1: Report lost evidence in improve show

```xml
<task id="T1" name="Report lost evidence in improve show">
  <objective>Make improve show measure both captured runs again and say in a new evidence block whether they still support the saved comparison. Keep the command read-only.</objective>
  <files-to-modify>
    <file path="src/attune_harness/improvement.py">Add a read-only reopen() around inspect() and _measurement(). List files under inputs/ that the capture didn't record: the first 20 names and the full count.</file>
    <file path="src/attune_harness/improvement_cli.py">Call reopen() for show.</file>
    <file path="tests/test_improvement.py">Add the cases in the checks. Compare show with the decision record apart from evidence.</file>
    <file path="docs/cli-guide.md">Replace the manual evidence steps in step 4, lines 1533 to 1549, with how to read evidence.</file>
    <file path="docs/harness-2.0-review.md">In the task 3 check, expect show to report the missing file. Keep the hash comparison as an independent check.</file>
    <file path="CHANGELOG.md">Add one line under Unreleased.</file>
  </files-to-modify>
  <validation>
    <check>For a deleted report, a changed report, an edited captured test, a replaced run and a deleted run, on each side: show exits 0, evidence.confirmed is false and the affected run is named. All ten cases fail on commit 1458216.</check>
    <check>A file added under inputs/ appears in unlisted_files. With more than 20 added files, unlisted_count is still complete.</check>
    <check>Every other key that show prints equals the saved record, and record.json is byte-identical before and after.</check>
    <check>A decided review still opens after a captured run is deleted.</check>
    <check>For an undecided review with lost evidence, the test follows next_action: propose without --previous succeeds.</check>
    <check>The walk in the spec passes from an installed wheel on Linux, macOS and Windows.</check>
  </validation>
  <risks>
    <risk severity="medium">A script may compare everything show prints with the saved record. The new key is additive, so name it in the changelog.</risk>
    <risk severity="low">show reads both captures again, as decide does. A capture can hold up to 256 MiB.</risk>
  </risks>
</task>
```

## T2: Test every refusal in improve

```xml
<task id="T2" name="Test every refusal in improve">
  <objective>Give each of the 16 untested refusals in improvement.py a test that fails if the refusal is removed, and pin the improve output in the envelope table.</objective>
  <files-to-modify>
    <file path="tests/test_improvement.py">Add one test for each refusal at lines 25, 28, 35, 55, 71, 79, 84, 91, 95, 98, 103, 105, 137, 144, 153 and 157 of commit 1458216. Match each refusal's message.</file>
    <file path="tests/test_golden_envelopes.py">Add scenarios for improve propose, assess, show and decide.</file>
    <file path="docs/envelopes.md">Add the four matching rows and update the row counts.</file>
  </files-to-modify>
  <validation>
    <check>With each of the 23 refusals switched off in turn, at least one test in tests/test_improvement.py fails. List the 23 results in the pull request.</check>
    <check>tests/test_golden_envelopes.py passes with the four new rows.</check>
    <check>The pull request changes no file under src/.</check>
  </validation>
  <risks>
    <risk severity="low">A refusal may turn out to be unreachable after T1. Report it. Don't delete it in this task.</risk>
  </risks>
  <dependencies>
    <dep>T1</dep>
  </dependencies>
</task>
```

## T3: Move the finished saved-store experiment out of CI

```xml
<task id="T3" name="Move the finished saved-store experiment out of CI">
  <objective>Move the experiment's 9 workflows, 13 test files and 10 fixtures to experiments/platform/saved_store_t2 with no content change, so that dependency updates no longer have to repair them.</objective>
  <files-to-create>
    <file path="experiments/platform/saved_store_t2/README.md">Record what the experiment proved, its acceptance in #268, the last commit where it ran in CI and how to check that commit out.</file>
  </files-to-create>
  <files-to-modify>
    <file path=".github/workflows/windows-saved-store-*.yml">Move all 9 files to experiments/platform/saved_store_t2/workflows/.</file>
    <file path="tests/test_windows_saved_store_*.py">Move all 13 files to experiments/platform/saved_store_t2/tests/.</file>
    <file path="tests/fixtures/windows_saved_store_*">Move all 10 files to experiments/platform/saved_store_t2/tests/fixtures/.</file>
    <file path=".gitattributes">Keep exact bytes for experiments/platform/saved_store_t2/. Remove the rules for paths that moved.</file>
    <file path="tests/.gitattributes">Remove the rules for files that moved.</file>
    <file path="docs/design-windows-saved-store-proof.md">Update the workflow links on lines 17, 29 and 33.</file>
    <file path="docs/specs/codex-subscription/evidence.md">Update the fixture and test links on lines 134 and 136.</file>
  </files-to-modify>
  <validation>
    <check>git diff --summary -M100% against the base shows 32 renames and no other change to a moved file.</check>
    <check>With one line changed in each of the five requirements-*.lock files, no test fails.</check>
    <check>python scripts/check_doc_links.py passes.</check>
    <check>Qualification passes on Linux, macOS and Windows, and the five live scripts in experiments/platform/ still run in their workflows.</check>
  </validation>
  <risks>
    <risk severity="medium">A moved workflow could be a required check. The release runbook lists only Qualification. Ask Patrick to confirm the branch rules before the merge.</risk>
    <risk severity="low">Receipts and design notes cite the old paths. Leave the receipts unchanged and record the new location in the README.</risk>
  </risks>
</task>
```

## T4: Remove the Ollama reviewer and tiktoken

```xml
<task id="T4" name="Remove the Ollama reviewer and tiktoken">
  <objective>Delete the local Ollama reviewer, which no attune-harness command reaches, and remove tiktoken from the base install.</objective>
  <files-to-modify>
    <file path="src/attune_harness/llama_tokens.py">Delete.</file>
    <file path="src/attune_harness/ollama.py">Delete.</file>
    <file path="src/attune_harness/ollama_review.py">Delete.</file>
    <file path="src/attune_harness/passage_review.py">Delete.</file>
    <file path="tests/test_ollama.py">Delete.</file>
    <file path="tests/test_ollama_review.py">Delete.</file>
    <file path="tests/test_output_budget.py">Delete.</file>
    <file path="tests/test_passage_review.py">Delete.</file>
    <file path="tests/test_token_accounting.py">Delete.</file>
    <file path="scripts/check_grounded_review_mutations.py">Delete.</file>
    <file path="scripts/check_output_budget_live.py">Delete.</file>
    <file path="scripts/check_output_budget_mutations.py">Delete.</file>
    <file path="scripts/check_passage_review_mutations.py">Delete.</file>
    <file path="scripts/check_token_accounting_mutations.py">Delete.</file>
    <file path="scripts/check_token_counts_live.py">Delete.</file>
    <file path="scripts/pilot_review.py">Delete.</file>
    <file path="scripts/rollback_pilot.py">Delete.</file>
    <file path="requirements-tokens.lock">Delete.</file>
    <file path="src/attune_harness/grounded_review.py">Delete SCHEMA, SYSTEM, VERDICTS, ASSESSMENTS and render(). Keep text(), source_passages(), sources() and project().</file>
    <file path="src/attune_harness/features.py">Remove tokens from BASE_EXTRAS.</file>
    <file path="pyproject.toml">Remove tiktoken from the base dependencies.</file>
    <file path=".github/workflows/coverage.yml">Remove the requirements-tokens.lock constraint.</file>
    <file path=".github/workflows/native-memory-offline.yml">Remove the requirements-tokens.lock constraint.</file>
    <file path=".github/workflows/publish-pypi.yml">Remove the requirements-tokens.lock constraint.</file>
    <file path=".github/workflows/qualification.yml">Remove the requirements-tokens.lock constraint.</file>
    <file path=".github/workflows/windows-effects-backend.yml">Remove the requirements-tokens.lock constraint.</file>
    <file path=".github/workflows/windows-runner-comparison.yml">Remove the requirements-tokens.lock constraint.</file>
    <file path="scripts/run_suite_snapshot.sh">Remove requirements-tokens.lock.</file>
    <file path="tests/test_grounded_review.py">Test project() and text() directly instead of through the reviewer.</file>
    <file path="tests/test_voyage_integration.py">Check passage offsets with source_passages() instead of passage_review.catalog().</file>
    <file path="tests/test_plugin_probe.py">Use cryptography as the sample base dependency instead of tiktoken.</file>
    <file path="docs/release-runbook.md">Remove requirements-tokens.lock from the install command on line 460.</file>
    <file path="docs/extension-workflow.md">Name cryptography as the plugin probe's sample dependency, line 311.</file>
    <file path="docs/pilot-workflow.md">State that 1.10.0 is the last version with this workflow.</file>
    <file path="docs/passage-review.md">State that 1.10.0 is the last version with this mode.</file>
    <file path="docs/voyage-retrieval-implementation-plan.md">Point the passage_review.py link on line 124 at the 1.10.0 source.</file>
    <file path="CHANGELOG.md">Under Unreleased, name the removed module and the dependency.</file>
  </files-to-modify>
  <validation>
    <check>A base install of the built wheel passes pip check and contains none of tiktoken, regex, requests, urllib3 and charset-normalizer.</check>
    <check>Nothing under src/, scripts/ or .github/ names the removed modules or tiktoken. Under tests/, only the frozen rehearsal in tests/test_review_quality.py does, and it skips.</check>
    <check>Tests for review_mode evidence pass without edits.</check>
    <check>The plugin probe passes on Linux, macOS and Windows with cryptography as its sample dependency.</check>
    <check>The full suite passes, and scripts/qualify_platform.py passes on the installed wheel on Linux, macOS and Windows.</check>
    <check>Resolving the base install for Windows ARM64 from wheels only now stops at cryptography, not tiktoken.</check>
  </validation>
  <risks>
    <risk severity="medium">Someone outside this repository may run attune_harness.ollama_review. The v1 promise doesn't cover module names, so the changelog is the notice. Name 1.10.0 as the last version that has it.</risk>
    <risk severity="low">Three frozen experiments import the removed modules. They run on their own older, pinned packages, so leave them unchanged.</risk>
  </risks>
  <dependencies>
    <dep>T3</dep>
  </dependencies>
</task>
```
