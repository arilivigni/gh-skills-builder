# Testing an exercise

Adapted from `skills/exercise-creator` at `0cd52d0c2abc1296945258c2c662eb82a5e6b328`:
`docs/guide/test-an-exercise.md` and `docs/guide/test-a-workflow.md`.
Provenance and MIT license: [snapshot manifest](../../github-skills-orchestrate/references/exercise-creator-snapshot.json).
The consent and manifest procedures below are plugin additions. No Codespace setup is required.

## Default: read-only review

Review does not create remote artifacts unless the user opts in to live testing. Read the exercise as a
learner, test local validation read-only, and list unverified runtime behavior. Never fix the source
exercise during review. A separate approved bootstrap round owns fixes.

When useful, suggest `act` for offline grading smoke tests in a disposable local copy. It is not a
substitute for GitHub's issue, permissions and workflow-chaining behavior. Disable comment/state-changing
jobs in that copy, use synthetic payloads, and provide no live tokens. Do not print full secret contexts.

## Opt-in live smoke test

1. Ask for live-test consent, mode (smoke recommended; full walkthrough optional), the exact throwaway
   name, and costs: **private repositories consume Actions minutes**. Default is no live test.
2. Resolve `gh api user --jq .login`; the throwaway PRIVATE repository must be in that user's own handle.
   Never test in `skills`, `github`, another organization, or the source exercise repository.
3. Before any mutation, persist a manifest outside the exercise and outside the learner copy. Record the
   source repository's immutable ID as protected, the intended copy name, and the approved scope.
   Create an empty private repository, disable Actions before pushing, and record its returned ID/URL.
   Copy only the reviewed tracked exercise content, not source history, secrets or repository settings.
   Keep `is_template=false` in this learner copy. Rewrite only the copy's badge owner/name for accuracy.
   Inspect workflows for hardcoded source targets and unsafe side effects before enabling anything; stop
   if the copy could mutate the source or a third-party resource. Do not copy source secrets.
4. With Actions disabled, push the reviewed content. Record the initial branch and commit and enumerate
   workflow IDs. Disable later workflows, enable Step 0, then re-enable Actions. Before triggering startup,
   ask approval for a copy-only README change (for example a harmless HTML test-run comment). Commit and
   push that change: it must match Step 0's actual `paths` filter. **Do not use an empty commit**; a
   path-filtered workflow has no changed path to match. Do not assume a past disabled-Actions push replays.
   Check logs, README link, one welcome issue, and the posted step 1 content. This tests the start
   workflow and push trigger; actual template-generation startup remains unverified unless separately
   exercised. Record workflow runs, branches and issues as they appear.
5. **Ask before each step's actions**, describing the exact learner actions and negative-test trigger.
   Consent to create the copy is not consent to execute every activity. For step 1, first trigger grading
   on untouched learner content. Assert failure, actionable feedback, and no transition. Then perform
   the approved learner activity and assert passing grading and the correct next-step post. Do not
   alter the grader to obtain a pass. If a synthetic trigger or test-only dispatch is needed, ask first,
   record it, and disclose the natural trigger as unverified. If step 1 is ungraded, report the fail/pass
   check as **not applicable**, test its transition only, and offer the first graded step as an additional
   approved check; never claim an ungraded step passed grading.
6. Smoke mode stops after step 1. Full mode repeats negative/positive checks for each graded step and
   transition checks for ungraded steps, obtaining fresh consent before each step. Finish by verifying
   the recap, issue completion, README update and no enabled next step. Do not merge learner test PRs
   without the step's explicit action approval.
7. Record results and URLs in the manifest immediately after every creation, including indirect artifacts
   created by Actions. Reconcile only the dedicated copy, using repository ID, run/commit IDs and times;
   never infer ownership from a name alone. On uncertain API outcomes, inspect before retrying.
8. Present evidence, skipped/unverified checks and the cleanup inventory. Default is **keep**.

## Manifest and cleanup

Store a JSON manifest in the session's artifact directory, not in a learner's repository copy.
Use this shape (illustrative values, never credentials):

```json
{
  "run_id": "unique-review-run",
  "source": {"id": 100, "full_name": "author/exercise"},
  "copy": {"id": 200, "full_name": "author/exercise-test-unique", "private": true},
  "mode": "smoke",
  "artifacts": [
    {"kind": "repository", "repository_id": 200, "id": 200, "url": "https://github.com/author/exercise-test-unique", "created_by_run": true},
    {"kind": "branch", "repository_id": 200, "id": "refs/heads/main", "head_sha": "record-actual-sha", "created_by_run": true},
    {"kind": "issue", "repository_id": 200, "id": 1, "created_by_run": true},
    {"kind": "pull_request", "repository_id": 200, "id": 2, "created_by_run": true},
    {"kind": "workflow_run", "repository_id": 200, "id": 300, "created_by_run": true}
  ],
  "step_approvals": [],
  "evidence": [],
  "cleanup": {"decision": "keep", "confirmed_artifacts": [], "results": []}
}
```

List **only actual artifacts**; the example is not permission to create them. Include URL, immutable ID
where available, creation time, operation/run correlation and current state for each real artifact.

Ask: "Keep these artifacts (recommended/default), or explicitly approve cleanup of the listed items?"
Show the exact repository and resource IDs and the consequence of each operation. If deleting the
throwaway repository, explain that all its contents are deleted. **Never delete the exercise repository
itself or anything the run did not create.** Exclude the protected source ID, pre-existing resources and
anything with uncertain provenance. Do not use wildcard or account-wide cleanup.

Re-read each approved artifact before cleanup. If its identity or state changed, or another user added
content to the copy, stop and ask again. Close test issues/PRs instead of pretending they can be deleted;
delete only confirmed test branches/runs or the explicitly confirmed throwaway repository. Repository
deletion subsumes children, so do not issue redundant child deletions afterward. Record each result;
retain the manifest and evidence, report errors, and never retry an uncertain deletion blindly.
