Design, build, review, and publish GitHub Skills-style exercises with one coordinating agent and five Agent Skills for learner journeys, workflow-backed validation, and release readiness.

Current plugin version: **3.1.1**

## Behaviour changes in 3.1.1

Markdown links in each `SKILL.md` now stay inside that skill's directory. For shared guidance,
the instructions name the bundled skill and its reference file. The exercise workflow is unchanged.

## Behaviour changes in 3.1.0

- **Verified build owner:** bootstrap supports your own handle or a permitted organization with explicit
  target approval and verified creation or existing-repository permissions. It refuses initial authoring
  in `github`, `skills` or another user's account. The start workflow still keeps `push` enabled and the
  `is_template` guard.
- **Creation belongs to bootstrap:** create the authoring repository and perform the initial push in
  bootstrap, with explicit target, visibility and push approval. Local-first authoring can be pushed
  later in the same phase; an explicitly local-only round reports remote setup as deferred.
- **Destination-first publishing:** the recommended default is a private transfer of your existing
  repository to the GitHub `skills` organization. You can instead specify another destination
  organization for transfer, make the existing private repository public where it resides, or finalize
  an existing private `skills` repository read-only. Publish never creates a repository or performs the
  initial push. Keeping it private without transfer is also valid.
  The `skills` path checks creation permission, applies author settings and rewrites the badge **before**
  transferring with the name unchanged. It never creates in `skills` and stops at private; maintainers
  handle organization settings and any later public release.
- **Check allowlist:** use toolkit `file-exists`, `wait-for-workflow`, `repository-elapsed-time`, and
  `skills/action-keyphrase-checker`. Unsupported assertions are UNGRADED or exact recorded user-approved
  exceptions. Bootstrap never invents custom grading scripts.
- **Consistent design and review:** bundled numbered interview rounds, an adapted official outline
  template/rubric, at most 5 steps, one issue, a 30-60 minute target and an easy first success.
  Review ranks BLOCKING / IMPORTANT / ADVISORY findings and performs a final learner-role pass.
- **Opt-in live tests:** default review remains report-only. Private personal throwaway copies support
  smoke testing or a full walkthrough, with consent before each step and manifest-based cleanup
  (default keep). Private copies consume Actions minutes.
- **Bundled author tools:** pinned upstream guidance and lint/spell configs remain in the plugin, not
  learner repositories. Missing lint tools are skipped; stale/missing snapshot provenance warns.

These are behaviour changes shipped as a minor bump by explicit maintainer decision. The general SemVer
policy below is unchanged.

## Installation

### Copilot CLI

Install directly from this repository:

```shell
copilot plugin install arilivigni/gh-skills-builder
```

> [!WARNING]
> Copilot CLI currently supports direct repository installs but marks them as deprecated. Keep this path as a fallback until this plugin is indexed in a marketplace, then prefer `plugin@marketplace` installs.

Or from within an interactive Copilot session:

```
/plugin install arilivigni/gh-skills-builder
```

> [!NOTE]
> Installing from `arilivigni/gh-skills-builder` performs a direct repository install. You can verify the install with:
> ```shell
> copilot plugin list
> ```
> After install, manage the plugin by name (`gh-skills-builder`) for update and uninstall commands.

To update to the latest version:

```shell
copilot plugin update gh-skills-builder
```

To remove the plugin:

```shell
copilot plugin uninstall gh-skills-builder
```

### Copilot App

1. Open the Copilot App and go to **Plugins**.
2. Select **Add plugin**, then provide `arilivigni/gh-skills-builder`.
3. Confirm install, then enable the plugin for your chat/session.

> [!TIP]
> If you prefer VS Code, open the Command Palette (`⌘⇧P` / `Ctrl+Shift+P`), run **Chat: Plugins**, then install **gh-skills-builder** from the plugin picker.

## Plugin format

Starting with 3.0.1, the package follows [Agent Plugins v1.0.0](https://agent-plugins.org/specification).
Root `plugin.json` contains metadata and the canonical `$schema`, without legacy `agents` or `skills`
arrays. Skills are discovered from `skills/*/SKILL.md`. The orchestrator is a Copilot-specific component
in `com.github.copilot/agents/`, following the
[Copilot CLI plugin reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference#components).

Use a Copilot client that supports Agent Plugins v1.0.0. The plugin, agent, and five skill names are
unchanged from 3.0.0. Other Agent Plugins clients can discover the skills but may ignore the Copilot agent.

## What's Included

### Agent

| Agent | Mention | Role | Tool Access |
| --- | --- | --- | --- |
| **Orchestrator** | `@github-skills-orchestrator` | Runs the full lifecycle as an approval-gated loop, checking in with you after every build round and every review round. | Full coding and test tools |

The orchestrator loads the relevant skill for each phase. Skills own stage-specific requirements; the agent
keeps sequencing, approval gates, and publication authorization explicit.

> [!IMPORTANT]
> Default review reports findings and stops before fixes. Explicit opt-in allows only consent-gated live
> tests in a private personal copy, not edits to the source exercise. This is a behavioral rule, not a restricted tool-permission
> boundary: the orchestrator still has edit tools. Reviewing its own work is not independent review. If you
> need independent review or enforced restricted access, arrange it separately.

**Migrating to 3.0:** The five lifecycle skills now share the `github-skills-` prefix. Update saved prompts,
scripts, and documentation that invoke them by name. The old names have no aliases, and an installed 2.x copy
keeps the old names until you update the plugin. The `@github-skills-orchestrator` agent and the
`gh-skills-builder` plugin name are unchanged.

| 2.x skill | 3.0 skill |
| --- | --- |
| `/orchestrate-github-skills-exercise` | `/github-skills-orchestrate` |
| `/create-github-skills-outline` | `/github-skills-outline` |
| `/bootstrap-github-skills-exercise` | `/github-skills-bootstrap` |
| `/review-github-skills-exercise` | `/github-skills-review` |
| `/publish-github-skills-exercise` | `/github-skills-publish` |

**Migrating to 2.0:** The four specialist agent entry points have been removed. Replace their mentions with
`@github-skills-orchestrator` and invoke the corresponding phase skill, as shown below. Skill names did not
change in 2.0; they were renamed in 3.0.

### Skills

The plugin provides five lifecycle skills:

- `/github-skills-orchestrate` — run the whole loop with approval gates between every round.
- `/github-skills-outline` — run the bundled interview and official template/rubric, approving identity,
  destination, learner journey and allowlist-aware check decisions at Gate 1.
- `/github-skills-bootstrap` — verify the selected owner and permissions, save the approved outline,
  build content with allowlisted grading, and create/push the authoring repository with authorization,
  including local-first setup.
- `/github-skills-review` — report prioritized findings, run installed author tools without adding files to
  the exercise, and optionally run a consent-gated live test with an artifact manifest.
- `/github-skills-publish` — operate on an existing repository: transfer to `skills` privately or another
  organization, or make it public in place; legacy private `skills` finalization is read-only.

### Plugin review versus Copilot PR review

These are separate review mechanisms:

| Review | Where it runs | What it reviews |
| --- | --- | --- |
| `/github-skills-review` | In your Copilot conversation, loaded by the orchestrator | The exercise's learner journey, content, grading, workflow safety and release readiness. It reports findings by default; fixes require a separately approved bootstrap round. |
| GitHub's Copilot PR reviewer | On a GitHub pull request, requested separately | The proposed changes in the pull request, with feedback posted as PR review comments. It is not an agent or Agent Skill bundled with this plugin. |

Running the plugin's review skill does not request a Copilot PR review. Neither review automatically
applies fixes or replaces your approval gates. The orchestrator's review of its own work is not
independent review.

### Template contract reference

`skills/github-skills-bootstrap/references/exercise-template-contract.md` captures the concrete
conventions implemented by [`skills/exercise-template`](https://github.com/skills/exercise-template) and
[`skills/exercise-toolkit`](https://github.com/skills/exercise-toolkit): canonical file names, workflow
skeletons, reusable workflow inputs and outputs, action pins, workflow enable/disable chaining, permission
matrix, grading job shape, and the README, step, and review Markdown skeletons. It also defines the step
and activity rules, activity badge blocks, template variables in step content, the Copy Exercise badge and
README footer, and copy-ready pre-handoff checks. The orchestrator reads it through the bootstrap skill
before writing files, and the review skill runs the same checks.

### Bundled references

The [snapshot manifest](skills/github-skills-orchestrate/references/exercise-creator-snapshot.json)
records source commits and paths from `skills/exercise-creator`, with its
[MIT attribution](skills/github-skills-orchestrate/references/LICENSE.exercise-creator.txt).
This selected, adapted snapshot excludes Codespace setup, sibling-repository links, stale toolkit pins
and upstream instructions to make a repository public. Lifecycle runs read the bundled material, not
live upstream guidance; the explicit toolkit-tag check is separate.

- [Interview protocol](skills/github-skills-orchestrate/references/interview-protocol.md)
- [Outline template](skills/github-skills-outline/references/exercise-outline-template.md) and
  [quality rubric](skills/github-skills-outline/references/outline-quality-rubric.md)
- [Authoring and transition guide](skills/github-skills-bootstrap/references/exercise-authoring.md) and
  [check policy](skills/github-skills-bootstrap/references/check-policy.md)
- [Bootstrap repository setup](skills/github-skills-bootstrap/references/repository-setup.md)
- [Review checklist](skills/github-skills-review/references/review-checklist.md) and
  [testing/cleanup guide](skills/github-skills-review/references/testing-guide.md)
- [Repository settings and maintainer handoff](skills/github-skills-publish/references/repository-settings.md)

## Quick Start

**See a complete example.** [Turn any idea into a Hands-on GitHub Exercise](https://arilivigni.github.io/gh-skills-builder-workshop/)
walks through turning a Tailspin Toys onboarding idea into three learner steps. Watch the trailer,
follow the slides, or copy the prompts. Presenting it yourself? The
[workshop README](https://github.com/arilivigni/gh-skills-builder-workshop/blob/main/README.md)
links to the run of show, speaker notes, and rehearsal checklist.

### Orchestrated (recommended)

```
@github-skills-orchestrator I want to build a GitHub Skills exercise that teaches [topic].
Use /github-skills-orchestrate and check in with me after every build and review round.
```

### Lifecycle overview

One orchestrator agent loads five Agent Skills directly: the orchestration skill coordinates the four
phase skills below. They are not separate specialist agents. Diamonds mark user approval gates;
the review-to-bootstrap loop applies only the fixes you approve.

```mermaid
flowchart TD
    IDEA["Exercise idea"] --> AGENT["Agent: @github-skills-orchestrator"]
    AGENT --> FLOW["Skill: /github-skills-orchestrate<br/>Phases, approvals and resumption"]
    FLOW --> OUTLINE["1. /github-skills-outline<br/>Objectives, scenario, steps, checks and destination"]
    OUTLINE --> G1{"Gate 1: approve outline?"}
    G1 -- Revise --> OUTLINE
    G1 -- Approve --> BUILD["2. /github-skills-bootstrap<br/>Build files; authorized creation and initial push<br/>Your handle or a permitted organization"]
    BUILD --> G2{"Gate 2: approve build?"}
    G2 -- Changes --> BUILD
    G2 -- Approve --> REVIEW["3. /github-skills-review<br/>Report findings; no automatic fixes"]
    REVIEW -. Explicit opt-in .-> TEST["Private test copy in your handle<br/>Approve each step<br/>Cleanup defaults to KEEP"]
    TEST --> REVIEW
    REVIEW --> G3{"Gate 3: review decision"}
    G3 -- Approve specific fixes --> BUILD
    G3 -- No blockers and your sign-off --> PUBLISH["4. /github-skills-publish<br/>Existing pushed repository only"]
    PUBLISH --> G4{"Gate 4: authorize exact operation"}
    G4 -- Recommended --> SKILLS["Transfer privately to github.com/skills<br/>Keep repository name; STOP PRIVATE<br/>Maintainers handle public release"]
    G4 -- Another organization --> ORG["Transfer existing repository<br/>to your chosen organization"]
    G4 -- Same location --> PUBLIC["Private to public<br/>Keep owner and repository name<br/>Not for skills-owned repositories"]
    PUBLISH -. Keep private .-> KEEP["Readiness notes only<br/>No transfer or visibility change"]
    PUBLISH -. Already private in skills .-> LEGACY["Read-only finalization<br/>Maintainer handoff"]
```

Bootstrap supports local-first or remote-first setup, with separate authorization for repository
creation and push; outline approval alone is not that authorization. It never starts in `github` or
`skills`. An explicitly local-only build keeps remote setup pending in bootstrap, not publish.
Existing exercises resume at the phase supported by their recorded state; without review sign-off,
the orchestrator returns to review. See the [full lifecycle procedure](skills/github-skills-orchestrate/SKILL.md).

### Phase by phase

#### 1. Create the exercise outline

```
@github-skills-orchestrator I want to teach [topic] as a 30-minute GitHub Skills exercise.
Use /github-skills-outline to define objectives, learner steps, and validation ideas.
```

#### 2. Bootstrap the repository

```
@github-skills-orchestrator Use the approved outline to scaffold the exercise.
Use /github-skills-bootstrap to create README content, steps, workflows, and validation guidance.
Build locally first, then confirm the target in my handle or a permitted organization and its visibility
before creating the remote and pushing.
```

#### 3. Review before launch

```
@github-skills-orchestrator Review this exercise for learner clarity, validation reliability, workflow safety, and accessibility.
Use /github-skills-review, prioritize release blockers, and report findings without editing files.
```

#### 4. Prepare for publication

```
@github-skills-orchestrator Prepare this exercise for release.
Use /github-skills-publish to produce validation evidence, PR description, release notes, and remaining risks.
```

To contribute an official exercise:

```
@github-skills-orchestrator Use /github-skills-publish to prepare my existing exercise for a private transfer to skills.
Rewrite the Copy Exercise badge before transfer and wait for my explicit authorization. Stop at private.
```

The default offer is a private transfer to `skills`. For another destination, specify its organization
login; the existing repository can be transferred there instead, including org-to-org transfers.
Alternatively, publish can make an existing private repository public without changing its owner/name.
This option is not available for `skills`; its maintainers handle public release. Public exposure needs
explicit approval, and keeping the repository private without transfer is also valid. Destination
selection and release notes are not publication authorization.

## How It Works

The plugin splits exercise creation into four focused phases so the human can approve the learning design before repository automation is generated:

- **Outline first** — define the learner outcome, scenario, exercise title, repository name, steps, and validation signals. Every step needs one Theory block and one or more Activity blocks, numbered when there are several.
- **Bootstrap second** — verify the selected personal or organization owner and permissions before
  writing, then create or update assets only after outline approval, starting with the saved outline and
  README identity. Create the GitHub repository and push here with authorization, either remote-first or
  after building locally.
- **Review third** — catch weak validation, unsafe workflow behavior, unclear learner instructions, inconsistent step and activity structure, a broken Copy Exercise badge, and accessibility issues.
- **Publish last** — use the existing pushed repository for an authorized transfer or private-to-public
  release in place. Local-only content returns to bootstrap for remote setup rather than being uploaded here.

The Orchestrator agent runs these phases as a loop with four gates and **stops for a user check-in after every
build round and every review round**, so work is never chained build → review → build without a user
check-in. Approved fixes run through the bootstrap skill; after build approval, the review skill is loaded
again before publication can proceed.

## Exercise conventions

Exercises generated by this plugin follow the [`skills/exercise-template`](https://github.com/skills/exercise-template) contract:

- `.github/workflows/0-start-exercise.yml` posts Step 1. After that,
  `.github/steps/N-step.md` ↔ `.github/workflows/N-step.yml` ↔ workflow `name: Step N`. The final workflow
  keeps the `N-step.yml` name, is named `Step N # Last step of the exercise`, and posts
  `.github/steps/x-review.md`.
- All source-template workflows are disabled before publication. In a learner copy, Step 0 starts on
  `push`, disables numbered workflows and enables Step 1; each step then enables the next.
- Use at most 5 steps and one issue. Target 30-60 minutes and an easy first success.
- Grading follows the inline `check_step_work` pattern, the four-action allowlist and recorded exception
  policy; it is not a toolkit reusable grading workflow.
- Every step starts with `## Step N:` and has exactly one `📖 Theory` block with real content. A step with
  one activity uses `### ⌨️ Activity:`; a step with several numbers them `### ⌨️ Activity 1:`,
  `### ⌨️ Activity 2:`, and so on.
- Every activity uses `1.`-numbered instructions and has its own `Having trouble? 🤷` block. The final
  activity ends with "Wait a moment for Mona to check your work, provide feedback, and share the next lesson."
- Copilot prompts and terminal commands inside an activity use badge-led blockquotes. Copilot Chat, app, and
  IDE prompts use the Prompt badge; prompts typed in a Copilot CLI session use the CLI Prompt badge; shell
  commands use the Terminal badge:

  > ![Static Badge](https://img.shields.io/badge/Prompt-text?style=for-the-badge&logo=github-copilot&logoColor=white&labelColor=purple&color=purple)
  >
  > ```prompt
  > Summarize the changes in this pull request.
  > ```

  > ![Static Badge](https://img.shields.io/badge/CLI-Prompt-text?style=flat-square&logo=github-copilot&labelColor=8250df&color=fbefff)
  >
  > ```prompt
  > Explain what this workflow does.
  > ```

  > ![Static Badge](https://img.shields.io/badge/Terminal-text?logo=gnometerminal&labelColor=0969da&color=ddf4ff)
  >
  > ```bash
  > gh repo view
  > ```

- The README has exactly one Copy Exercise button under `### How to start this exercise`, using the image
  from the [`skills/exercise-template` README](https://github.com/skills/exercise-template/blob/main/README.md)
  unchanged. Only its link parameters change: `template_owner`, `template_name`, `name=skills-<repository>`,
  `description=Exercise:+<Title>`, and `visibility`.

  ![Copy Exercise](https://img.shields.io/badge/Copy%20Exercise-%E2%86%92-1f883d?style=for-the-badge&logo=github&labelColor=197935)

- The README ends with a `---` rule and a `&copy; <year> <holder>` footer that matches `LICENSE`.

## Companion Instructions

Agent Plugins v1.0.0 standardizes skills and MCP servers, with other components supplied through client
extensions. This plugin includes `instructions/github-skills-exercises.instructions.md` as an optional
companion file to copy into exercise repositories; it is not automatically loaded as plugin instructions.

## Evaluation

Test prompts are in `evals/evals.json`. They cover outline creation, exercise naming, bootstrap planning, quality review,
publish readiness, direct skill routing, report-only review and approved fix rounds, orchestrated loop
handling, org-to-org transfer, multi-activity steps that follow the template, and review findings for
inconsistent activities, badge blocks, and the Copy Exercise badge and footer. Version 3.1.0 adds owner
refusals, unsupported-check decisions, transfer/public-in-place choices, local-first bootstrap and remote
creation ownership, live-test cleanup consent, bundled interviews and hard limits. These prompts describe
behavioral expectations; they do not enforce permissions or establish independent review.

## Release process (SemVer)

This plugin follows strict semantic versioning:

| Change type | Version bump | Examples |
| --- | --- | --- |
| Breaking behavior or contract changes | **MAJOR** (`X.0.0`) | Renaming/removing expected capabilities or changing required usage patterns |
| New non-breaking capabilities | **MINOR** (`X.Y.0`) | Adding agents, skills, or non-breaking plugin features |
| Fixes and non-breaking maintenance | **PATCH** (`X.Y.Z`) | Bug fixes, docs updates, wording improvements |

### CI gate

`.github/workflows/plugin-ci.yml` runs on pull requests and pushes to `main` and validates:
- root `plugin.json` syntax, Agent Plugins v1.0.0 fields and schema identifier, and absence of legacy manifests
- Copilot agent discovery under `com.github.copilot/agents/` and skill discovery under `skills/`
- agent and skill frontmatter parsed as YAML, with non-empty top-level `name` and `description` strings (including indented, folded, and literal descriptions)
- local markdown links in `README.md` through the content validator (missing optional snapshot
  provenance warns; missing required targets still fail)
- content consistency via `scripts/validate-content.py`
- packaging regression tests via `python3 -m unittest discover -s scripts -p 'test_*.py'`

### Content validation

`scripts/validate-content.py` guards the conventions this plugin teaches. Run it locally:

```shell
python3 -m pip install -r scripts/requirements.txt
python3 scripts/validate-content.py          # offline checks
python3 scripts/validate-content.py --online # also verify the pinned toolkit tag resolves
python3 -m unittest discover -s scripts -p 'test_*.py'
```

It checks that:

| Check | Catches |
| --- | --- |
| Manifest format | Legacy manifest locations, a missing or incorrect schema identifier, unsupported top-level fields, or malformed metadata. |
| Agent frontmatter | Missing `name`/`description`, names that are not lowercase kebab-case, or names that disagree with the filename under `com.github.copilot/agents/`. |
| Lifecycle topology | Anything other than the single orchestrator and five lifecycle skills, obsolete specialist-agent mentions, or pre-3.0 skill names in maintained plugin content. A pre-3.0 name is allowed only on a line that also names its replacement, such as a migration table row. |
| Skill discovery | Missing `SKILL.md` files, missing skill metadata, or names that disagree with the immediate child directory under `skills/`. No manifest registration is needed. |
| Skill links | Inline Markdown links to missing files or files outside the owning skill's directory. For shared material, name the bundled skill and its `references/` file instead. |
| Code fence balance | An unclosed fence that silently swallows the rest of a document. |
| YAML blocks | A workflow skeleton that does not parse. These get copy-pasted into real exercises. |
| Toolkit ref consistency | Mixed `skills/exercise-toolkit` refs, for example bumping nine of ten pins. |
| Contract self-consistency | The contract's own skeletons breaking the rules they teach: a step skeleton without exactly one Theory, consistent activity headings, `1.` instructions, a `Having trouble` block per activity, and the Mona line in the final activity; a README skeleton without one Copy Exercise badge and the footer; a final workflow without the last-step marker; or a missing required section. |
| Badge canonicalization | Restyled or recolored prompt, terminal, or Copy Exercise badges. |
| Badge blocks | A prompt or terminal badge split from its blockquote, missing the bare `>` line, using alt text other than `Static Badge`, or followed by the wrong fence language (`prompt` for Prompt and CLI Prompt, `bash` for Terminal). |
| Pinned tag resolves (`--online`) | Pinning a draft release, whose git tag does not exist and which breaks every generated workflow. |
| Lifecycle policy | Missing owner hard stop, bootstrap creation/push ownership, transfer/public-release gates, allowlist, severity mapping, interview or cleanup clauses; unsafe automatic bootstrap pushes or creation commands in publish. |
| Executable grading skeletons | Extra/renamed job roles, non-allowlisted grading or transition actions/commands, missing START/END markers, results rows, failure gate or grading dependency; lost start push/guard. |
| Bundled references | Missing teaching material or changed lint/spell configuration. Stale or missing provenance emits a warning, not a failure. |
| README links | Missing local targets or links escaping the plugin root. The optional snapshot manifest is handled by the warning-only provenance check. |
| Version and eval coverage | README/manifest/eval version mismatch or missing required behavioral scenarios. |

These are deterministic content and skeleton checks, not a proof of model adherence or a live exercise
walkthrough. The eval prompts require a separate behavioral evaluation; remote transfer/live-test
procedures are not executed by plugin CI.

### Deployment plan

1. Merge to `main` only after CI is green.
2. Bump root `plugin.json` to the intended release version **before** releasing, and confirm it:

   ```shell
   python3 scripts/validate-content.py
   grep '"version"' plugin.json
   ```

3. Validate install paths (use direct repo install as fallback until marketplace listing is available):

   ```shell
   copilot plugin install arilivigni/gh-skills-builder
   copilot plugin list
   ```

4. Release from `main` by dispatching the `Release` workflow. It tags and publishes for you:

   ```shell
   gh workflow run Release --ref main -f version=X.Y.Z
   ```

   Leave `version` blank to use the manifest value. The workflow refuses to run from any ref other than
   `main`, rejects a version that does not match `plugin.json`, then creates the annotated tag and the
   release with generated notes.

5. Verify the published release and that its tag resolves to the intended commit:

   ```shell
   gh release view vX.Y.Z --json tagName,isDraft,targetCommitish
   gh api repos/arilivigni/gh-skills-builder/git/ref/tags/vX.Y.Z --jq .ref
   ```

> [!IMPORTANT]
> Do not tag by hand. `git tag vX.Y.Z && git push` bypasses the workflow's version check, which is how
> `v1.0.3` shipped while `plugin.json` still read `1.0.2`. Releasing through the workflow makes that
> mismatch impossible.

> [!WARNING]
> Do not use the workflow's `draft` input for a normal release. A draft release has no git tag, so anything
> pinning `@vX.Y.Z` fails to resolve.
