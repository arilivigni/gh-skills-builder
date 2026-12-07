# Check policy

This plugin policy is shared by outline, bootstrap, review and publish.

## Allowlisted grading actions

| Action | Permitted assertion |
| --- | --- |
| `skills/exercise-toolkit/actions/file-exists` | Required file exists |
| `skills/exercise-toolkit/actions/wait-for-workflow` | A learner workflow completes; check its documented outputs |
| `skills/exercise-toolkit/actions/repository-elapsed-time` | Repository age / elapsed time |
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
- Finish with `if: contains(steps.*.outcome, 'failure')` and `run: exit 1`.
- Gate the transition job on `check_step_work`. For UNGRADED steps, remove that job and dependency.

`actions/checkout`, `peter-evans/find-comment`, and `GrantBirki/comment` are infrastructure, not grading
actions. The fixed final `exit 1`, workflow enable/disable commands, and event guards are infrastructure,
not permission to add custom assertions. Inspect all jobs and local actions for disguised checks.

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
