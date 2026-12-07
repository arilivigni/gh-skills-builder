---
name: github-skills-publish
description: "Prepare a GitHub Skills exercise for publication, contribution, or rollout. Use this when the user asks for release readiness, final checklist, README/marketplace copy, PR description, validation evidence, launch notes, or publishing guidance for a GitHub Skills-style exercise."
---

# Publish GitHub Skills exercise

Use this skill for final release preparation after an exercise has been built and reviewed.

## Publication workflow

1. **Ask destination FIRST**, before owner, visibility, or creation questions:
   - **A (recommended default): Transfer my personal repository to the GitHub `skills` organization**
     as PRIVATE, with its name unchanged.
   - **B: Choose another destination organization for transfer**, or keep it in my own handle.
     Existing org-to-org transfers remain supported.
   - **C: Legacy: already a private repository in `skills`**, finalize questions only.
   Offer A by default unless the user already chose a destination. Ask "Shall I prepare a private
   transfer of `LOGIN/REPO` to `skills/REPO` (recommended), or would you like another destination
   organization or to keep it in your own handle?" Look up `LOGIN/REPO` first. The GitHub Skills
   organization is `skills`, not the repository-style string `github/skills`. The recommendation is
   neither permission to transfer nor permission to make anything public.
2. Confirm the approved outline, exact repository identity and review sign-off. Bootstrap must have started
   in the authenticated user's own handle, not the eventual destination. Existing published repositories
   may use B's transfer route without running bootstrap in an organization.
3. Confirm learner-flow evidence, workflow safety, images, links, badges and remaining risks.
4. Prepare release/contribution copy and the [settings handoff](references/repository-settings.md).
   Preparing notes is not authorization to create, push, transfer or change visibility.

## If publishing a repository is requested

> [!IMPORTANT]
> Never publish or transfer without explicit authorization that names the target owner and repository.
> Never create anything new in `skills` and never start in `github/skills`. The `skills` destination is
> a private transfer of an existing personal repository, not a new-repository command.

Use the approved name from `.github/exercise-outline.md` as a proposal, not authorization. Resolve
`gh api user --jq .login` and the actual repository owner/ID, admin permissions, visibility and template
state. Require explicit permission for source preparation as well as transfer. Stop on unknown permissions.

### Path A: contribute to skills by PRIVATE transfer

1. Require the source owner to equal the authenticated personal login. For local-only content, obtain
   authorization for both `LOGIN/REPO` creation and eventual `skills/REPO` transfer, then create the empty
   personal repository **private**. Never create it in `skills`. Keep the name unchanged for this path.
2. **Before creation or transfer preparation**, check source admin access (if it exists), no name collision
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
   finalize the license/footer. Commit and push all approved preparation while still in the personal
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

### Path B: own handle or another organization

Retain the general publish flow for other plugin users. Publishing may target an owner the user chooses;
this does not relax bootstrap's personal-handle rule. If the destination is `skills`, use A or C instead.
Ask for the alternative organization login and resolve it before preparing changes. When the source is
an existing personal repository and the user chooses an organization, **recommend transferring that
repository via B2**, not creating a second repository. Confirm the exact source/destination and the
intended visibility; the private-only rule for `skills` is not silently imposed on other organizations.

Choose **B1 or B2 before any creation or push**. They are mutually exclusive. An existing-repository
transfer never creates or pushes to the destination first.

#### B1: new publication or update in place

1. Confirm exact target owner/repository and whether it already exists. Default to the approved outline
   name; if changed, update the saved outline and badge together. Never overwrite an unrelated repository.
2. Ask **public or private** explicitly before creation. Public is common because private repositories
   consume Actions minutes, but never silently assume public. Existing visibility stays unchanged without
   separate authorization. Update badge visibility to match.
3. Check creation permission for a new target or admin permission for an existing one. For a new target:

   ```bash
   # VISIBILITY is --public or --private, exactly as explicitly approved.
   gh repo create OWNER/REPO VISIBILITY --description "Exercise: TITLE"
   gh api -X PUT repos/OWNER/REPO/actions/permissions -F enabled=false
   ```

   For an existing target, skip creation and disable Actions before pushing. If that fails, do not push.
4. Apply author-level settings, badge owner/name, description, license/footer and topics before pushing.
5. Push to the explicitly selected target (do not assume `origin` names it). Disable all workflows before
   re-enabling repository Actions. Verify template flag, badge, toolkit pins, permissions and visibility.
#### B2: transfer the personal repository to another organization (or an existing org-to-org transfer)

Skip **all B1 steps**, especially destination creation and destination pushes. Confirm the source exists,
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
visibility. Do not route an already-published organizational source through bootstrap to make fixes.

### Path C: legacy private skills repository

Verify read-only that the existing repository is actually owned by `skills` and private. Run only the
finalize questions: review sign-off/evidence, badge and toolkit verification, maintainer/DRI, settings
handoff and unresolved risks. Do not create, transfer, push, edit content, change visibility or run bootstrap.
Report missing settings for maintainers rather than applying them. If public, stop: this legacy path does
not authorize a visibility change. Keep the repository private; maintainers own any later public release.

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
- Exercise images are stored in `.github/images` and referenced with relative paths.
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
