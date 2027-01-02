# Agent collaboration: what is in force, and what is planned

How coding agents work together in this repository beyond the rules in
[AGENTS.md](../AGENTS.md). This file separates what applies today from what is
only intended, so nobody reads an aspiration as a rule.

## In force, as of 2026-12-17

- [AGENTS.md](../AGENTS.md) is the shared rule for every agent.
- Patrick approves the exact heads in a [queue handoff](journeys/shepherd.md).
  The agent queues one at a time, verifies its landing, then rechecks `main`
  and the empty queue before proceeding. GitHub runs Qualification on the
  pull request combined with `main`.
- If another pull request is in the queue, wait; never add an approved entry
  behind an unapproved one. While waiting, monitor review findings and queue
  state; dequeue this batch's pending entry and stop if a blocker or unexpected
  entry appears.
- Review is on the honour system. The author of a change does not review it,
  and a change that touches `src/` gets a review from a different model or from
  Patrick before it merges, recorded in the pull request.
- Agents share one GitHub account. Branch protection requires a pull request
  and zero approvals. An account cannot approve its own pull requests.
- The queue does not require automatic Copilot reviews. If a review appears,
  check its findings against the change. A successful reviewer job does not
  show that the findings were resolved or authorize a merge.

## Prioritized: separate identities and a required human approval

**Status: plan for Patrick's review. Nothing here is in force.** On 2026-12-28,
Patrick asked to prioritize planning and implementing this. Creating
identities, entering credentials and changing branch protection remain
Patrick's actions.

### Outcome

- Each agent vendor works through its own GitHub App, so GitHub shows which
  vendor opened a pull request.
- No agent uses Patrick's login or holds administrator access.
- A named code owner must approve a change to `main`. Either code owner can
  satisfy this proposed rule. Patrick still authorizes each merge separately.
  Keep the independent source review and the exact-head queue decision in
  the handoff. Verify queue permissions before claiming GitHub enforces them.

### Recommended design

| Decision | Recommendation | Why |
| --- | --- | --- |
| Identity | One GitHub App per vendor | [GitHub's terms](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service) allow one person one free machine account, so machine users don't extend to several vendors. App tokens [expire after one hour](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app). |
| Access | This repository only. Write: contents and pull requests. Read: actions and checks. | Agents can push branches and open pull requests. Administration, secrets and workflows stay out. A pull request that edits a workflow needs a separate decision. |
| Approval | One approval, from a code owner. List Patrick and a second person who has write access. | [Code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) are people or teams, so one agent's approval can't stand in for a person's. The second person can review changes while Patrick is away. Patrick retains the merge decision. |
| Model review | Keep it, recorded in the pull request as it is today | The approval records a person's decision. It doesn't replace a review by a different model. |

### The step that makes it real

An App is only a label while its agent can also use Patrick's login. Before a
vendor counts as moved, its agent must run where that login and its
credentials are unavailable, such as a separate operating system account or a
cloud environment. Until then, the setup prevents mistakes, not misuse.

### Order of work

Start with one vendor. Finish each stage before starting the next.

| Stage | Who | Done when |
| --- | --- | --- |
| 1. Create and install one App with the access above. Store its private key outside the repository. | Patrick | The App's settings show this repository and only those permissions. |
| 2. Add a small helper that exchanges the key for a one-hour token without printing it. | Agent, by pull request | Its tests pass, and it refuses a token with more access than the table allows. |
| 3. Run that vendor's agent without Patrick's login. | Patrick, with an agent's checklist | The agent can open a pull request, and can't read or change branch protection. |
| 4. Open a test pull request to check signatures and record the initial permissions. | Agent | Record the results with links. Defer checks that need the code owner rule to stage 7. |
| 5. Merge one real pull request written by the App. | Patrick approves | The merge commit is on `main`, and the author is the App. |
| 6. Add `CODEOWNERS` and the second person's access. | Agent drafts, Patrick merges and grants access | GitHub reports no `CODEOWNERS` errors. |
| 7. Require one code owner approval and perform the stage 7 checks below. | Patrick | Record who can approve and who can enqueue. Verify that an App approval alone cannot satisfy the rule. |
| 8. Repeat stages 1, 3 and 5 for the next vendor. | Both | Every active vendor has moved. |

Don't do stage 7 early. GitHub doesn't let authors approve their own pull
requests, so it would block every pull request opened from Patrick's account
until the second person approves it. To undo stage 7, Patrick sets required
approvals back to zero.

The earlier estimate for Patrick's setup was 3 to 5 hours with one App per
vendor. It hasn't been tested.

### Check signatures at stage 4

- **Signatures.** `main` requires signed commits. GitHub can
  [verify an App's commits](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification)
  made through its API without custom author details. Confirm that, and find out
  what happens to commits pushed with `git push`.

### Verify enforcement at stage 7

Use an isolated test repository with equivalent rules and identities. Record
the rules, roles and results. Keep production queue entries out of this test.

- **Human approval.** Verify that a pull request with only an App approval
  remains blocked. Verify that each eligible human code owner can satisfy the
  approval rule on a change they didn't author.
- **Queue access.** With every other gate satisfied, verify that each agent
  identity and the second code owner cannot enqueue a change without Patrick's
  decision. Verify that the designated operator can enqueue an approved test
  change. If another identity can enqueue, document the gap and retain the
  manual authorization check. An approval count alone cannot establish
  exclusive control of the queue.

## Aspirational goal, not scheduled: reproducible source distributions

This one is about releases, not about agents. It is recorded here because this
is the file that separates what is in force from what is only intended. Nobody
should act on it without Patrick asking.

In force: `publish-pypi.yml` sets `SOURCE_DATE_EPOCH` to the release commit's
time, and that makes the wheel reproducible. Measured on 2026-09-21 with
setuptools 84.0.0, two builds of one commit from trees with different file
times:

| | Wheel | Sdist |
| --- | --- | --- |
| `SOURCE_DATE_EPOCH` unset | differs | differs |
| `SOURCE_DATE_EPOCH` set | identical | differs |

The sdist differs because setuptools ignores the variable there. All 83 tar
members carried a checkout or build time, the gzip header carried the build
time, and the builder's user id and name were embedded. File names and contents
were identical.

The goal: a small script, `scripts/normalize_sdist.py`, that repacks the
`.tar.gz` with a fixed time, owner and gzip header, run in the build job before
`twine check` and the installed check, so the publish run's hashes can be
compared with the rehearsal's for both files.

What it needs first:

- A design note. The script rewrites the bytes that are uploaded to PyPI.
- Tests that build twice and require equal hashes, and that compare the
  repacked file list and contents with the original.
- A TestPyPI rehearsal, because the workflow changes. That is blocked until the
  `testpypi` environment allows a branch that exists; see
  [the release runbook](release-runbook.md).

Rejected for this goal: moving to a build backend with reproducible sdists. It
changes packaging for every user to fix a hash comparison.
