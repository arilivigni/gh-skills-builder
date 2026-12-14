---
name: github-skills-bootstrap
description: "Create a GitHub Skills exercise and its repository in the authenticated user's own handle or a permitted organization from an approved outline, including local-first authoring followed by an authorized push. Use for repository creation, exercise files, step Markdown, workflows or starter content; verify the selected owner and permissions before writing."
---

# Bootstrap GitHub Skills exercise

Use this skill when an outline is approved and the user wants repository creation, content or automation.
Bootstrap owns repository creation and the initial push; publish only operates on an existing repository.

> [!IMPORTANT]
> Read `references/exercise-template-contract.md` before writing files. It holds the exact file names,
> workflow skeletons, reusable workflow inputs and outputs, action pins, chaining rules, and Markdown
> skeletons implemented by `skills/exercise-template` and `skills/exercise-toolkit`. Also read the bundled
> [authoring guidance](references/exercise-authoring.md) and [check policy](references/check-policy.md).
> Existing conventions never override the build-owner preflight or allowlist/exception policy.

## Build-owner preflight

Before writing **any** exercise content, resolve `gh api user --jq .login`. For an existing target, resolve
its actual owner with `gh repo view OWNER/NAME --json name,owner,url`. For a new target, confirm the exact
intended `OWNER/NAME` and check availability without creating it. Resolve the owner's account type and
compare logins case-insensitively; do not infer identity from Git config.

Bootstrap supports the authenticated user's **own handle or a permitted organization** explicitly
selected by the user. Apply the [repository setup ownership checks](references/repository-setup.md#owner-and-permission-checks):
verify organization creation permission for a new target, or admin and push permission for an existing
target. Membership alone is not permission. If authentication, ownership, permissions or target
availability cannot be verified, stop before writing or mutating a remote.

Hard stop for `github` and `skills`, and for another person's account. **No override flag.**
Do not write files, create repositories, push, or bypass a permission failure for these targets.
A future `skills` destination is not the build owner; organization authoring elsewhere is supported.

For a directory without a remote, require an explicitly confirmed `OWNER/NAME` target satisfying these
checks, record it in the outline, and check it again before later rounds. Local-first
authoring is supported: build locally, then create the remote and push in this bootstrap phase with
explicit authorization. A local-only request does not authorize creation or push; report the remote
handoff as pending until the user resumes bootstrap. For legacy private repositories already in `skills`,
only the publish finalization path is available; bootstrap still refuses.

## Preconditions

Do not start until you have:

1. An approved outline. If none exists, run `github-skills-outline` first.
2. A step-by-step journey where **every step has exactly one Theory block and one or more Activity blocks**,
   with each activity's troubleshooting tips planned.
3. A decision for each step on whether it is graded and what the grading check asserts.
4. An approved exercise title and repository name from the outline's Exercise identity section.
5. A verified personal or permitted organization build owner, at most 5 steps, a single issue, an easy
   first step and a 30-60 minute target. Resolve oversized designs through outline, not by quietly adding steps.

Use the short bootstrap interview in the `github-skills-orchestrate` skill's bundled
`references/interview-protocol.md` only for unresolved choices: owner, local-first or remote-first setup,
creation/push authorization, toolkit tag, graded steps and exact approved exceptions. Recommend private
authoring; preserve an existing repository's visibility. Use numbered questions with recommendations
that "yes" accepts; look up facts rather than asking for them.

If the outline is missing a Theory or an Activity for any step, or has no approved title and repository
name, stop and resolve it with the user. Do not invent filler content or pick a name on the user's behalf.

## Inspect the workspace and selected target

Before editing, identify existing conventions:

- Where learner steps live.
- How workflows create issues, post comments, and validate progress.
- Which `skills/exercise-toolkit` ref the repository already pins.
- Whether reusable local actions or scripts already render Markdown templates.
- Existing test commands or workflow harnesses.
- Whether the directory is already inside a Git repository, which files are uncommitted, and where each
  remote points. Never initialize or push an enclosing, unrelated repository as the exercise.

Reuse established patterns that satisfy the check policy. Keep learner-facing copy concise, encouraging,
present-tense and action-oriented, and maintainer-facing logic explicit and testable. Use "repository",
not "repo", in learner prose. Do not add local grading actions or custom validation scripts.
Do not overwrite learner or maintainer edits after bootstrap unless the user explicitly requests regeneration.

## Repository shell (first action)

Before writing any step or workflow, create the repository shell. It locks in the approved identity and
gives later rounds and resumption a durable record of the outline:

1. Save the approved outline verbatim to `.github/exercise-outline.md`. If the target repository already
   stores its outline elsewhere, reuse that location and say so.
2. Write `README.md` from the contract's README skeleton, filling the title, one-line summary, and Welcome
   block from the outline.
3. Fill the Copy Exercise badge from the Exercise identity, following the contract's Copy Exercise badge
   rules. Keep the badge markup and image exactly as the skeleton has them and change only the link:
   `template_name` is the approved repository name, `name` is `skills-<repository name>`, and `description`
   is `Exercise:+` followed by the approved title with words joined by `+`. Use the verified
   build owner for `template_owner`, not a future transfer destination. Publish rewrites it before
   a transfer.
4. End the README with the skeleton's footer, using the year and copyright holder from the `LICENSE`
   copyright line, or the current year when that line has none. For a new standalone repository without a
   `LICENSE`, first create the MIT `LICENSE` with the copyright holder named in the outline's Exercise
   identity, or one the user confirms. If the holder is still undecided, do not create `LICENSE`; leave the
   footer's `(replace-me: copyright holder)` slot and report it.

Create the GitHub repository and push only under the
[repository setup procedure](references/repository-setup.md), with explicit authorization naming
`OWNER/NAME`, visibility, files and branch. Outline approval alone is not permission to create or push.
For local-first work, finish the local build and checks before the initial push. For remote-first work,
create the empty target after the identity checks and authorization, then build locally and push.
Neither mode transfers ownership or changes an existing repository from private to public.

## Build order

Work in this order so each file can reference something that already exists:

1. Repository shell — `.github/exercise-outline.md` and the `README.md` stub described above.
2. `README.md` — complete the objectives, start path, and troubleshooting details.
3. `.github/steps/N-step.md` for every step.
4. `.github/steps/x-review.md`.
5. `.github/workflows/0-start-exercise.yml`.
6. `.github/workflows/N-step.yml` for each intermediate step.
7. The final `.github/workflows/N-step.yml`, named `Step N # Last step of the exercise`, which posts the
   review.
8. Inline grading jobs using only allowlisted checks or exact recorded, approved implementations.
9. Maintainer validation notes.

## Required file set

| File | Required |
| --- | --- |
| `.github/exercise-outline.md` | always, unless the repository already records the outline elsewhere |
| `README.md` | always |
| `.github/steps/N-step.md` | one per step |
| `.github/steps/x-review.md` | always |
| `.github/workflows/0-start-exercise.yml` | always |
| `.github/workflows/N-step.yml` | one per step; the final one is named `Step N # Last step of the exercise` |
| `.github/images/` | when the exercise uses images |
| `LICENSE`, `.gitignore` | for a new standalone exercise repository |

## Markdown templates

Feedback templates come from `skills/exercise-toolkit` and are consumed by checking the toolkit out into the
workspace:

```yaml
- name: Get response templates
  uses: actions/checkout@v6
  with:
    repository: skills/exercise-toolkit
    path: exercise-toolkit
    ref: v0.9.3
```

Do not copy toolkit templates into the exercise repository. Create a local `.github/markdown-templates/`
directory only for exercise-specific copy that has no toolkit equivalent.

## Toolkit version check

The default toolkit ref is `v0.9.3`. When creating a new exercise, check whether a newer release exists and
ask the user whether to adopt it:

> ![Static Badge](https://img.shields.io/badge/Terminal-text?logo=gnometerminal&labelColor=0969da&color=ddf4ff)
>
> ```bash
> gh api repos/skills/exercise-toolkit/releases/latest --jq .tag_name
> ```

If the latest published release is newer than `v0.9.3`, ask the user before changing anything, then apply
their answer to every toolkit reference in the repository.

> [!WARNING]
> Never pin a draft or prerelease. A draft release appears in the releases API but **its git tag does not
> exist**, so `uses: ...@<tag>` fails to resolve and every workflow breaks. Use `releases/latest`, which
> excludes drafts, and confirm the tag resolves with
> `gh api repos/skills/exercise-toolkit/git/ref/tags/TAG` before pinning it.

## Workflow structure expectations

Follow the standard inline job shape from the contract reference. The toolkit has only start/find/finish
reusable workflows; do not invent reusable grading or transition workflows.

- `find_exercise` to locate the learner issue and its number/URL.
- optional `check_step_work` for grading and targeted feedback.
- `post_next_step_content` for transition behavior.

If `check_step_work` is present, include it in `post_next_step_content.needs`. If you remove it, reduce
`needs` back to `[find_exercise]`.

Use only the four allowlisted actions in [check policy](references/check-policy.md).
For any unsupported assertion, mark the step UNGRADED unless a specific user-approved exception is recorded
in the outline. Bootstrap never invents custom grading scripts, even for an exception: obtain the exact
user-supplied or separately approved implementation first. Wrap practical checks and the results table in
`# START: Check practical exercise` / `# END: Check practical exercise` markers. Use `GrantBirki/comment`
for comments.

## Workflow design guidance

- Use least-privilege `permissions` per the contract reference matrix. Grant them per job, not workflow-wide:
  set `permissions: {}` at the workflow level so the learner-triggered grading job does not inherit
  `actions: write` from the job that toggles workflows.
- Pin every action and reusable workflow. Use one `skills/exercise-toolkit` ref across the whole repository;
  the default is `v0.9.3`. Never pin a draft release, whose tag does not exist.
- Disable source-template workflows after the bootstrap push and re-check them at publish. A fresh learner copy runs Step 0, which
  initializes numbered workflows to disabled and enables Step 1; each step then enables the next.
- Guard the start workflow with `if: !github.event.repository.is_template` and keep `push` enabled.
  Keep the contract's start `paths` filter; never add a first-run exclusion to Step 0.
- Align exercise trigger branch filters, checkout refs and initialization guards with the approved
  default branch before pushing. The skeletons use `main`; adapt exercise branch references, not
  toolkit release tags, when the approved default is different.
- Make check workflows fail helpfully before they pass. Every check uses `continue-on-error: true` and a row
  in the `step-results-table.md` `results_table`, with a stable `id` and a closing
  `if: contains(steps.*.outcome, 'failure')` failure step. For wait/elapsed-time checks, use the shared
  action-specific output predicate in the results row and add its negation to the final failure condition.
  A successful polling action does not prove that the learner workflow succeeded.
- Update the existing feedback comment via `peter-evans/find-comment` rather than posting duplicates. Always
  scope the lookup with `comment-author` and the contract's `body-regex` for watching/checking/current-step
  results, so failed attempts can be retried. A bare `direction: last` returns whatever was
  posted most recently, so `edit-mode: replace` can overwrite a learner's own comment.
- Avoid hardcoded repository-specific URLs in source Markdown; render them at runtime.
- Prevent one-shot bootstrap workflows from overwriting legitimate later edits.
- Every push-based learner step on `main` requires a narrow `paths` filter and the contract's
  `github.event.created` initialization guard. Never use `github.run_number != 1`: a workflow's first run
  may be the learner's first legitimate action. Use issue discovery and the enable/disable chain for
  step state, and the transition table to choose events and prevent bot-comment loops.
- Ensure the last step finishes the exercise instead of enabling a non-existent next step. Name its
  workflow `N-step.yml` like every other step, not `N-last-step.yml`, and mark only its name line:
  `name: Step N # Last step of the exercise`.

Check the first-run path and fail/pass logic locally; record live behavior as unverified unless an
explicitly authorized review test provides evidence. Finish the single issue with the toolkit; never open
a second lesson issue.

## Step and activity requirements

Build every step from the contract's step skeletons and its Step and activity rules, so learners meet the
same rhythm in every step. Every `.github/steps/N-step.md` contains, in this order:

1. One `## Step N: <title>` heading, where `N` matches the filename number.
1. Optionally, a short story, scenario, or image that sets up the step.
1. Exactly one `### 📖 Theory: <title>` heading followed by real awareness-level content. Put supporting
   detail in `####` subsections, such as `#### References`, instead of adding more `###` sections.
1. The activities the outline lists for the step, each with numbered instructions:
   - one activity: `### ⌨️ Activity: <title>`,
   - two or more: `### ⌨️ Activity 1: <title>`, `### ⌨️ Activity 2: <title>`, and so on, numbered from 1
     with no gaps.
1. A `Having trouble? 🤷` `<details>` block directly after **each** activity, with hints for that activity.

Write every activity the same way:

- Use the ⌨️ emoji, never `:keyboard:`. Never number a lone activity or mix the two heading forms in a step.
- Start a new activity when the learner switches tools or produces a separate result.
- Number every instruction `1.` and indent everything that belongs to it three spaces: extra paragraphs,
  images, callouts, code blocks, and badge-led blockquotes. A line at column 0 ends the list.
- End the step's final activity with the action that triggers validation, then this instruction:
  `1. Wait a moment for Mona to check your work, provide feedback, and share the next lesson.`
- A stretch goal or other `<details>` block can follow an activity's `Having trouble? 🤷` block, but never
  replaces it.

Write `.github/steps/x-review.md` from the contract's review skeleton: a `## Review` heading, a recap of what
the learner accomplished, and `### What's next?` as the last section.

## Activity block conventions

Inside an activity, every Copilot prompt and every terminal command uses a badge-led blockquote: the badge
line, a bare `>` line, then the fenced block, all inside one blockquote with no blank line, indented three
spaces under its numbered list item. Put only what the learner sends or runs inside the fence. Use the badge
URLs verbatim and keep the alt text `Static Badge`.

Choose the badge by where the learner types the text:

| The learner types it into | Badge | Fence language |
| --- | --- | --- |
| Copilot Chat, the Copilot app, or an IDE | Prompt | `prompt` |
| A Copilot CLI session, including slash commands such as `/login` | CLI Prompt | `prompt` |
| A shell, including the command that starts a Copilot CLI session | Terminal | `bash` |

Copilot Chat, app, or IDE prompt:

```markdown
1. Ask Copilot Chat to summarize the change.

   > ![Static Badge](https://img.shields.io/badge/Prompt-text?style=for-the-badge&logo=github-copilot&logoColor=white&labelColor=purple&color=purple)
   >
   > ```prompt
   > Summarize the changes in this pull request.
   > ```
```

Copilot CLI prompt:

```markdown
1. Run the prompt with Copilot CLI.

   > ![Static Badge](https://img.shields.io/badge/CLI-Prompt-text?style=flat-square&logo=github-copilot&labelColor=8250df&color=fbefff)
   >
   > ```prompt
   > Explain what this workflow does.
   > ```
```

Terminal command:

```markdown
1. Run the command.

   > ![Static Badge](https://img.shields.io/badge/Terminal-text?logo=gnometerminal&labelColor=0969da&color=ddf4ff)
   >
   > ```bash
   > gh repo view
   > ```
```

## Template variables

`GrantBirki/comment` renders a step file as a Nunjucks template only when the workflow step that posts it
passes `vars:`. `0-start-exercise.yml` passes `login` and `full_repo_name` with step 1, so step 1 can use
`{{ login }}` and `{{ full_repo_name }}`. Later steps and the review are posted without `vars:`, so double
braces there reach the learner literally.

- Add a `vars:` entry to the posting step wherever a step file uses a variable, and pass every name it uses.
- In a step file posted with `vars:`, wrap literal `${{ ... }}` expressions, such as workflow snippets, in
  `{% raw %}` and `{% endraw %}`.

## Content formatting conventions

- Store exercise-specific images in `.github/images` and reference them with a relative path such as
  `../images/inspectocat.png`, with meaningful alt text. Canonical badges and supplied review artwork
  follow the [contract's image exceptions](references/exercise-template-contract.md#images-and-callouts).
- Keep GitHub callouts left-justified (no indentation) when they are not nested in a list item. Inside an
  activity's numbered list, indent a callout three spaces under its item, because a left-justified callout
  ends the list.
- Use this exact style:

> [!NOTE]
> This is a note

> [!IMPORTANT]
> This is an important item to be aware of for this exercise

> [!TIP]
> It is a good idea and recommended to do this tip

## Completion gates

Do not report the bootstrap as done until all of these hold:

1. No placeholder text remains in `README.md` or `.github/` — not only `replace-me`, but also bare skeleton
   tokens (`OWNER`, `REPO`, `ORG`, `TITLE`, `FEATURE`, `VISIBILITY`) and bracketed slots such as
   `[Step name]` or `[Action]`.
2. Every step file follows the step anatomy: `## Step N:` comes first, then exactly one Theory heading with
   content and no other `###` sections besides activities. A step has either one `### ⌨️ Activity:` or
   activities numbered from `### ⌨️ Activity 1:` with no gaps. Each activity has `1.`-numbered instructions
   that no column-0 line splits, and its own `Having trouble? 🤷` block. The final activity ends with the Mona
   instruction.
3. Every prompt and command badge is one of the three canonical badges, with alt text `Static Badge`, and
   sits in a single blockquote with a bare `>` line and a `prompt` fence (Prompt, CLI Prompt) or a `bash`
   fence (Terminal).
4. Template variables render: step files posted without `vars:` contain no `{{ name }}` variables or
   `{% %}` tags, and step files posted with `vars:` use only the names passed and wrap literal `${{ }}`
   expressions in raw tags.
5. Required files exist (`README.md`, `.github/steps/x-review.md`, `.github/workflows/0-start-exercise.yml`),
   there is at least one numbered step, and step content and step workflows line up by number. Every step
   workflow is `N-step.yml` declaring `name: Step N`, and only the workflow for the highest step is marked
   `# Last step of the exercise`.
6. Every `gh workflow enable "Step N"` names a workflow that exists, and the final workflow enables nothing.
7. Every `STEP_N_FILE` value points at step `N`'s own file, every `REVIEW_FILE` value points at
   `.github/steps/x-review.md`, and the final workflow references `REVIEW_FILE`.
8. Every `skills/exercise-toolkit` reference uses the same pinned tag, that tag exists, and no toolkit
   checkout is unpinned.
9. Every workflow sets `permissions: {}` and grants permissions per job, and the grading job holds neither
   `actions: write` nor `contents: write`. `post_next_step_content.needs` includes `check_step_work` when
   that job exists, and does not reference it when it does not.
10. All workflow YAML parses.
11. The README has exactly one Copy Exercise badge, under `### How to start this exercise`. It uses the
    canonical image and links to `https://github.com/new` with `owner=%40me`, `name=skills-<template_name>`,
    `description=Exercise:+<Title>`, and `visibility` matching the actual or approved initial repository
    visibility, including `private` during authoring. The README ends with a `---` rule and the `&copy;`
    footer, whose year matches the `LICENSE` copyright year.
12. The README title matches the approved exercise title, and the badge's `template_owner` and
    `template_name` are the verified build owner and approved repository name until publish.
13. The start workflow keeps `push` enabled and the `is_template` guard. The advertised "copy and wait"
    start path must have an event behind it.
14. Check actions obey the allowlist; every exception has exact recorded user approval. No invented custom
    grading scripts, extra issues, or more than 5 steps are introduced.
15. If remote setup was authorized, verify the selected repository URL/ID, approved commit and branch,
    visibility, template flag and disabled workflows. A local-only build may complete its file checks,
    but must report remote setup as deferred; it is not ready for publish until bootstrap pushes it.

The contract reference includes a copy-ready command block that mechanically verifies gates 1 through 11.
Gates 12 and 13 are judgement calls and need a human read.

## Report back

When the build round finishes, tell the user:

- the files created or changed,
- local-only or remote-backed state, the verified repository URL/ID and pushed commit when applicable,
- which steps are graded and what each grading check asserts,
- anything you had to decide on their behalf,
- what to review first,
- which completion gates pass and which do not.

Then stop and wait for approval or change requests before starting another round.
