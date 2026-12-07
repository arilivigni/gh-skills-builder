---
description: "Guidance for building and maintaining GitHub Skills-style exercise repositories."
---

# GitHub Skills exercise repository guidance

Use these instructions when working in a repository that implements a self-paced GitHub Skills-style exercise.

## Exercise model

- Design for one clear learner outcome per exercise.
- Use at most 5 steps, a single issue, a 30-60 minute target and an easy first success.
- Keep the learner journey issue-driven: one start issue, step comments, validation feedback and completion.
- Every learner action should have visible feedback and a recoverable next step.
- Prefer small, verifiable steps over long open-ended tasks.
- Use only allowlisted grading actions: toolkit `file-exists`, `wait-for-workflow`,
  `repository-elapsed-time`, and `skills/action-keyphrase-checker`. State what they actually prove.
- Unsupported assertions are UNGRADED / None unless an exact user-approved exception is recorded in the
  outline. Never invent custom grading scripts or hide them in local actions/event filters.

## Lifecycle boundaries

- Bootstrap checks `gh api user --jq .login` and the selected repository owner before writing. Allow the
  authenticated user's own handle or a permitted organization with explicit target approval. Verify
  organization creation permission for new targets and admin/push permission for existing ones; stop on
  false/unknown permissions. Refuse `github`, `skills` and another user's account. For remote-less content,
  confirm the exact personal or organization target before writing.
- Bootstrap owns repository creation and the initial push, with explicit target, visibility and push
  authorization. Local-first authoring may be followed by remote creation/push in bootstrap; an explicit
  local-only request defers that setup, not its ownership to publish. Disable Actions before pushing.
- Use the plugin's bundled interview protocol; facts are looked up, decisions are numbered questions with
  recommendations that "yes" accepts. No personal interview skill is required.
- Publish never creates a repository or performs the initial push. Ask destination first: private transfer
  to `skills`, transfer to another organization, private-to-public release where the existing repository
  resides, or legacy already-private `skills` finalization. Never create in `skills` or start in `github/skills`.
- Recommend private transfer of the existing repository to the GitHub `skills` organization by default;
  offer another destination organization or public release in place. Keeping it private without transfer
  is also valid. Never treat the default recommendation as authorization.
- Public release needs explicit approval of the private-to-public change and exposure review of content,
  history and repository-associated data. Preserve owner/name. Never make a `skills` repository public.
- For `skills`, verify repository-creation permission, prepare settings and badge before transfer, keep the
  name unchanged, re-check template/workflow/badge/toolkit state afterward and stop at private.
- Default review is report-only. Live testing is opt-in in a private personal throwaway copy, with per-step
  action consent, a manifest of created artifacts, and an explicit cleanup prompt defaulting to keep.
  Never delete the exercise repository or anything the run did not create.
- Lint/spell configs stay in the plugin references. Use installed tools with CLI config flags; missing
  tools are skipped. Do not copy configs or install dependencies in repositories learners copy.

## Repository conventions

- Keep learner-facing Markdown in predictable locations such as `.github/steps/`, `.github/markdown-templates/`, or `docs/`.
- Keep exercise automation inline in `.github/workflows/`; use toolkit start/find/finish reusable
  workflows. No local grading actions except exact recorded user-approved exceptions.
- Document the exercise goal, audience, estimated duration, prerequisites, and reset/retry behavior in `README.md`.
- Include a maintainer-facing test or validation guide for checking the exercise before release.
- Keep step and workflow naming aligned (`N-step.md`, `N-step.yml`, workflow name `Step N`) unless the repository already uses a different consistent convention.
- Every step workflow, including the last, is `N-step.yml`. Mark only the final one, as
  `name: Step N # Last step of the exercise`. The review content is `.github/steps/x-review.md` with no
  number.
- The README's `### How to start this exercise` section has exactly one Copy Exercise badge, copied unchanged
  from the [`skills/exercise-template` README](https://github.com/skills/exercise-template/blob/main/README.md)
  except for its link parameters: `template_owner`, `template_name`, `name=skills-<template_name>`, and
  `description=Exercise:+<Title>`. Keep `visibility=public` unless the exercise itself is private.
- The README ends with a `---` rule and a footer line:
  `&copy; <year> <holder> &bull; [Code of Conduct](https://www.contributor-covenant.org/version/2/1/code_of_conduct/code_of_conduct.md) &bull; [MIT License](https://gh.io/mit)`,
  with the year and holder from `LICENSE`.
- Feedback templates come from `skills/exercise-toolkit` and are consumed by checking the toolkit out into the
  workspace. Do not copy them into the exercise repository. Create local `.github/markdown-templates/` files
  only for exercise-specific copy with no toolkit equivalent.
- Pin every action and reusable workflow. Use one `skills/exercise-toolkit` release tag across the whole
  repository; the current default is `v0.9.3`. Never use `@main`, and never pin a draft or prerelease, whose
  git tag does not exist.

## Step and workflow patterns

- Every step file opens with `## Step N: <title>`, then has exactly one `### 📖 Theory:` heading with real
  awareness-level content and at least one activity heading with numbered instructions. A step missing
  either is incomplete.
- Keep `Theory` concise and directly tied to the activities in the same step. Put supporting detail in
  `####` subsections, such as `#### References`, instead of more `###` sections.
- Use `### ⌨️ Activity: <title>` for a lone activity. When a step has several, number them
  `### ⌨️ Activity 1: <title>`, `### ⌨️ Activity 2: <title>`, and so on. Never mix the two forms, and use the
  ⌨️ emoji, not `:keyboard:`.
- Activity instructions should be numbered, action-oriented, and resilient to common mistakes. Number every
  item `1.` and indent everything that belongs to an item three spaces, so callouts, images, and code blocks
  do not restart the list.
- Follow each activity with its own `Having trouble? 🤷` details block with recovery hints for that activity.
- End the step's final activity with the action that triggers validation, then
  `1. Wait a moment for Mona to check your work, provide feedback, and share the next lesson.`
- Use `{{ name }}` template variables only in step files whose posting workflow step passes `name` in
  `vars:`. In those files, wrap literal `${{ ... }}` snippets in `{% raw %}` and `{% endraw %}`.
- For transitions, define both the GitHub event trigger and the grading/feedback check.
- Prefer step workflow shape: `find_exercise`, optional `check_step_work`, then `post_next_step_content`.
- If a grading job exists, gate transition on it and return actionable feedback on failure. Every check uses
  `continue-on-error: true` with a matching `results_table` row, and the job closes with
  `if: contains(steps.*.outcome, 'failure')` and `exit 1`. Use START/END practical-check markers and the
  toolkit's `step-results-table.md`, with `GrantBirki/comment` for feedback.
- For wait-for-workflow and elapsed-time checks, use action-specific output predicates in results rows
  and negate those same predicates in the final failure condition. A polling action's success does not
  prove the learner workflow succeeded; inspect `outputs.conclusion`. Age checks use numeric
  `outputs.minutes` against the approved limit, guarded against missing outputs.
- All source-template workflows are disabled before publishing. In learner copies Step 0 initializes
  workflow state, then each intermediate step disables itself and enables the next; the final only disables itself.
- Keep start `push` enabled and `if: !github.event.repository.is_template`. Use the contract's start paths.
  Push-based learner steps on `main` require narrow `paths` and the contract's `github.event.created`
  initialization guard. Never use `github.run_number != 1`: the first run may be a legitimate learner
  action. Never apply the branch-creation exclusion to Step 0.
- Use present tense, "repository" instead of "repo", and friendly, casual, active feedback. Official
  learning references only: docs.github.com, learn.github.com, github.blog/changelog and GitHub Blog,
  and code.visualstudio.com/docs.

## Activity block conventions

Inside an activity, every Copilot prompt and every terminal command uses a badge-led blockquote: the badge
line, a bare `>` line, then the fenced block, all inside one blockquote with no blank line, indented three
spaces under its numbered list item. Use the badge URLs verbatim and keep the alt text `Static Badge`.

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

## Workflow safety

- Use least-privilege `permissions` in every workflow.
- Keep template/copy bootstrap workflows from overwriting learner or maintainer edits after the first setup run.
- Avoid hardcoded repository-owner URLs in source content; render repository-specific links at runtime where possible.
- If a workflow posts issue comments, keep comment markers stable so feedback can be updated instead of duplicated.

## Review mindset

Before considering an exercise ready, verify:

- The start path works in a newly created repository.
- Every step has a Theory block with real content and at least one activity, and every activity has its own
  `Having trouble? 🤷` block.
- Each step tells the learner what to do, why it matters, and how to recover from common mistakes.
- Validation fails helpfully before it passes.
- Completion closes or marks the learning loop clearly.
- No placeholder text remains anywhere in `README.md` or `.github/`: not only `replace-me`, but bare
  skeleton tokens (`OWNER`, `REPO`, `ORG`, `TITLE`, `FEATURE`, `VISIBILITY`) and bracketed slots such as
  `[Step name]`.
- Images, links, and code snippets render correctly in GitHub.
- The README Copy Exercise badge uses the correct `template_owner` and `template_name`, and the README ends
  with the `&copy;` footer.
- A final learner-role sanity pass identifies unstated assumptions and places a learner might give up.

Severity: **BLOCKING** for unapproved custom checks, mixed/unpinned toolkit refs, an unapproved/prohibited
build owner or failed permission checks before publish, or a wrong Copy Exercise owner. A permitted
organization is not a blocking finding merely because it differs from the authenticated login.
**IMPORTANT** for more than 5 steps/one issue, a difficult
first step, tone/format violations or missing settings. **ADVISORY** for lint/spell results and duration
outside 30-60 minutes. Approved exceptions remain disclosed, not silently waived.
