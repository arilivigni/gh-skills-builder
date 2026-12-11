---
name: github-skills-publish
description: "Publish an existing GitHub Skills exercise by transferring it to skills or another organization, or making it public where it resides. Use for publication planning, release readiness, final checklists, release copy and validation evidence; repository creation and the initial push belong to bootstrap."
---

# Publish GitHub Skills exercise

Use this skill for final release preparation after an exercise has been built, pushed and reviewed.
**Publish never creates a repository or performs the initial push.** If the exercise is local-only,
stop publication and return to bootstrap for authorized remote creation/push, then obtain review sign-off.
Later source-only preparation commits are permitted when explicitly authorized.

## Publication workflow

1. **Ask destination FIRST**, before preparing a transfer or visibility change:
   - **A (recommended default): Transfer my existing repository to the GitHub `skills` organization**
     as PRIVATE, with its name unchanged.
   - **B: Transfer to another destination organization.** Existing org-to-org transfers remain supported.
   - **C: Legacy: already a private repository in `skills`**, finalize questions only.
   - **D: Make the existing private repository public where it currently resides**, without transfer.
     This may be a personal account or another organization, but never `skills`.
   Offer A by default unless the user already chose a destination. Ask "Shall I prepare a private
   transfer of `OWNER/REPO` to `skills/REPO` (recommended), or would you like another destination
   organization or to make the existing repository public where it is?" Look up the actual source first.
   Keeping it private without transfer is also valid: provide readiness notes without mutation.
   The GitHub Skills organization is `skills`, not the repository-style string `github/skills`. The recommendation is
   neither permission to transfer nor permission to make anything public.
2. Confirm the approved outline, existing repository identity, pushed commit and review sign-off.
   A bootstrap source may be in the authenticated user's own handle or a permitted organization.
   Verify the approved source owner and current admin/push permission; do not require personal ownership
   for an authorized organizational source. Existing published repositories do not need a new bootstrap
   merely to transfer or change visibility.
3. Confirm learner-flow evidence, workflow safety, images, links, badges and remaining risks.
4. Prepare release/contribution copy and the [settings handoff](references/repository-settings.md).
   Preparing notes is not authorization to push, transfer or change visibility.

## If publishing a repository is requested

> [!IMPORTANT]
> Never publish or transfer without explicit authorization that names the target owner and repository.
> Never create anything new in `skills` and never start in `github/skills`. The `skills` destination is
> a private transfer of an existing personal or organizational source, not a new-repository command.

Use the approved name from `.github/exercise-outline.md` as a proposal, not authorization. Resolve
`gh api user --jq .login` and the actual repository owner/ID, admin permissions, visibility and template
state. Require explicit permission for source preparation as well as transfer. Stop on unknown permissions.

### Path A: contribute to skills by PRIVATE transfer

1. Require an existing, pushed personal or organizational source with explicit source-owner authorization
   and verified source admin/push access. An organizational source does not need to be moved into the
   personal handle first. Local-only content returns to bootstrap; do not create or initially push it
   here. Keep the name unchanged. If already in `skills`, use C, not a transfer to the same owner.
2. **Before transfer preparation**, check source admin access, no name collision
   in `skills`, and permission to create repositories in `skills`:

   ```bash
   gh api graphql -f query='query { organization(login:"skills") { viewerCanCreateRepositories } }'
   ```

   Membership alone is not sufficient. If the result is false, unknown, or private repository creation is
   restricted by organization/enterprise policy, **stop**. Ask a `skills` org owner to grant the required
   repository-creation permission or handle the transfer with the source owner. Do not probe by creating
   a repository, switch accounts, or bypass a permission failure. A 404 alone is not proof of no collision
   when visibility/access is uncertain; obtain owner confirmation.
3. Record the source repository ID and workflow states. Confirm **private** visibility explicitly. If
   already public, explain the impact of making it private and obtain specific approval first; verify the
   change before transfer. A later visibility change does not undo prior public exposure.
4. Disable Actions before any push. Apply author-level settings from the bundled checklist **before
   transfer**: template on; wikis, discussions and projects off; squash-merge only; auto-delete head
   branches. Keep rulesets, teams, Dependabot/Copilot Autofix and DRI admin for the maintainer handoff.
5. **Before transfer**, rewrite README `template_owner=skills`, retain `template_name` and
   `name=skills-<repository>`, and set badge `visibility=private`. Fix absolute links that would break and
   finalize the license/footer. Commit and push all approved preparation while still in the existing
   source. Do not require a post-transfer content commit. If transfer is abandoned, report the temporarily
   mismatched badge and obtain approval before restoring it.
6. Enumerate **all workflows**, disable each by ID, and only then re-enable repository Actions. Verify
   every source workflow (including Step 0) remains disabled. Source-template workflow state is separate
   from generated learner-copy state; do not enable Step 0 in the template.
7. Reconfirm exact `OWNER/REPO` to `skills/REPO`, PRIVATE visibility and unchanged name, then transfer:

   ```bash
   gh api -X POST repos/OWNER/REPO/transfer -f new_owner=skills
   ```

   An accepted request is not a completed transfer. Use bounded read-only checks until the API returns
   the same repository ID under `skills/REPO`; if pending/uncertain, report it and never blindly resubmit.
8. Perform all [post-transfer checks](#post-transfer-checks). **STOP at private**. Making it public is for
   `skills` maintainers, not this skill. Provide the handoff and any unresolved permission/settings gaps.

### Path B: transfer to another organization

Ask for the alternative organization login and resolve it before preparing changes. Transfer the existing
personal or organizational source, not a new copy.
If the destination is `skills`, use A or C instead. If it is already the source owner, do not transfer;
offer public-in-place release or private retention instead.
Confirm the intended visibility; preserve it unless a separate change is authorized.
The private-only rule for `skills` is not silently imposed on other organizations.

Transfer and in-place public release are **mutually exclusive choices**, not consecutive default steps.
Never create or push to the destination before transfer. Confirm the source exists,
source admin access, destination creation permission, and that no same-name destination exists. If it does,
stop; do not overwrite or delete it to make room. Record workflow states and explain redirects.
Prepare badge/links and settings on the source, with Actions disabled, and push **only to the source**.
Disable all source workflows before re-enabling Actions. Require explicit authorization for the exact
source/destination pair, then run:

```bash
gh api -X POST repos/SOURCE_OWNER/REPO/transfer -f new_owner=DEST_ORG
```

`SOURCE_OWNER` is normally the authenticated personal login; an existing organizational source is also
supported. Do not silently substitute the recommended `skills` destination for the chosen organization.
Await the same-ID destination confirmation and perform the post-transfer checks. Keep the approved
visibility. Do not route an existing source through repository creation again; content fixes still
follow the approved bootstrap/review loop.

### Path C: legacy private skills repository

Verify read-only that the existing repository is actually owned by `skills` and private. Run only the
finalize questions: review sign-off/evidence, badge and toolkit verification, maintainer/DRI, settings
handoff and unresolved risks. Do not create, transfer, push, edit content, change visibility or run bootstrap.
Report missing settings for maintainers rather than applying them. If public, stop: this legacy path does
not authorize a visibility change. Keep the repository private; maintainers own any later public release.

### Path D: make the existing repository public in place

1. Resolve the existing repository URL, immutable ID, owner/name, reviewed commit and visibility.
   The owner/name must stay unchanged. Require source admin access and permission under the owner's
   visibility policy. For a `skills` source, use C; **never make a skills repository public**.
   If already public, report that fact and offer readiness notes without repeating a visibility mutation.
   Local-only content returns to bootstrap, not a new-repository branch in publish.
2. Explain the exposure of content, Git history and repository-associated information such as issues,
   releases and workflow logs/artifacts. Review those surfaces for material not approved for public
   release; do not print secret values. Stop if public-readiness checks are incomplete. Making the
   repository private again cannot undo copies or prior public exposure.
3. Obtain explicit authorization naming `OWNER/REPO` and the **private-to-public** change, separately
   from review sign-off or approval to transfer. If the user keeps it private, stop with readiness notes.
4. With authorized preparation scope, disable Actions before pushing any preparation commit, apply
   author-level settings, and set badge `visibility=public` while preserving `template_owner` and
   `template_name`. Disable all source-template workflows before re-enabling Actions and verify each
   remains disabled. If release is abandoned, report the badge mismatch and seek approval to restore it.
5. Reconfirm the repository ID, current private visibility and release approval immediately before:

   ```bash
   gh repo edit OWNER/REPO --visibility public --accept-visibility-change-consequences
   ```

   **No transfer, repository creation or initial push occurs in this path.** On an uncertain result,
   inspect the same repository read-only; do not blindly retry or attempt an automatic rollback.
6. Verify the same repository ID/owner/name is now public, the approved commit remains in place, the
   template flag is set, all workflows remain disabled, and the badge uses the unchanged owner/name
   with `visibility=public`. Re-check toolkit pins and report settings affected by the visibility change,
   including Actions/access/rulesets. Report gaps rather than claiming release is complete.

### Post-transfer checks

1. Verify actual owner/name, immutable repository ID and intended visibility. The `skills` path must
   remain PRIVATE; stop and escalate any unexpected state.
2. Re-read the destination README: canonical Copy Exercise image, destination `template_owner`, unchanged
   `template_name`, correct learner copy name and visibility. Do not assume the pre-transfer edit arrived.
3. Re-verify `is_template`; if transfer lost it, re-apply only with the authorized settings scope, otherwise
   report a maintainer action. Verify Actions enabled and **all workflows disabled**.
4. Re-check every toolkit `uses:` and checkout pin for one verified release tag; verify the tag exists.
   No mixed or unpinned refs. Re-check old-owner absolute links, badges and action references.
5. Re-check secrets, variables, branch protection/rulesets and organization access without displaying secret
   values; report inaccessible checks as unverified. These may not carry over as expected.
6. Confirm destination Actions policy permits `actions/checkout`, `skills/exercise-toolkit`,
   `skills/action-keyphrase-checker` when used, `GrantBirki/comment`, and `peter-evans/find-comment`,
   plus any explicitly recorded exception.
7. Provide the maintainer handoff. Do not make a post-transfer content commit on the `skills` path.

For all paths, disabled-workflow verification uses every page of the workflow list, not just its default
page. Read each workflow's API `state`; disabled means `disabled_manually`, not merely a skipped run.

### Failure handling

If permissions block any step, report the exact failing command, the permission required, and the shortest
manual recovery path. Do not retry destructive operations or work around a permission failure.

## Release-readiness checklist

- README includes title, Welcome block, learner audience, prerequisites, duration, start path, and support path.
- The README has exactly one Copy Exercise badge, under `### How to start this exercise`. It uses the
  canonical image from the [`skills/exercise-template` README](https://github.com/skills/exercise-template/blob/main/README.md),
  the correct `template_owner` and `template_name` for the published location, and a `visibility` that matches
  the exercise's own.
- The README ends with a `---` rule and the `&copy; <year> <holder>` footer, and the year matches `LICENSE`.
- The published repository name matches the approved name in `.github/exercise-outline.md`, or the outline
  and badge were updated together when the name changed.
- Exercise steps match the stated objectives.
- Every step starts with `## Step N:` and has exactly one Theory block with real content, then either one
  `### ⌨️ Activity:` or activities numbered from `### ⌨️ Activity 1:` with no gaps. Each activity has its own
  `Having trouble? 🤷` block, and the final activity ends with the "Wait a moment for Mona" instruction.
- Copilot prompts and terminal commands in activities use the standard badge blocks: the badge, a bare `>`
  line, and a `prompt` fence (Prompt, CLI Prompt) or a `bash` fence (Terminal), all in one blockquote.
- No placeholder text remains anywhere in `README.md` or `.github/`: not only `replace-me`, but bare
  skeleton tokens (`OWNER`, `REPO`, `ORG`, `TITLE`, `FEATURE`, `VISIBILITY`) and bracketed slots such as
  `[Step name]`.
- Step content and step workflows align by number. The final workflow is `N-step.yml` with
  `name: Step N # Last step of the exercise`, and the review content is `.github/steps/x-review.md`.
- The template contract's Pre-handoff checks pass. They are in `references/exercise-template-contract.md`
  in the `github-skills-bootstrap` skill.
- Every `skills/exercise-toolkit` reference uses the same pinned release tag.
- Workflows use least-privilege permissions and have clear trigger behavior.
- The start workflow keeps `push` enabled with the `is_template` guard and the start paths filter.
- All source-template workflows are disabled, including Step 0; learner copies initialize independently.
- Grading obeys the allowlist or exact recorded user-approved exceptions; review discloses every exception.
- At most 5 steps and one issue, an easy first step, and a 30-60 minute target.
- Validation evidence is available: tests, dry run, or documented manual checks.
- Reset/retry behavior is documented and safe for repeated learners.
- No source content contains repository-specific absolute URLs unless required.
- Exercise-specific images are stored in `.github/images` and use relative paths. Canonical badges and
  supplied review artwork follow the
  [contract's image exceptions](../github-skills-bootstrap/references/exercise-template-contract.md#images-and-callouts).
- `[!NOTE]`, `[!IMPORTANT]`, and `[!TIP]` callouts are left-justified (no indentation) when they are not
  part of a list. Inside an activity's numbered list, a callout is indented three spaces under its item.
- License, attribution, and contribution notes are present where needed.

Expected callout formatting:

> [!NOTE]
> This is a note

> [!IMPORTANT]
> This is an important item to be aware of for this exercise

> [!TIP]
> It is a good idea and recommended to do this tip

## Output template

```markdown
## Publish recommendation

## Release summary

## Files or areas changed

## Validation evidence

## Final checklist

## Publish or transfer plan

## Suggested PR description

## Suggested release notes

## Remaining risks
```

Be direct if the exercise is not publishable yet. Include the shortest concrete path to readiness.
