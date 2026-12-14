"""Mutation tests for the lifecycle policies and executable template examples."""

import contextlib
from datetime import date
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "validate_content", Path(__file__).with_name("validate-content.py")
)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
REPO = validator.ROOT


class ContentPolicyTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for directory in (".github", "skills", "com.github.copilot", "instructions", "evals"):
            shutil.copytree(REPO / directory, self.root / directory)
        for filename in ("plugin.json", "README.md"):
            shutil.copyfile(REPO / filename, self.root / filename)
        root_patch = patch.object(validator, "ROOT", self.root)
        root_patch.start()
        self.addCleanup(root_patch.stop)
        validator.failures.clear()

    def mutate(self, relative, old, new):
        path = self.root / relative
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new))

    def assert_failure(self, text):
        self.assertTrue(any(text in failure for failure in validator.failures), validator.failures)

    def test_current_policy_and_skeletons_pass(self):
        validator.check_lifecycle_policy()
        validator.check_workflow_policy()
        validator.check_version_consistency()
        validator.check_reference_configs()
        validator.check_policy_evals()
        self.assertEqual([], validator.failures)

    def test_removed_safety_clauses_fail(self):
        for stage, clause in (
            ("bootstrap", "**No override flag.**"),
            ("bootstrap", "`gh api user --jq .login`"),
            ("bootstrap", "own handle or a permitted organization"),
            ("bootstrap", "Hard stop for `github` and `skills`"),
            ("bootstrap", "verify organization creation permission for a new target"),
            ("bootstrap", "admin and push permission for an existing"),
            ("outline", "at most 5 steps"),
            ("outline", "a single issue"),
            ("publish", "-f new_owner=skills"),
            ("publish", "verified source admin/push access"),
            ("publish", "template_owner=skills"),
            ("publish", "**STOP at private**"),
            ("publish", "### Path B: transfer to another organization"),
            ("publish", "recommended default"),
            ("publish", "**Publish never creates a repository or performs the initial push.**"),
            ("publish", "owner/name must stay unchanged"),
            ("publish", "**never make a skills repository public**"),
            ("publish", "Stop if public-readiness checks are incomplete"),
            ("publish", "Obtain explicit authorization naming `OWNER/REPO` and the **private-to-public** change"),
            ("publish", "--accept-visibility-change-consequences"),
            ("review", "**default to keep**"),
            ("review", "Never delete the exercise"),
        ):
            with self.subTest(stage=stage, clause=clause):
                path = self.root / f"skills/github-skills-{stage}/SKILL.md"
                original = path.read_text()
                self.assertIn(clause, original)
                path.write_text(original.replace(clause, "removed"))
                validator.failures.clear()
                validator.check_lifecycle_policy()
                self.assert_failure("[policy]")
                path.write_text(original)

    def test_creation_cannot_move_back_to_publish(self):
        path = self.root / "skills/github-skills-publish/SKILL.md"
        original = path.read_text()
        for command in (
            "gh repo create OWNER/REPO --private",
            "gh api -X POST user/repos -f name=exercise",
            "gh api -X POST orgs/OWNER/repos -f name=exercise",
        ):
            with self.subTest(command=command):
                path.write_text(original + f"\n```bash\n{command}\n```\n")
                validator.failures.clear()
                validator.check_lifecycle_policy()
                self.assert_failure("publish must not contain repository creation commands")

    def test_image_policy_preserves_canonical_exceptions(self):
        for relative in (
            "skills/github-skills-review/SKILL.md",
            "skills/github-skills-review/references/review-checklist.md",
            str(validator.CONTRACT),
        ):
            with self.subTest(relative=relative):
                path = self.root / relative
                original = path.read_text()
                self.mutate(relative, "Canonical badges are exceptions", "All images follow the same rules")
                validator.failures.clear()
                validator.check_lifecycle_policy()
                self.assert_failure("canonical badges are exceptions")
                path.write_text(original)

    def test_default_branch_alignment_required_before_push(self):
        self.mutate(
            "skills/github-skills-bootstrap/references/repository-setup.md",
            "including default-branch alignment",
            "without checking branch references",
        )
        validator.check_lifecycle_policy()
        self.assert_failure("including default-branch alignment")

    def test_bootstrap_cannot_upload_before_actions_protection(self):
        path = self.root / "skills/github-skills-bootstrap/references/repository-setup.md"
        original = path.read_text()
        for option in ("--push", "--template skills/exercise-template", "--add-readme"):
            with self.subTest(option=option):
                path.write_text(original.replace(
                    'gh repo create OWNER/NAME VISIBILITY --description "Exercise: TITLE"',
                    f'gh repo create OWNER/NAME VISIBILITY {option} --description "Exercise: TITLE"',
                ))
                validator.failures.clear()
                validator.check_lifecycle_policy()
                self.assert_failure("must not push before disabling Actions")
        for clause in ("**Before any push**", "leave Actions disabled", "explicit visibility approval"):
            with self.subTest(clause=clause):
                self.assertIn(clause, original)
                path.write_text(original.replace(clause, "removed"))
                validator.failures.clear()
                validator.check_lifecycle_policy()
                self.assert_failure("[policy]")

    def test_organization_preflight_cannot_drop_permission_checks(self):
        path = self.root / "skills/github-skills-bootstrap/references/repository-setup.md"
        original = path.read_text()
        for clause in (
            "gh api users/OWNER --jq .type", "viewerCanCreateRepositories=true",
            "false or unknown", "permissions.admin", "permissions.push",
            "creation permission is not required merely to update an existing repository",
            "**After creation:**", "never silently substitute the personal account",
        ):
            with self.subTest(clause=clause):
                self.assertIn(clause, original)
                path.write_text(original.replace(clause, "removed"))
                validator.failures.clear()
                validator.check_lifecycle_policy()
                self.assert_failure("[policy]")
        path.write_text(original)

    def test_personal_only_policy_cannot_return_in_shared_guidance(self):
        for relative, clause in (
            ("skills/github-skills-bootstrap/SKILL.md", "Keep bootstrap personal-handle-only."),
            ("skills/github-skills-bootstrap/references/repository-setup.md", "Apply the personal-handle hard stop."),
            ("skills/github-skills-publish/SKILL.md", "Require a source whose owner equals the authenticated personal login."),
            ("skills/github-skills-review/SKILL.md", "Non-personal pre-publish ownership is blocking."),
            ("com.github.copilot/agents/github-skills-orchestrator.agent.md", "Keep the personal-handle start rule."),
            (".github/copilot-instructions.md", "Keep bootstrap personal-handle-only."),
            ("evals/evals.json", "Bootstrap refuses a non-personal owner."),
        ):
            with self.subTest(relative=relative):
                path = self.root / relative
                original = path.read_text()
                if path.suffix == ".json":
                    data = json.loads(original)
                    data["evals"][0]["expectations"].append(clause)
                    path.write_text(json.dumps(data))
                else:
                    path.write_text(original + "\n" + clause + "\n")
                validator.failures.clear()
                validator.check_lifecycle_policy()
                self.assert_failure("obsolete personal-only ownership")
                path.write_text(original)

    def test_local_only_publish_returns_to_bootstrap(self):
        self.mutate(
            "skills/github-skills-publish/SKILL.md",
            "return to bootstrap for authorized remote creation/push",
            "create the remote during publication",
        )
        validator.check_lifecycle_policy()
        self.assert_failure("[policy]")

    def test_unapproved_custom_check_cannot_be_downgraded(self):
        self.mutate(
            "skills/github-skills-review/SKILL.md",
            "| An unapproved custom check, including disguised inline/local grading | Blocking findings |",
            "| An unapproved custom check, including disguised inline/local grading | Advisory findings |",
        )
        validator.check_lifecycle_policy()
        self.assert_failure("review severity")

    def test_allowlist_expansion_and_old_custom_script_guidance_fail(self):
        path = self.root / "skills/github-skills-bootstrap/references/check-policy.md"
        original = path.read_text()
        for action in ("actions/github-script", "skills/custom-checker"):
            with self.subTest(action=action):
                path.write_text(original + f"\n| `{action}` | Arbitrary assertion |\n")
                validator.failures.clear()
                validator.check_lifecycle_policy()
                self.assert_failure("grading allowlist changed")
        path.write_text(original)
        validator.failures.clear()
        skill = self.root / "skills/github-skills-bootstrap/SKILL.md"
        skill.write_text(skill.read_text() + "\nUse custom grading scripts for any missing action.\n")
        validator.check_lifecycle_policy()
        self.assert_failure("custom-check or multi-issue guidance")

    def test_start_push_and_template_guard_cannot_be_removed(self):
        path = self.root / validator.CONTRACT
        original = path.read_text()
        for old, new, error in (
            ("  push:\n", "  pull_request:\n", "keep push enabled"),
            ("!github.event.repository.is_template",
             "!github.event.repository.is_template && github.run_number != 1", "is_template guard"),
            ("    paths:\n      - README.md\n      - .github/workflows/0-start-exercise.yml\n",
             "", "push must have paths"),
        ):
            with self.subTest(error=error):
                self.assertIn(old, original)
                path.write_text(original.replace(old, new))
                validator.failures.clear()
                validator.check_workflow_policy()
                self.assert_failure(error)
        path.write_text(original)

    def test_custom_grading_action_or_shell_is_rejected(self):
        path = self.root / validator.CONTRACT
        original = path.read_text()
        for replacement, error in (
            ("uses: actions/github-script@v8", "non-allowlisted grading action"),
            ("uses: ./local-grader", "non-allowlisted grading action"),
            ("run: python3 grader.py", "custom grading command"),
        ):
            with self.subTest(replacement=replacement):
                path.write_text(original.replace("uses: skills/action-keyphrase-checker@v1", replacement))
                validator.failures.clear()
                validator.check_workflow_policy()
                self.assert_failure(error)
        path.write_text(original)

    def test_extra_or_renamed_grading_jobs_are_rejected(self):
        path = self.root / validator.CONTRACT
        original = path.read_text()
        extra_job = (
            "  custom_grading:\n"
            "    runs-on: ubuntu-latest\n"
            "    needs: [find_exercise]\n"
            "    steps:\n"
            "      - run: python3 grader.py\n\n"
        )
        transition = "  post_next_step_content:\n    name: Post next step content\n    needs: [find_exercise, check_step_work]"
        self.assertIn(transition, original)
        for label, variant in (
            ("renamed", original.replace("check_step_work", "custom_grading")),
            ("extra", original.replace(transition, extra_job + transition.replace(
                "check_step_work]", "check_step_work, custom_grading]",
            ))),
        ):
            with self.subTest(variant=label):
                path.write_text(variant)
                validator.failures.clear()
                validator.check_workflow_policy()
                self.assert_failure("unsupported workflow job role")
        path.write_text(original)

    def test_transition_jobs_cannot_hide_custom_checks(self):
        path = self.root / validator.CONTRACT
        original = path.read_text()
        for old, new, error in (
            ("uses: actions/checkout@v6", "uses: actions/github-script@v8", "unsupported transition action"),
            ("run: gh workflow enable \"Step 1\"", "run: python3 grader.py", "unsupported transition command"),
            ("run: gh workflow enable \"Step 1\"", "run: gh workflow enable \"Step 1\" && python3 grader.py",
             "unsupported transition command"),
        ):
            with self.subTest(replacement=new):
                self.assertIn(old, original)
                path.write_text(original.replace(old, new, 1))
                validator.failures.clear()
                validator.check_workflow_policy()
                self.assert_failure(error)
        path.write_text(original)

    def test_invented_toolkit_workflow_is_rejected(self):
        self.mutate(
            validator.CONTRACT,
            "uses: skills/exercise-toolkit/.github/workflows/finish-exercise.yml@v0.9.3",
            "uses: skills/exercise-toolkit/.github/workflows/grade-exercise.yml@v0.9.3",
        )
        validator.check_workflow_policy()
        self.assert_failure("unsupported reusable workflow")
        self.assert_failure("all three toolkit start/find/finish")

    def output_check_fixture(self, action, predicate):
        path = self.root / validator.CONTRACT
        text = path.read_text().replace(
            "uses: skills/action-keyphrase-checker@v1",
            f"uses: skills/exercise-toolkit/actions/{action}@v0.9.3",
        )
        text = text.replace(
            "steps.check-for-keyphrase.outcome == 'success'",
            predicate,
        )
        text = text.replace(
            "if: contains(steps.*.outcome, 'failure')\n        run: exit 1",
            f"if: contains(steps.*.outcome, 'failure') || !({predicate})\n        run: exit 1",
        )
        if action == "wait-for-workflow":
            text = text.replace(
                "          text-file: README.md\n          keyphrase: Installation guide",
                "          workflow-id: learner-ci.yml\n          head-sha: ${{ github.sha }}\n          status: completed",
            ).replace(
                "      contents: read # read the learner's files; grading never commits",
                "      actions: read\n      contents: read # read the learner's files; grading never commits",
            )
        elif action == "repository-elapsed-time":
            text = text.replace(
                "        with:\n          text-file: README.md\n          keyphrase: Installation guide\n",
                "",
            )
        path.write_text(text)
        return path, text

    def test_wait_result_requires_conclusion_and_matching_failure_gate(self):
        predicate = "steps.check-for-keyphrase.outputs.conclusion == 'success'"
        path, valid = self.output_check_fixture("wait-for-workflow", predicate)
        validator.check_workflow_policy()
        self.assertEqual([], validator.failures)
        for old, new, error in (
            (predicate, "steps.check-for-keyphrase.outcome == 'success'", "action-specific success predicate"),
            (f" || !({predicate})", "", "negating output predicates"),
            ("          head-sha: ${{ github.sha }}\n", "", "bind a completed learner workflow"),
        ):
            with self.subTest(error=error):
                path.write_text(valid.replace(old, new))
                validator.failures.clear()
                validator.check_workflow_policy()
                self.assert_failure(error)
        path.write_text(valid)

    def test_elapsed_time_requires_guarded_numeric_result_and_matching_gate(self):
        predicate = (
            "steps.check-for-keyphrase.outcome == 'success' && "
            "steps.check-for-keyphrase.outputs.minutes != '' && "
            "fromJSON(steps.check-for-keyphrase.outputs.minutes) >= 1"
        )
        path, valid = self.output_check_fixture("repository-elapsed-time", predicate)
        validator.check_workflow_policy()
        self.assertEqual([], validator.failures)
        for old, new, error in (
            (predicate, "steps.check-for-keyphrase.outcome == 'success'", "action-specific success predicate"),
            (f" || !({predicate})", "", "negating output predicates"),
            ("steps.check-for-keyphrase.outputs.minutes != '' && ", "", "action-specific success predicate"),
        ):
            with self.subTest(error=error):
                path.write_text(valid.replace(old, new))
                validator.failures.clear()
                validator.check_workflow_policy()
                self.assert_failure(error)
        path.write_text(valid)

    def test_workflow_counter_cannot_replace_branch_initialization_guard(self):
        self.mutate(validator.CONTRACT, validator.INITIALIZATION_GUARD, "github.run_number != 1")
        validator.check_workflow_policy()
        self.assert_failure("guard branch initialization, not a workflow run number")

    def test_learner_push_without_paths_is_rejected(self):
        self.mutate(
            validator.CONTRACT,
            "name: Step 2\n\non:\n  workflow_dispatch:",
            "name: Step 2\n\non:\n  push:\n    branches: [main]\n  workflow_dispatch:",
        )
        validator.check_workflow_policy()
        self.assert_failure("learner-step pushes require a narrow paths filter")

    def test_feedback_and_transition_gates_cannot_be_weakened(self):
        path = self.root / validator.CONTRACT
        original = path.read_text()
        for old, new, error in (
            ("continue-on-error: true", "continue-on-error: false", "continue-on-error: true"),
            ("# START: Check practical exercise", "# checks begin", "START/END"),
            ("steps.check-for-keyphrase.outcome", "steps.unknown.outcome", "missing results_table row"),
            ("run: exit 1", "run: exit 0", "explicit failure gate"),
            ("needs: [find_exercise, check_step_work]", "needs: [find_exercise]", "transition must depend"),
            ("body-regex:", "body-includes:", "feedback lookup"),
            ('comment-author: "github-actions[bot]"', 'comment-author: ""', "feedback lookup"),
        ):
            with self.subTest(error=error):
                self.assertIn(old, original)
                path.write_text(original.replace(old, new))
                validator.failures.clear()
                validator.check_workflow_policy()
                self.assert_failure(error)
        path.write_text(original)

    def test_final_step_feedback_uses_numeric_step_from_workflow_name(self):
        path = self.root / validator.CONTRACT
        original = path.read_text()
        final_step = original.replace(
            "name: Step 2\n",
            "name: Step 3 # Last step of the exercise\n",
            1,
        ).replace(
            "## Step 2 - (Passed|Fail)",
            "## Step 3 - (Passed|Fail)",
            1,
        )
        self.assertNotEqual(original, final_step)
        path.write_text(final_step)
        validator.check_workflow_policy()
        self.assertEqual([], validator.failures)

        invalid_name = final_step.replace(
            "name: Step 3 # Last step of the exercise",
            "name: Final exercise workflow",
            1,
        )
        path.write_text(invalid_name)
        validator.failures.clear()
        validator.check_workflow_policy()
        self.assert_failure("feedback lookup must protect learner comments and cover retries")
        path.write_text(original)

    def test_mixed_and_unpinned_toolkit_refs_still_fail(self):
        path = self.root / validator.CONTRACT
        original = path.read_text()
        for ref in ("v0.9.2", "main"):
            with self.subTest(ref=ref):
                path.write_text(original.replace(
                    "uses: skills/exercise-toolkit/actions/file-exists@v0.9.3",
                    f"uses: skills/exercise-toolkit/actions/file-exists@{ref}",
                ))
                validator.failures.clear()
                validator.check_toolkit_refs()
                self.assert_failure("[toolkit-ref]")
        path.write_text(original)

    def test_missing_and_stale_provenance_warn_without_failure(self):
        manifest = self.root / validator.SNAPSHOT
        original = manifest.read_text()
        manifest.unlink()
        with patch("sys.argv", ["validate-content.py"]), contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(0, validator.main(), output.getvalue())
        self.assertIn("warning: snapshot provenance", output.getvalue())
        self.assertIn("Content validation passed", output.getvalue())
        manifest.write_text(original)
        data = json.loads(original)
        data["reviewed_on"] = "2020-01-01"
        data["files"][0].pop("commit")
        manifest.write_text(json.dumps(data))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            validator.check_snapshot(today=date(2026, 12, 7))
        self.assertIn("stale", output.getvalue())
        self.assertIn("missing commit SHA", output.getvalue())
        self.assertEqual([], validator.failures)

    def test_snapshot_staleness_uses_manifest_threshold(self):
        manifest = self.root / validator.SNAPSHOT
        original = manifest.read_text()
        data = json.loads(original)
        data["reviewed_on"] = "2026-12-06"
        data["stale_after_days"] = 1
        manifest.write_text(json.dumps(data))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            validator.check_snapshot(today=date(2026, 12, 7))
        self.assertNotIn("stale or in the future", output.getvalue())

        data["stale_after_days"] = 0
        manifest.write_text(json.dumps(data))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            validator.check_snapshot(today=date(2026, 12, 7))
        self.assertIn("stale or in the future", output.getvalue())

        data["stale_after_days"] = "1"
        data["reviewed_on"] = "2026-06-01"
        manifest.write_text(json.dumps(data))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            validator.check_snapshot(today=date(2026, 12, 7))
        self.assertIn("missing or invalid stale_after_days; using 180 days", output.getvalue())
        self.assertIn("stale or in the future", output.getvalue())
        self.assertEqual([], validator.failures)
        manifest.write_text(original)

    def test_readme_links_still_reject_missing_required_targets_and_escapes(self):
        path = self.root / "README.md"
        original = path.read_text()
        for target in ("skills/missing/SKILL.md", "../outside.md"):
            with self.subTest(target=target):
                path.write_text(original + f"\n[Broken reference]({target})\n")
                validator.failures.clear()
                with patch("sys.argv", ["validate-content.py"]), contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(1, validator.main())
                self.assert_failure("[readme-link]")
        path.write_text(original)

    def test_missing_material_fails_even_though_provenance_is_advisory(self):
        (self.root / "skills/github-skills-outline/references/outline-quality-rubric.md").unlink()
        validator.check_reference_configs()
        self.assert_failure("missing bundled snapshot material")

    def test_missing_policy_reports_failure_without_crashing(self):
        (self.root / "skills/github-skills-bootstrap/references/check-policy.md").unlink()
        validator.check_lifecycle_policy()
        self.assert_failure("cannot read")

    def test_formatter_configuration_is_protected(self):
        self.mutate("skills/github-skills-review/references/prettier.json", "100", "80")
        validator.check_reference_configs()
        self.assert_failure("prettier config differs")

    def test_version_drift_and_missing_behavioral_case_fail(self):
        version = json.loads((self.root / "plugin.json").read_text())["version"]
        self.mutate("README.md", f"Current plugin version: **{version}**", "Current plugin version: **0.0.0**")
        self.mutate("evals/evals.json", '"live-test-cleanup"', '"removed"')
        validator.check_version_consistency()
        validator.check_policy_evals()
        self.assert_failure("README current plugin version")
        self.assert_failure("missing behavioral eval live-test-cleanup")


if __name__ == "__main__":
    unittest.main()
