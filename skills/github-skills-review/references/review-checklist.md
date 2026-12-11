# Review checklist

Adapted from `skills/exercise-creator` at `0cd52d0c2abc1296945258c2c662eb82a5e6b328`:
`.github/skills/review-exercise/SKILL.md`, `docs/guide/checklist/repository-files.md` and `publishing.md`.
Provenance and MIT license: [snapshot manifest](../../github-skills-orchestrate/references/exercise-creator-snapshot.json).
The upstream public-visibility release step is intentionally omitted.

- README promises only what the steps teach, states minimal prerequisites and duration, and has the
  correct Copy Exercise owner, license and footer.
- `.gitignore` excludes operating-system clutter; learner starter files and sample code are understandable.
- At most 5 steps use a single issue, target 30-60 minutes, and start with an easy first success.
- Exercise-specific images are retrievable, have descriptive alt text and use relative URLs.
  Canonical badges are exceptions: preserve the Copy Exercise image's external URL and empty alt text,
  and the activity badges' external URLs and `Static Badge` alt text. The template's supplied review
  artwork may keep its external URL and alt text. Follow the
  [contract's image rules](../../github-skills-bootstrap/references/exercise-template-contract.md#images-and-callouts);
  do not apply these exceptions to arbitrary images. Check links without posting or editing.
- Step Theory is concise, activities render numbered lists correctly, tone and tense are consistent.
- Learner prose uses "repository", explains acronyms and links only official learning references.
- Workflow variables match the posted templates. Raw tags protect Actions expressions when `vars:` is used.
- Each graded step fails helpfully before passing; checks obey the allowlist and recorded exception policy.
- Step 0 disables numbered workflows through the toolkit, without extra manual learner intervention.
- Final workflow posts the recap, finishes the single issue and updates the README with congratulations.
- Check [repository settings](../../github-skills-publish/references/repository-settings.md) read-only.
  Before publication distinguish observed settings from pending publish-time changes.
- Confirm bootstrap's remote handoff: source URL/ID, pushed commit, visibility, template flag and disabled
  workflows. For local-only work, mark these checks pending/unverified; remote creation and the initial
  push belong to bootstrap, not review or publish. Public-release approval is separate from review sign-off.
- Verify exercise branch filters, checkout refs and initialization guards match the approved default
  branch. The skeletons assume `main`; a different default requires adapting those references before push.
- Run installed lint/spell tools with bundled configs, reporting missing tools as skipped, not failures.

## Final learner-role sanity pass

After the technical checks, assume the role of a learner unfamiliar with the subject. Read every
instruction literally, one step at a time. Note anything illogical, unclear, misinterpretable or blocking.
Trace context switches, prerequisites, UI locations, recovery paths and the completion experience.
Do not silently use maintainer knowledge to fill gaps. Report locations, impact and proposed fixes.
This read-through is not a live walkthrough and is not independent review.
