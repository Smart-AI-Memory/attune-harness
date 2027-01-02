# Attune Harness 1.10.1

Attune Harness 1.10.1 requires Python 3.12 or later. Follow the [installation guide](installation.md) to update safely.

## Corrections

- Recheck captured test evidence when opening a saved improvement review. Missing or changed evidence is identified without changing existing exit codes and saved records.
- The optional Voyage profile pins PyArrow 26.0.1, the first fixed release for [CVE-2026-111497](https://github.com/advisories/GHSA-9v8h-qqgm-4m35). Base dependencies remain unchanged.
- Reject observed pytest imports of a changed module from the wrong copy; verify the original import evidence on saved-result inspection and resume. The guard addresses accidental import confusion, not adversarial execution.
- Inspect supported earlier Review profiles in the read-only GUI and preserve printed Saved Tasks links after scrolling.
- Preserve Windows and macOS qualification coverage through bounded orchestration changes, without removing test selection or per-operation safety checks.

## Upgrade limits

Keep the original runtime for resuming earlier work and use [read-only status](recovery-workflow.md#operator-commands) to inspect supported saved records. This release does not establish live paid-provider or independent native desktop qualification. See the [readiness record](release-readiness-1.10.1.md).
