# Repository settings and maintainer handoff

Adapted from `skills/exercise-creator` at `0cd52d0c2abc1296945258c2c662eb82a5e6b328`:
`docs/guide/checklist/repository-settings.md` and `.github/skills/publish-exercise/SKILL.md`.
Provenance and MIT license: [snapshot manifest](../../github-skills-orchestrate/references/exercise-creator-snapshot.json).
Plugin adaptation: settings split by responsibility; official publication stops at private.
The plugin's publish skill separately supports an authorized public release outside `skills`.

## Author-applied settings, before transfer or public release

After authorization, apply to the existing source repository. Bootstrap creates it and performs its
initial push; publishing never creates a new target. For an existing organizational source, verify
permission rather than routing content creation through bootstrap:

```bash
gh api -X PATCH repos/OWNER/REPO \
  -F is_template=true \
  -F has_wiki=false -F has_discussions=false -F has_projects=false \
  -F allow_squash_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false \
  -F delete_branch_on_merge=true
```

Set the exercise description and preserve existing topics when adding `skills-exercise`.
Verify name, visibility, template flag and settings from the API, not just command exit status.
Disable Actions before pushing; enumerate and disable **all workflows** before re-enabling Actions.
Do not re-enable Step 0 in the source template: generated learner copies get their own workflow state.
The toolkit start workflow initializes the learner copy's step states.

## Handoff for skills maintainers

The transfer ends **PRIVATE**. Supply the actual repository URL/ID, reviewed commit, workflow states,
toolkit tag, badge verification, review evidence, recorded exceptions and any unverified checks.
Request that maintainers review these organization-level items rather than applying them automatically:

- Ruleset on the default branch / `main`: linear history and pull requests before merging.
- Appropriate team access and the designated directly responsible individual (DRI) as admin.
- Dependabot and Copilot Autofix disabled according to the exercise checklist and organization policy.
- Organization Actions policy permits the pinned infrastructure and grading actions.
- Secrets, variables and branch protection/rulesets inspected after transfer.
- Any later public release is solely for `skills` maintainers; this plugin stops at private.

For the personal/other-organization path, report the same settings gaps to that owner; do not assume
authority to change organization rules, security features or team membership.
