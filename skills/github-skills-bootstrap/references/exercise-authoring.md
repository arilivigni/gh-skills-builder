# Exercise authoring guidance

Adapted from `skills/exercise-creator` at `0cd52d0c2abc1296945258c2c662eb82a5e6b328`.
Sources: exercise, exercise-step, exercise-workflow, step-formatting and transition-triggers in
`docs/reference/`, and outline, step-content, step-workflows and code-style instructions.
Provenance and MIT license: [snapshot manifest](../../github-skills-orchestrate/references/exercise-creator-snapshot.json).
This is a selected snapshot; the local template contract and check policy resolve upstream inconsistencies.

## Limits and learning design

- At most 5 steps, a single issue, and a 30-60 minute target. Split larger topics into separate exercises.
- Make the first step easy so the learner builds confidence.
- Teach one new skill; use prerequisites rather than expanding into unrelated topics.
- Each step builds on the last: brief story if useful, awareness-level Theory, then practical Activity.
- Keep each activity focused on one result. Explicitly describe tool or tab changes.
- Keep lists to two levels. If more nesting seems necessary, split the activity.
- An ungraded step is fine when checking would not provide useful recovery feedback.

## Content and tone

- Use present tense, direct instructions, and "repository", not "repo", in learner-facing prose.
- Feedback is friendly, casual, active, polite and encouraging. Emoji support a positive tone, not noise.
- Explain acronyms and avoid jargon or volatile quotas. Introduce concepts rather than copying the Docs.
- Use only official learning references: `docs.github.com`, `learn.github.com`, `github.blog`
  (including `/changelog`), and `code.visualstudio.com/docs`. Source attribution, action identifiers,
  licensing links and the exercise's own repository links are not learning-reference substitutions.
- Link relevant terms naturally; keep 1-3 supporting references per step.
- Describe the location before asking for a click. Bold UI labels and use backticks for values.
- Keep sample code simple, realistic and runnable; avoid unrelated production complexity.

## Formatting

- Keep a blank line between numbered instructions; indent all nested content three spaces.
- Use the contract's canonical badges, not the upstream catalog of alternate badges.
- Use alerts sparingly. Outside lists, left-align GitHub alerts. Inside numbered instructions, prefer an
  indented emoji blockquote (`> 💡 **Tip:** ...`, `> ❕ **Important:** ...`, `> ⚠️ **Warning:** ...`)
  when the renderer cannot display a nested alert; never restart the list at column zero.
- Give each activity its own collapsible recovery block. Use a longer collapsible tip for detailed help.
- Exercise-specific images live in `.github/images`, use relative paths, descriptive alt text and a size
  attribute. Canonical badges and supplied review artwork follow the
  [contract's image exceptions](exercise-template-contract.md#images-and-callouts).
- Keep diagrams editable (Mermaid or `.drawio.svg`), not screenshots of diagrams.
- When a posting step passes `vars:`, wrap literal Actions `${{ ... }}` in `{% raw %}` / `{% endraw %}`.
  Without `vars:`, raw tags display literally; follow the contract's template-variable rules.

## Workflow conventions

Use numeric filename prefixes and `name: Step N`; the final workflow posts `x-review.md`.
Use only the toolkit start/find/finish reusable workflows; grading and transitions stay inline.
Follow `find_exercise`, optional `check_step_work`, and transition jobs in the contract.
Grading uses the [check policy](check-policy.md), not improvised scripts. Use `GrantBirki/comment`
for comments and toolkit Markdown templates for feedback.

Every push-based learner step on `main` requires a narrow `paths` filter. Also protect initialization on
the first job using `github.event_name != 'push' || github.ref != 'refs/heads/main' || !github.event.created`.
This excludes only creation of the default branch, not the first legitimate learner event. A PR event
and a normal push remain eligible even if that workflow has never run before. Never use
`github.run_number != 1` as a readiness signal: counters are per workflow, not per exercise.
Use the toolkit's single-issue discovery and enable/disable chain for step state. Do not put the branch
creation guard on Step 0: it deliberately keeps `push` enabled with
`if: !github.event.repository.is_template` and the contract's start paths.
The skeletons assume `main`. For another approved default branch, align the exercise trigger filters,
checkout refs, initialization guards and learner instructions before pushing; keep toolkit refs pinned.

## Transition table

| Learner activity | Event | Scope and grading intent |
| --- | --- | --- |
| Creates or edits a file | `push` | Narrow `paths`; file-exists or keyphrase check |
| Submits or merges a change | `pull_request` | Scope branches/types; merged state when required |
| Publishes a package | `registry_package` | Scope package activity; ungraded unless allowlist suffices |
| Builds a Pages site | `page_build` | Event is a transition, not proof of content correctness |
| Updates the exercise issue | `issues` | Filter activity type and the single exercise issue |
| Supplies an answer or resource URL | `issue_comment` | Filter actor and exercise issue; ignore bot feedback to avoid loops |
| Runs a workflow | `workflow_run` | Scope workflow and completion; never execute untrusted code with write credentials |
| Creates a release | `release` | Scope activity type; do not imply content grading |
| No natural event | `workflow_dispatch` or `issue_comment` | Document the explicit learner action |

An event alone is not a grading check. Unsupported assertions are UNGRADED unless the user approves and
records a specific exception; event filters must not smuggle in a custom grader.
