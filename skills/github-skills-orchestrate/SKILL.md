---
name: github-skills-orchestrate
description: "Run the end-to-end GitHub Skills exercise lifecycle as an approval-gated loop: outline, bootstrap, review and fix, then publish. Use this when the user wants to build a complete exercise from an idea, wants the whole process coordinated, or asks what the next step is in an in-flight exercise build."
---

# Orchestrate a GitHub Skills exercise

Use this skill as the detailed loop procedure for `@github-skills-orchestrator`, which enforces sequencing,
human gates, and publication authorization. Load the relevant phase skill and perform its work directly;
do not delegate to specialist agents or merge the phase requirements into the coordinator prompt.

## Phase map

| Phase | Skill to load |
| --- | --- |
| 1. Outline | `github-skills-outline` |
| 2. Bootstrap | `github-skills-bootstrap` |
| 3. Review and fix | `github-skills-review` |
| 4. Publish | `github-skills-publish` |

## The loop

```mermaid
flowchart TD
    A[Idea] --> B[Outline round]
    B --> G1{Gate 1: user approves outline?}
    G1 -- revise --> B
    G1 -- approved --> C[Build round]
    C --> G2{Gate 2: user satisfied with build?}
    G2 -- changes --> C
    G2 -- satisfied --> D[Review round]
    D --> G3{Gate 3: user approves findings and fixes?}
    G3 -- fixes approved --> C
    G3 -- no blocking findings, user signs off --> E[Publish prep]
    E --> G4{Gate 4: user authorizes publish or transfer?}
    G4 -- authorized --> F[Publish or transfer]
```

## Gate rules

These are not optional.

1. **Never skip a gate.** Each gate requires an explicit user response before the next phase starts.
2. **Check in after every round, not just every phase.** After each build round and after each review round,
   stop and report before doing anything else.
3. **Never chain build → review → build without a user check-in between rounds.**
4. **Never auto-publish.** Publishing and transferring always need explicit authorization naming the target
   owner and repository.
5. **Always re-review after a fix round.** After build approval, reload the review skill and check the fixes.
6. **Escalate repeat findings.** If the same finding survives two fix rounds, stop fixing and ask the user to
   decide.
7. **State position in every handoff.** Open each report with the phase and round number, for example
   `Phase 3 — review round 2`.

## Phase 1: Outline

Load `github-skills-outline`. Iterate with the user on each revision, stating what changed and what
still needs a decision.

Gate 1 passes when the user explicitly approves the outline, including its title and repository name. Before
moving on, confirm:

- the exercise title and one repository name are approved, and the learner copy name is `skills-<name>`,
- every step has exactly one Theory block with real content and one or more Activity blocks, numbered when
  there are several, each with its own troubleshooting tips,
- every step has an Actions Trigger and a Grading-Check decision,
- the full bundled [interview protocol](references/interview-protocol.md) was used, destination intent is
  recorded, and the selected build owner is recorded separately from any future transfer destination,
- the outline obeys at most 5 steps, a single issue, a 30-60 minute target and an easy first step;
  unsupported checks are UNGRADED or exact recorded user-approved exceptions,
- the file map names real files aligned by number,
- the approved outline's storage location is recorded; bootstrap saves it to `.github/exercise-outline.md`
  as its first action.

## Phase 2: Bootstrap

Load `github-skills-bootstrap` against the approved outline. Follow its template-contract,
toolkit-version, and completion requirements before reporting the build.
The build-owner preflight comes before any file writes: allow the authenticated user's own handle or
a permitted organization, never `github`, `skills` or another user's account. Verify the relevant
creation or existing-repository permissions; an approval gate cannot bypass a permission failure.
Bootstrap owns remote creation and the initial push, with explicit target/visibility and push approval.
Support local-first content followed by remote creation/push in this phase, or an explicitly local-only
round whose remote setup is deferred. Outline approval alone never authorizes remote mutations.

At the end of **every** build round, stop and report:

- files created or changed in this round,
- local-only or remote-backed state, verified repository URL/ID, pushed commit and any deferred setup,
- which steps are graded and what each check asserts,
- decisions made on the user's behalf,
- what to look at first,
- completion gates that pass and any that do not.

Then ask for approval or change requests. Gate 2 passes when the user says the build is satisfactory.

## Phase 3: Review and fix

Load `github-skills-review`. Default review is report-only: no file fixes or remote mutations.
Only explicit opt-in permits a live test in a throwaway private personal copy, with separate approval
before each step's actions and manifest-based cleanup (default keep). Never mutate the source exercise
in review. This is a behavioral boundary, not restricted tools or independent review of your own work.

At the end of **every** review round, stop and report:

- BLOCKING, IMPORTANT, and ADVISORY findings, plus recorded check exceptions,
- the proposed fix for each finding,
- anything that could not be verified without running the exercise.

Ask the user which fixes to apply before applying any. Then:

1. Load `github-skills-bootstrap` and apply only the approved fixes in a separate build round.
2. Report the build round and wait for Gate 2 approval.
3. Reload `github-skills-review` and re-review.
4. Report again and wait.

Gate 3 passes when there are no blocking findings and the user signs off. If a finding survives two fix
rounds, stop and escalate.

## Phase 4: Publish

Load `github-skills-publish` to produce validation evidence, the release checklist, PR copy, and
release notes.

Gate 4 passes only when the user explicitly authorizes the action and names the target. Propose the
approved repository name as the default target, but do not treat the Gate 1 name approval as publish
authorization. Require the existing remote repository and reviewed pushed commit; if local-only, return
to bootstrap for authorized remote setup, then review. Publish never creates a repository or performs
the initial push. Confirm which path applies:

- contribute to `skills`: private transfer from the authorized personal or organizational source,
  unchanged name, badge rewritten before transfer, settings applied first, and a stop at private for
  maintainer handoff,
- transfer the existing repository to another organization, including an existing org-to-org transfer,
- make the existing private repository public in place, without changing its owner/name (not in `skills`),
- legacy already-private `skills` repository: finalize questions only, no mutations.

Ask destination first, then follow that path's safety sequence. Never create in `skills` or start in
`github/skills`. Gate 4 authorizes only the named operations; never auto-publish or make a `skills`
repository public.
Recommend private transfer to the GitHub `skills` organization by default unless a destination is already
chosen. Explicitly offer another destination organization for transfer of the existing repository, or
public release where it currently resides. Keeping it private without transfer is also valid.
A recommendation is not authorization; public exposure requires a separate explicit decision.

## Resuming mid-flight

If the user asks what is next on an existing exercise, determine the current phase from repository state:

| Observation | Phase |
| --- | --- |
| No outline recorded (no `.github/exercise-outline.md` or other recorded outline) | Phase 1 |
| Outline approved, no `.github/steps/` content | Phase 2 |
| Local content only, with remote creation/initial push still pending | Phase 2 for authorized remote setup |
| Steps and workflows exist | Phase 3 |
| Steps and workflows exist **and** a recorded review sign-off exists | Phase 4 |

> [!IMPORTANT]
> Repository state alone cannot tell you that a review happened. A reviewed exercise and an unreviewed one
> look identical on disk. Default to Phase 3 and re-run the review unless there is explicit recorded
> evidence of sign-off, such as a review summary committed with the exercise, a linked approving pull request
> review, or the user confirming it in this conversation. Never infer Gate 3 from the presence of files, or
> the loop can skip review entirely.

Report the detected phase and the evidence you used, then ask the user to confirm before continuing.

## Status report format

Use this shape for every round report:

```markdown
## Phase N — <phase name>, round M

### What happened

### What needs your decision

### Suggested next action
```
