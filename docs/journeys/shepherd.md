# Shepherd

Say **“Queue #222”** (or the older **“Shepherd #222”**) to ask the agent to bring
that pull request through the merge queue to a verified merge. Name several
pull requests to queue them as one batch: **“Queue #222, #223, #224”**.

Naming the pull requests is the merge decision for that set, once. A pull request
that touches `src/` enters the queue only with a recorded review that covers its
head, as the [repository rules](../../AGENTS.md) define.

- **Outcome:** each named PR is merged and verified, or a specific blocker is reported.
- **Autonomy:** check the gates, add each PR to the merge queue in order, watch it
  and record the landing, without asking again for routine steps. The agent does
  not rebase, re-sign or rewrite commits, and does not update a branch only
  because it is behind `main`.
- **Stop:** a conflict, a missing review, an unsigned commit, or a queue failure
  that is not a named environment or known intermittent failure. A PR the queue
  removes is added back at most once.
- **Proof:** report each PR's queued head, merge commit and the run that tested it,
  with the evidence in the PR.

The [repository rules](../../AGENTS.md) define the gates. After an interruption,
inspect the PR's queue state before continuing.

**Example:** [“Shepherd #221”](https://github.com/Smart-AI-Memory/attune-harness/pull/221)
led the agent to wait for all checks, investigate and resolve an incorrect review
finding, then merge and verify the result. Its PR retains the receipt. That merge
predates the merge queue.
