# Check policy

This plugin policy is shared by outline, bootstrap, review and publish.

## Allowlisted grading actions

| Action | Permitted assertion |
| --- | --- |
| `skills/exercise-toolkit/actions/file-exists` | Required file exists |
| `skills/exercise-toolkit/actions/wait-for-workflow` | A specific learner workflow/revision completes successfully, via `outputs.conclusion` |
| `skills/exercise-toolkit/actions/repository-elapsed-time` | Repository age satisfies the outline's threshold, via numeric `outputs.minutes` |
| `skills/action-keyphrase-checker` | Required keyphrase in a file |

Pin toolkit actions and checkouts to one verified release tag (default `v0.9.3`).
Use `skills/action-keyphrase-checker@v1`. Verify inputs at the chosen ref before using an action.
Do not claim an action proves more than it does: file existence does not prove program correctness,
and waiting does not prove success unless its result is actually checked.

Only three toolkit reusable workflows exist for this lifecycle: `start-exercise.yml`,
`find-exercise-issue.yml`, and `finish-exercise.yml`. There is no reusable grading or transition workflow.
Use the exercise-template's inline `check_step_work` pattern:

- Enclose practical checks and their results table in `# START: Check practical exercise` /
  `# END: Check practical exercise` markers.
- Each independent check has a stable `id` and `continue-on-error: true`.
- Report every check in the toolkit's `step-results-table.md` using `results_table`.
- Finish with `if: contains(steps.*.outcome, 'failure')` and `run: exit 1` for outcome-based checks.
  For output-based checks, also fail on the negation of each results-table success predicate, as below.
- Gate the transition job on `check_step_work`. For UNGRADED steps, remove that job and dependency.

`actions/checkout`, `peter-evans/find-comment`, and `GrantBirki/comment` are infrastructure, not grading
actions. The fixed final `exit 1`, workflow enable/disable commands, and event guards are infrastructure,
not permission to add custom assertions. Inspect all jobs and local actions for disguised checks.

## Action-specific success predicates

The action completing is not always the assertion passing. At `v0.9.3`, wait-for-workflow can finish
successfully with `conclusion: failure`; repository-elapsed-time returns an age without asserting a limit.

- File-exists and keyphrase: `steps.CHECK_ID.outcome == 'success'`.
- Wait-for-workflow: `steps.CHECK_ID.outputs.conclusion == 'success'`, optionally also requiring
  `steps.CHECK_ID.outcome == 'success'`. Set `status: completed`, bind `workflow-id` and `head-sha` to the
  learner's actual workflow/revision (not an unrelated latest run), and grant the grading job `actions: read`.
- Repository-elapsed-time: `steps.CHECK_ID.outcome == 'success' && steps.CHECK_ID.outputs.minutes != '' &&
  fromJSON(steps.CHECK_ID.outputs.minutes) >= MINUTES`, where the outline approves the numeric threshold
  and comparator (`>`, `>=`, `<`, or `<=`). The outcome and nonempty guards prevent parsing missing output.

Use the **same predicate** for the results row and its negation in the final failure gate. Append
`|| !(PREDICATE)` for every output-based check after `contains(steps.*.outcome, 'failure')`.
These documented action-output expressions are grading wiring, not custom grading scripts.
For example, for a push-based activity whose workflow is `learner-ci.yml`:

```yaml
- name: Wait for learner workflow
  id: wait
  continue-on-error: true
  uses: skills/exercise-toolkit/actions/wait-for-workflow@v0.9.3
  with:
    workflow-id: learner-ci.yml
    head-sha: ${{ github.sha }}
    status: completed

- name: Update results
  uses: GrantBirki/comment@v2.1.1
  with:
    repository: ${{ env.ISSUE_REPOSITORY }}
    issue-number: ${{ env.ISSUE_NUMBER }}
    comment-id: ${{ steps.find-last-comment.outputs.comment-id }}
    edit-mode: replace
    file: exercise-toolkit/markdown-templates/step-feedback/step-results-table.md
    vars: |
      step_number: 2
      results_table:
        - description: "Learner workflow succeeded for this revision"
          passed: ${{ steps.wait.outputs.conclusion == 'success' }}

- name: Fail job if any assertion failed
  if: contains(steps.*.outcome, 'failure') || !(steps.wait.outputs.conclusion == 'success')
  run: exit 1
```

In the full grading job retain checkout, scoped feedback lookup, START/END markers and the transition
dependency from the contract. For PR events, use the actual learner head SHA instead of assuming
`github.sha` is the learner revision.

## Unsupported checks and exceptions

Default unsupported assertions to **UNGRADED** (`Grading-Check: None`) and explain the learner tradeoff.
Do not invent custom grading scripts, inline shell/Python/JavaScript assertions, local grading actions,
or additional checking services. Do not wrap them in an allowlisted action to evade the policy.

If the user explicitly requests an exception, record in the approved outline:
the step, exact check/action or supplied implementation and pin, rationale, risks, approval by the user,
and the approved scope. A vague "use custom checks" instruction is not approval of an implementation.
Bootstrap may wire only that recorded, user-supplied or separately approved implementation; it never
invents custom grading scripts. Ask for the implementation or leave the step ungraded if it is missing.
Reapproval is required if the implementation or scope changes.

Review flags every exception. An unapproved custom check is **BLOCKING**. An exact recorded user-approved exception
is disclosed with its residual risks and evidence; approval does not waive other safety findings.
