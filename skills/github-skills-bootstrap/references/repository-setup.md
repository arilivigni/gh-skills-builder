# Bootstrap repository setup

Bootstrap creates the authoring repository and performs the initial push. Publish never creates a
repository or uploads a local-only exercise. The build target is the authenticated user's own handle or
a permitted organization explicitly selected by the user, never `github`, `skills` or another user.

## Owner and permission checks

Before writing files, resolve `gh api user --jq .login` and `gh api users/OWNER --jq .type`.
Confirm the exact `OWNER/NAME` separately from the eventual publish destination. Compare owner logins
case-insensitively. A personal `User` owner must match the authenticated login; an `Organization` owner
must be explicitly selected. Stop for `github` and `skills` regardless of account type or admin access.
Unknown account types or failed lookups block setup; never silently substitute the personal account.

- **New organization target:** check creation permission read-only:

  ```bash
  gh api graphql -f owner=OWNER -f query='query($owner: String!) { organization(login: $owner) { viewerCanCreateRepositories } }'
  ```

  Require `viewerCanCreateRepositories=true` and verify that organization/enterprise policy permits the
  approved visibility. Membership or an admin role alone is not proof of permission to create this target.
  If permission is false or unknown, stop and identify the needed owner/admin action. Do not probe by
  creating a repository, switch accounts, or bypass a restriction.
- **Existing target:** verify the actual owner, immutable ID and `permissions.admin` and `permissions.push`
  from `gh api repos/OWNER/NAME`. Both must be true for settings protection and the authorized push.
  Organization-wide creation permission is not required merely to update an existing repository.
  Preserve its visibility and content; reuse requires explicit approval.
- **After creation:** verify the returned owner/type and permissions on the actual repository, including
  admin and push access, before changing settings or pushing. If organization defaults do not grant the
  necessary access, report incomplete setup and request an owner/admin handoff; do not delete or recreate it.

These are permission checks, not authorization for mutations. Recheck before remote operations.
The same owner checks apply to local-only authoring; a confirmed owner never authorizes a remote write.

## Select the setup mode

After outline approval, look up the authenticated login, workspace Git root, remotes and target state.
Confirm the exact `OWNER/NAME`, the exercise directory and these decisions:

- **Local-first:** create the files locally, validate them, then create the GitHub repository and push
  during bootstrap. Local-first does not mean waiting until publish to create the remote.
- **Remote-first:** create the empty GitHub repository, then build locally and push during bootstrap.
- **Local-only for now:** write and validate files without remote mutations. Report remote setup as
  deferred and resume this procedure before publication. Do not turn a local-only request into consent.

Recommend **private** authoring and obtain explicit visibility approval before creation. If the user
explicitly chooses public creation, explain that the initial push exposes content and history immediately;
it is not a later private-to-public release. Never change an existing repository's visibility here.
Confirm creation and push separately from design approval; neither authorizes transfer or later release.
Record the approved default branch as well. The workflow skeletons assume `main`; if the exercise uses
another default, align trigger branch filters, exercise checkout refs and initialization guards with
that branch before pushing. Keep toolkit checkout refs pinned to their release tag. Do not silently
rename a branch or change the repository's default to make the skeletons fit.

## Create or reuse the target

1. Recheck the selected owner before any write. For an existing target, require permission to administer
   Actions/settings and push. Record its immutable ID, URL, visibility and workflow/Actions state.
   Never assume an arbitrary remote or enclosing Git repository is the approved exercise.
2. For a new target, check name availability and creation permissions. An inaccessible or ambiguous target
   is a blocker, not proof it is absent. If the target exists, stop for explicit reuse approval; never
   overwrite it, delete it or create a differently named replacement automatically.
3. After authorization, create an **empty** target without an automatic push or generated files:

   ```bash
   # VISIBILITY is --private (recommended) or --public, exactly as approved.
   gh repo create OWNER/NAME VISIBILITY --description "Exercise: TITLE"
   ```

   Do not use `--push`, `--template`, or auto-initialization options. Resolve and record the actual
   repository ID/owner/URL and visibility. After an uncertain creation result, inspect that exact target;
   never blindly retry, assume success, or delete it as cleanup.
4. **Before any push**, disable repository Actions and verify `enabled=false`:

   ```bash
   gh api -X PUT repos/OWNER/NAME/actions/permissions -F enabled=false
   gh api -X PATCH repos/OWNER/NAME -F is_template=true
   ```

   Verify the template flag too. If either operation fails or cannot be verified, do not push.
   Keep the start workflow's `push` event and `is_template` guard intact; source protection is a
   repository setting, not a reason to break the learner-copy start event.
5. Set the README badge to the actual build owner/name and approved visibility. Finish the local build
   and content checks, including default-branch alignment. If the branch references do not match or
   cannot be verified, do not push. Review the exact files and history to push, excluding credentials, temporary
   artifacts and unrelated work. Obtain approval for the commit/branch and any required Git setup.
   Initialize Git only in the confirmed exercise directory when it is not already in a repository.
6. Connect the approved remote without replacing unrelated remotes. Verify its URL resolves to the same
   recorded repository ID, then push only the approved branch/commit. Never force-push, mirror-push, push
   every branch, or assume `origin` is correct. If existing history conflicts, stop rather than overwrite.
7. Verify the remote branch points to the approved commit and the exercise workflows are on the target's
   default branch. Confirm any default-branch change explicitly; do not silently change an existing target.
   Enumerate **all workflows** using pagination,
   match the expected workflow files on that branch, and disable each by ID. Use bounded read-only
   discovery if newly pushed workflows are not visible yet; an empty list is not proof of success.
   If discovery or disabling is incomplete, leave Actions disabled and report the incomplete setup.
8. For a new source template, re-enable repository Actions only after every workflow is verified
   `disabled_manually`. For an existing target, preserve its original Actions-disabled setting unless
   re-enabling was explicitly authorized. Verify workflow state again after re-enabling; do not enable
   Step 0 in the source. Learner copies have independent workflow state.

## Handoff

Report the source URL/ID, owner, visibility, pushed branch/commit, template/workflow/Actions state and any
unverified checks. Preserve the authoring repository; it is not a disposable review artifact.
Return to the build approval gate, then review. Publish consumes this existing repository and review
sign-off; it cannot finish an incomplete bootstrap by creating or initially pushing a repository.
