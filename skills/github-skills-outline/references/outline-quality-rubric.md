# Outline quality rubric

Adapted from `skills/exercise-creator` at `d95c1305fbf0a04d2260b26556a9e75270017130`,
`.github/agents/exercise-planner.agent.md` (`agents/exercise-planner` branch, outline_quality_rubric).
Provenance and MIT license: [snapshot manifest](../../github-skills-orchestrate/references/exercise-creator-snapshot.json).

Before requesting approval, check each dimension:

- Template compliance: Logistics, Outline, README, each Step, and Review follow the bundled template.
- Placeholder cleanup: no remaining `replace-me` entries.
- Optional sections: used without an "(optional)" label or removed.
- Topic scope: no unrelated teaching beyond the requested topic.
- Step progression: each step builds logically on prior knowledge; the first success is easy.
- Theory: concise awareness-level context tied to activity outcomes.
- References: 1-3 official source links per step.
- Activities: action-oriented outcomes with clear high-level tasks.
- Transition: the chosen event actually results from the activity as written.
- Grading: specific and testable, or explicitly `None` (UNGRADED).

Plugin additions: enforce at most 5 steps, a single issue, a 30-60 minute target, a verified build owner
(the authenticated user's own handle or a permitted organization, never `github` or `skills`),
a destination decision, and the [check policy](../../github-skills-bootstrap/references/check-policy.md).
Do not silently expand the allowlist to satisfy an ambitious objective. Record and seek approval for a
specific exception, or leave the step ungraded.
