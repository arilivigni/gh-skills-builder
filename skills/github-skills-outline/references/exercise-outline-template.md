# Exercise outline template

Adapted from `skills/exercise-creator` at `0cd52d0c2abc1296945258c2c662eb82a5e6b328`:
`.github/ISSUE_TEMPLATE/skill-exercise-outline.md` and `.github/instructions/outline.instructions.md`.
Provenance and MIT license: [snapshot manifest](../../github-skills-orchestrate/references/exercise-creator-snapshot.json).
This preserves the official Logistics / Outline / README / Steps / Review structure, adding this plugin's
identity, destination and allowlist decisions. Do not fetch the upstream template during an exercise run.

Use the structure below. Remove unused optional sections and placeholder slots; keep only the actual steps
(at most 5 steps). Repeat the complete Step 1 structure for every step. An outline is a design document,
not the rendered learner step: bootstrap applies the canonical Theory/Activity headings and badge blocks.

```markdown
# Logistics

- **Exercise Title:** (replace-me: approved title)
- **Repository URL:** (replace-me: selected build owner and approved name)
- **Experience Level:** (replace-me: Beginner, Intermediate, or Advanced)
- **Recommended Grouping:** (replace-me: relevant Skills grouping)
- **Duration:** (replace-me: estimate within 30-60 minutes)
- **Issue count:** 1
- **Deadline or release context:** (replace-me: context or None)
- **Destination:** (replace-me: private transfer to skills / transfer to another organization / public in place / keep private / legacy private skills)
- **Build owner:** (replace-me: authenticated user's own handle or a permitted organization; never github or skills)
- **Bootstrap setup:** (replace-me: local-first then create/push / empty remote first / local-only for now)
- **Initial visibility:** (replace-me: private recommended; explicit creation approval required)

## Exercise identity

- **Title:** (replace-me: outcome-focused title from the abstract)
- **Repository name candidates:** (replace-me: 3 to 5 lowercase-hyphenated names without skills-)
- **Recommended repository name:** (replace-me: pick and rationale)
- **Approved repository name:** (replace-me: user-approved pick)
- **Learner copy name:** skills-(replace-me: approved name)
- **Copyright holder:** (replace-me: holder for LICENSE and the README footer)

## Relationships to other exercises

- **Previous Exercise:** (replace-me: prerequisite exercise or None)
- **Next Exercise:** (replace-me: follow-up exercise or None)

# Outline

## Story Plot

(replace-me: optional motivating scenario; omit section if not used)

## README

**Title:** (replace-me: approved title)

(replace-me: introduction, at most two sentences)

### Welcome block

- **Who is this for:** (replace-me: learner)
- **What you'll learn:** (replace-me: observable objectives)
- **What you'll build:** (replace-me: outcome, at most three sentences)
- **Prerequisites:** (replace-me: minimum knowledge, access and prior exercises)
- **How long:** (replace-me: estimate)

### Overview

1. (replace-me: objective and short description for each step)

### On Start

(replace-me: optional automated setup, no manual prerequisites; omit if unused)

## Step 1 - (replace-me: easy first success)

### Story

(replace-me: optional scenario)

### Theory

(replace-me: two to five sentences of awareness-level context tied to the activity)

### References

- (replace-me: 1-3 official references supporting this step)

### Activity: (replace-me: outcome-focused title)

1. (replace-me: learner action, tagged chat prompt / CLI prompt / terminal / GitHub UI)
1. (replace-me: final action that produces the transition event)

### Troubleshooting

- (replace-me: likely mistake and recovery, per activity)

### Transition

- **Actions Trigger:** (replace-me: event, filters, and why the activity produces it)
- **Grading-Check:** (replace-me: allowlisted action plus assertion, or UNGRADED / None)
- **Learner artifact:** (replace-me: resulting repository state)
- **Fail then pass:** (replace-me: untouched failure and successful activity, or Not applicable - ungraded)
- **Exception:** (replace-me: None, or explicit user approval, exact check, rationale and scope)

## Review

(replace-me: accomplishments recap for .github/steps/x-review.md)

### What's next?

- (replace-me: relevant official documentation and next exercise)

# File map

| File | Purpose |
| --- | --- |
| `.github/exercise-outline.md` | Approved outline, saved by bootstrap |
| `README.md`, `LICENSE`, `.gitignore` | Identity, start path, license and exclusions |
| `.github/steps/1-step.md` | Step 1 content; repeat for each actual step |
| `.github/steps/x-review.md` | Final recap |
| `.github/workflows/0-start-exercise.yml` | Start the single exercise issue |
| `.github/workflows/1-step.yml` | Step 1 transition; repeat for each actual step |

# Success criteria

(replace-me: observable learner outcomes and completion evidence)

# Risks and open questions

(replace-me: decisions still needed; use None when resolved)

# Future Considerations

(replace-me: optional spin-off exercises, not additional steps)
```
