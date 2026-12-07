# Bootstrap repository setup

Bootstrap creates the authoring repository and performs the initial push. Publish never creates a
repository or uploads a local-only exercise. This procedure retains the personal-handle hard stop:
the build target must be the authenticated user's own account, never an organization or another user.

## Select the setup mode

After outline approval, look up the authenticated login, workspace Git root, remotes and target state.
Confirm the exact `LOGIN/NAME`, the exercise directory and these decisions:

- **Local-first:** create the files locally, validate them, then create the GitHub repository and push
  during bootstrap. Local-first does not mean waiting until publish to create the remote.
- **Remote-first:** create the empty GitHub repository, then build locally and push during bootstrap.
- **Local-only for now:** write and validate files without remote mutations. Report remote setup as
  deferred and resume this procedure before publication. Do not turn a local-only request into consent.

Recommend **private** authoring and obtain explicit visibility approval before creation. If the user
explicitly chooses public creation, explain that the initial push exposes content and history immediately;
it is not a later private-to-public release. Never change an existing repository's visibility here.
Confirm creation and push separately from design approval; neither authorizes transfer or later release.

## Create or reuse the target

1. Recheck the personal owner before any write. For an existing target, require permission to administer
   Actions/settings and push. Record its immutable ID, URL, visibility and workflow/Actions state.
   Never assume an arbitrary remote or enclosing Git repository is the approved exercise.
2. For a new target, check name availability and creation permissions. An inaccessible or ambiguous target
   is a blocker, not proof it is absent. If the target exists, stop for explicit reuse approval; never
   overwrite it, delete it or create a differently named replacement automatically.
3. After authorization, create an **empty** target without an automatic push or generated files:

   ```bash
   # VISIBILITY is --private (recommended) or --public, exactly as approved.
   gh repo create LOGIN/NAME VISIBILITY --description "Exercise: TITLE"
   ```

   Do not use `--push`, `--template`, or auto-initialization options. Resolve and record the actual
   repository ID/owner/URL and visibility. After an uncertain creation result, inspect that exact target;
   never blindly retry, assume success, or delete it as cleanup.
4. **Before any push**, disable repository Actions and verify `enabled=false`:

   ```bash
   gh api -X PUT repos/LOGIN/NAME/actions/permissions -F enabled=false
   gh api -X PATCH repos/LOGIN/NAME -F is_template=true
   ```

   Verify the template flag too. If either operation fails or cannot be verified, do not push.
   Keep the start workflow's `push` event and `is_template` guard intact; source protection is a
   repository setting, not a reason to break the learner-copy start event.
5. Set the README badge to the actual build owner/name and approved visibility. Finish the local build
   and content checks. Review the exact files and history to push, excluding credentials, temporary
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
