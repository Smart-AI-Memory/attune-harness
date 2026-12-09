# Harness 1.9.0 readiness record

This record covers preparation of the public Python package and the shared
Claude Code and Codex manifests. The source baseline is
[`b63b1b4`](https://github.com/Smart-AI-Memory/attune-harness/commit/b63b1b4d6990d115d376ae75b1f107e7fec16505).
Release PR and CI results identify the exact candidates tested. Qualification
of the final commit on `main`, the publication rehearsal, and artifact
verification each have their own evidence in the [release runbook](release-runbook.md).

| User journey | Change and evidence |
| --- | --- |
| Import a legacy plan | [#370](https://github.com/Smart-AI-Memory/attune-harness/pull/370) blocks approval while task context remains unmapped. Test the disclosure and reimport before approval. |
| Inspect a saved review | [#374](https://github.com/Smart-AI-Memory/attune-harness/pull/374) pins Verify 0.6.1 and exercises read-only inspection of supported 0.6.0 evidence. Resume uses the matching runtime. |
| Use an older command configuration | Legacy inheritance remains available. The runtime warning and [active register](deprecations.json) name 1.10.0 as the earliest removal. The notice and deprecation tests exercise this agreement. |
| Work offline on Windows | [#369](https://github.com/Smart-AI-Memory/attune-harness/pull/369) exercises local recall, resolution and refresh. [#368](https://github.com/Smart-AI-Memory/attune-harness/pull/368) and [#371](https://github.com/Smart-AI-Memory/attune-harness/pull/371) cover captured-test handoff and saved-store history. Windows desktop and ARM64 observations remain specific to the [tested 1.8.1 setup](windows-arm64-validation-1.8.1.md). |
| Install and choose dependencies | Check the wheel's README, installation guide, and Help Center Get Started and Dependencies pages against the built metadata. The base package includes Forms 0.17.0, Verify 0.6.1 and RAG 1.2.0. |

The public marketplace catalog moves to the signed release tag after publication.
The independent Codex workflow plugin retains its own version. The hosted Help
Center and Learn site also require a separate release of their updated content.
Earlier training and platform results remain available in the
[1.8.1 readiness record](release-readiness-1.8.1.md).
