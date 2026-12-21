# Shepherd

Review the proposed heads and target in the agent's handoff. Say **“Queue #222”**
to approve one pull request or **“Queue #222, #223, #224”** to approve a batch.
Asking for a readiness check does not approve a merge.

Approval covers those exact heads once. A pull request that touches `src/`
needs a recorded independent review. Automatic Copilot reviews are optional.

- **Outcome:** each named PR is merged and verified, or a specific blocker is reported.
- **Autonomy:** check the gates and queue one approved PR at a time. Recheck
  reviews and queue contents while it waits. After its verified landing, check
  the now-empty queue and new target before queueing the next approved PR.
  Do not rebase, re-sign, rewrite commits or join another contributor's queue.
- **Stop:** a nonempty queue before starting, a changed head or target, a
  conflict, new review blockers, an unexpected queue entry, an unsigned commit
  or a failed gate. If any appears while this batch is queued, dequeue this
  batch's pending PR, confirm removal and stop. A queue race can merge before
  removal takes effect; report that landing and do not advance. Only a
  documented environment failure or known unrelated intermittent test allows
  one retry of the same head.
- **Proof:** report each PR's queued head, successful queue run, signed merge
  commit and matching tree. Check that the commit is on `main`, even if a
  later PR has already landed.

The [repository rules](../../AGENTS.md) define the gates. After an interruption,
inspect the PR's queue state before continuing.

**Example:** [“Shepherd #221”](https://github.com/Smart-AI-Memory/attune-harness/pull/221)
led the agent to wait for all checks, investigate and resolve an incorrect review
finding, then merge and verify the result. Its PR retains the receipt. That merge
predates the merge queue.
