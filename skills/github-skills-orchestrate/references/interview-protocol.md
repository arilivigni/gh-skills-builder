# Bundled interview protocol

Use this protocol directly. It has no dependency on a personal skill or external interview service.
Facts are looked up, not asked: inspect the supplied material and repository, authenticated `gh` login,
remote owner, existing files and toolkit tag. Ask only about intent, missing context or decisions.
If a lookup is unavailable, state that it is unverified; never ask the user to guess a fact.

## Design-tree rounds

Work from trunk decisions to branches: outcome and logistics, learner/prerequisites, step design, automation,
destination, then approval. Resolve a parent decision before asking questions that depend on it.
Keep each round small (one to three related questions), number questions continuously, and revise the
design after each answer. Do not dump an exhaustive questionnaire or silently answer for the user.

For **every question**, give a concrete recommendation with a short reason and phrase it so **"yes"
accepts the recommendation**. Example: "3. Shall step 1 create a small file as the first success?
Recommended: yes, because it gives immediate feedback without setup complexity."
For a multi-question round, state which recommendations a single "yes" accepts; ask separately when
that would be ambiguous. A recommendation is not consent until the user answers. Record the answer.
A "yes" to outline design never authorizes publication, live testing, cleanup, or an exception not named.

## Full outline interview

1. **Logistics and outcome.** Confirm the primary outcome, deadline/release context, level and 30-60 minute
   target. Recommend one outcome with at most 5 steps and a single issue. Propose a title and repository
   names from the abstract; recommend one. Look up known context rather than asking it again.
2. **Learner and prerequisites.** Identify baseline skills, account/access requirements, tools and the
   learner artifact. Recommend the smallest prerequisites. Do not silently add Codespace setup.
3. **Steps, Theory and Activity.** Propose the easy first success, progression, concise awareness-level
   Theory, concrete activities, context switches and recovery hints. Recommend splitting oversized topics
   into later exercises, not a sixth step. Present copyable prompts where relevant.
4. **Trigger and grading intent.** For each step propose the actual learner event and filters. Recommend
   only checks supported by the [allowlist](../../github-skills-bootstrap/references/check-policy.md).
   State exactly what each check proves and the untouched fail/pass scenario. For unsupported assertions,
   recommend UNGRADED / None. If requested, ask approval of a specific recorded exception, never a
   blanket custom-script permission. Do not pretend every meaningful outcome can be auto-graded.
5. **Destination path.** Ask first about eventual destination, not a generic owner:
   contribute to `skills` by private transfer, transfer to another organization, make the existing private
   repository public where it resides, or legacy already-private `skills` finalization.
   **Recommend private transfer to the GitHub `skills` organization
   by default**, unless the user already chose another destination. Explicitly offer another destination
   organization for transfer, as well as public release without changing the owner/name. Keeping it
   private without transfer is also valid. Public release of a `skills` repository belongs to maintainers.
   Record the build owner separately: the authenticated user's own handle or a permitted organization,
   never `github` or `skills`. Public-in-place release keeps the same owner.
   Bootstrap creates the authoring repository and pushes the content; publish never creates it.
   `skills` means the `skills` organization, never `github/skills`. The legacy path is publish-only.
6. **Review and approval.** Show the full outline using the bundled official template and rubric.
   Summarize decisions, exceptions, unresolved facts and review scope. Recommend default report-only
   review; separately explain the opt-in private live-test cost. Ask for explicit approval of the outline,
   title, name, destination intent and check decisions. Iterate until approved.

## Short bootstrap interview

Read the approved outline and ask only about what it left open:

1. Look up the authenticated login, actual/intended build owner and account type. Apply the
   [build-owner preflight](../../github-skills-bootstrap/SKILL.md#build-owner-preflight): the personal
   owner must match the login, or an explicitly selected organization must pass the relevant permission
   checks. Refuse `github`, `skills`, another user's account and false/unknown permissions without an
   override. For a remote-less directory confirm the exact target before writing.
   Confirm local-first or remote-first setup and explicit repository creation/push
   authorization. Recommend private authoring. Local-first content is pushed during bootstrap, not publish;
   an explicit local-only request defers remote setup until a later authorized bootstrap round.
2. Verify the toolkit tag exists; when a newer published release exists recommend a deliberate choice
   and apply the approved tag everywhere. A missing/unverifiable tag blocks bootstrap.
3. Confirm graded versus UNGRADED steps and any exact, recorded exceptions. Ask for a missing approved
   implementation rather than inventing custom grading scripts.
4. Resolve missing title, Theory, activity, copyright or trigger choices using numbered recommendations.
   If the outline must change materially, return to its approval gate.

Do not re-interview settled choices. Report looked-up facts and remaining decisions before the build.
