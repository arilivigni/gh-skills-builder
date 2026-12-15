#!/usr/bin/env python3
"""Validate plugin content consistency.

Deterministic, offline checks that protect the conventions this plugin teaches.
Run locally with:

    python3 scripts/validate-content.py

Use --online to additionally verify that the pinned exercise-toolkit tag
resolves on GitHub. That check needs network access and is run in the pull
request gate, where it only fails on a definitive 404; other network errors
warn instead, so it does not make CI flaky.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import textwrap
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
AGENT_PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
AGENT_DIRECTORY = Path("com.github.copilot/agents")

CANONICAL_BADGES = {
    "chat-prompt": "https://img.shields.io/badge/Prompt-text?style=for-the-badge&logo=github-copilot&logoColor=white&labelColor=purple&color=purple",
    "cli-prompt": "https://img.shields.io/badge/CLI-Prompt-text?style=flat-square&logo=github-copilot&labelColor=8250df&color=fbefff",
    "terminal": "https://img.shields.io/badge/Terminal-text?logo=gnometerminal&labelColor=0969da&color=ddf4ff",
}

# Each badge introduces a blockquote whose fence language is fixed.
BADGE_FENCES = {
    CANONICAL_BADGES["chat-prompt"]: "prompt",
    CANONICAL_BADGES["cli-prompt"]: "prompt",
    CANONICAL_BADGES["terminal"]: "bash",
}

COPY_EXERCISE_IMAGE = "https://img.shields.io/badge/Copy%20Exercise-%E2%86%92-1f883d?style=for-the-badge&logo=github&labelColor=197935"

MONA_LINE = "1. Wait a moment for Mona to check your work, provide feedback, and share the next lesson."

CONTRACT = Path("skills/github-skills-bootstrap/references/exercise-template-contract.md")
SNAPSHOT = Path("skills/github-skills-orchestrate/references/exercise-creator-snapshot.json")
CHECK_ACTIONS = {
    "skills/exercise-toolkit/actions/file-exists",
    "skills/exercise-toolkit/actions/wait-for-workflow",
    "skills/exercise-toolkit/actions/repository-elapsed-time",
    "skills/action-keyphrase-checker",
}
INFRASTRUCTURE_ACTIONS = {"actions/checkout", "GrantBirki/comment", "peter-evans/find-comment"}
TOOLKIT_WORKFLOWS = {"start-exercise.yml", "find-exercise-issue.yml", "finish-exercise.yml"}
INITIALIZATION_GUARD = (
    "github.event_name != 'push' || github.ref != 'refs/heads/main' || !github.event.created"
)
SNAPSHOT_FILES = {
    "skills/github-skills-outline/references/exercise-outline-template.md",
    "skills/github-skills-outline/references/outline-quality-rubric.md",
    "skills/github-skills-bootstrap/references/exercise-authoring.md",
    "skills/github-skills-review/references/review-checklist.md",
    "skills/github-skills-review/references/testing-guide.md",
    "skills/github-skills-publish/references/repository-settings.md",
    *(f"skills/github-skills-review/references/{name}.json"
      for name in ("markdownlint", "cspell", "prettier")),
}

# Skill names before 3.0, mapped to their replacements.
RENAMED_SKILLS = {
    "orchestrate-github-skills-exercise": "github-skills-orchestrate",
    "create-github-skills-outline": "github-skills-outline",
    "bootstrap-github-skills-exercise": "github-skills-bootstrap",
    "review-github-skills-exercise": "github-skills-review",
    "publish-github-skills-exercise": "github-skills-publish",
}

failures: list[str] = []


def fail(check: str, message: str) -> None:
    failures.append(f"[{check}] {message}")


def markdown_files() -> list[Path]:
    return sorted(
        p
        for p in ROOT.glob("**/*.md")
        if ".git/" not in str(p.relative_to(ROOT)) and "node_modules" not in str(p)
    )


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def required_text(relative: str | Path, check: str) -> str:
    path = ROOT / relative
    if not contained_component(path, check):
        return ""
    try:
        return read(path)
    except OSError as error:
        fail(check, f"cannot read {relative}: {error}")
        return ""


def contained_component(path: Path, check: str) -> bool:
    try:
        path.resolve().relative_to(ROOT.resolve())
    except (ValueError, OSError, RuntimeError) as error:
        fail(check, f"{path.relative_to(ROOT)}: path must resolve within the plugin root ({error})")
        return False
    return True


def frontmatter(text: str) -> str | None:
    match = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", text, flags=re.DOTALL)
    return match.group(1) if match else None


def frontmatter_metadata(block: str, path: Path, check: str) -> dict[str, str] | None:
    try:
        import yaml
    except ImportError:
        fail(check, "PyYAML is not installed; cannot validate frontmatter")
        return None

    rel = path.relative_to(ROOT)
    try:
        metadata = yaml.safe_load(block)
    except yaml.YAMLError as error:
        fail(check, f"{rel}: frontmatter does not parse: {error}")
        return None
    if not isinstance(metadata, dict):
        fail(check, f"{rel}: frontmatter must be a YAML mapping")
        return None

    values: dict[str, str] = {}
    for field in ("name", "description"):
        if field not in metadata:
            fail(check, f"{rel}: missing required field '{field}'")
        elif not isinstance(metadata[field], str) or not metadata[field].strip():
            fail(check, f"{rel}: field '{field}' must be a non-empty string")
        else:
            values[field] = metadata[field]
    return values


def check_manifest() -> None:
    """Validate the closed Agent Plugins v1.0.0 manifest without network access."""
    for legacy in (".github/plugin/plugin.json", ".plugin/plugin.json", ".claude-plugin/plugin.json"):
        if (ROOT / legacy).exists():
            fail("manifest", f"remove legacy manifest {legacy}; use root plugin.json")
    if not contained_component(ROOT / "plugin.json", "manifest"):
        return
    try:
        manifest = json.loads(read(ROOT / "plugin.json"))
    except (OSError, ValueError) as error:
        fail("manifest", f"cannot read root plugin.json: {error}")
        return
    if not isinstance(manifest, dict):
        fail("manifest", "plugin.json must contain an object")
        return

    allowed = {
        "$schema", "name", "version", "description", "author", "homepage",
        "repository", "license", "keywords", "extensions",
    }
    for key in sorted(manifest.keys() - allowed):
        fail("manifest", f"unknown top-level field '{key}'")
    if manifest.get("$schema") != AGENT_PLUGIN_SCHEMA:
        fail("manifest", f"$schema must be {AGENT_PLUGIN_SCHEMA}")
    name = manifest.get("name")
    if (not isinstance(name, str) or not 1 <= len(name) <= 64
            or not re.fullmatch(r"(?!.*(?:--|\.\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?", name)):
        fail("manifest", "name must follow Agent Plugins naming constraints")
    for key in ("version", "description", "homepage", "repository", "license"):
        if key in manifest and not isinstance(manifest[key], str):
            fail("manifest", f"{key} must be a string")
    for key in ("version", "description"):
        if not isinstance(manifest.get(key), str) or not manifest[key].strip():
            fail("manifest", f"{key} must be non-empty for the marketplace listing")
    if "author" in manifest:
        author = manifest["author"]
        if (not isinstance(author, dict) or set(author) - {"name", "email", "url"}
                or any(not isinstance(value, str) for value in author.values())):
            fail("manifest", "author may contain only name, email and url strings")
    if "keywords" in manifest:
        keywords = manifest["keywords"]
        if not isinstance(keywords, list) or any(not isinstance(value, str) for value in keywords):
            fail("manifest", "keywords must be an array of strings")
    if "extensions" in manifest:
        extensions = manifest["extensions"]
        if not isinstance(extensions, dict) or any(not isinstance(value, dict) for value in extensions.values()):
            fail("manifest", "extensions must map client namespaces to objects")


def check_agents() -> None:
    """Validate Copilot-specific agent discovery and frontmatter."""
    if not contained_component(ROOT / AGENT_DIRECTORY, "agents"):
        return
    agents = sorted((ROOT / AGENT_DIRECTORY).glob("*.agent.md"))
    if not agents:
        fail("agents", f"no agent files found in {AGENT_DIRECTORY}/")
        return

    for path in agents:
        rel = path.relative_to(ROOT)
        if not contained_component(path, "agents"):
            continue
        block = frontmatter(read(path))
        if block is None:
            fail("agents", f"{rel}: missing frontmatter block")
            continue

        keys = frontmatter_metadata(block, path, "agents")
        if keys is None:
            continue
        name = keys.get("name")
        if name is None:
            continue

        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
            fail("agents", f"{rel}: agent name '{name}' must be lowercase kebab-case")

        expected = path.name[: -len(".agent.md")]
        if name != expected:
            fail("agents", f"{rel}: agent name '{name}' does not match filename stem '{expected}'")


def check_skill_discovery() -> None:
    """Skills are discovered from immediate children of skills/, not a manifest list."""
    if not contained_component(ROOT / "skills", "skills"):
        return
    if not (ROOT / "skills").is_dir():
        fail("skills", "missing skills/ directory")
        return
    for directory in sorted((ROOT / "skills").iterdir()):
        if not directory.is_dir():
            continue
        path = directory / "SKILL.md"
        if not contained_component(directory, "skills") or not contained_component(path, "skills"):
            continue
        if not path.is_file():
            fail("skills", f"{directory.relative_to(ROOT)}: missing SKILL.md")
            continue
        content = read(path)
        block = frontmatter(content)
        if block is None:
            fail("skills", f"{path.relative_to(ROOT)}: missing frontmatter block")
            continue
        keys = frontmatter_metadata(block, path, "skills")
        if keys is None:
            continue
        if keys.get("name") != directory.name:
            fail("skills", f"{path.relative_to(ROOT)}: name must match skill directory")
        check_skill_links(path, content)


def scan_fences(content: str) -> tuple[list[str], list[int]]:
    """Return prose lines and line numbers of fences left open in their container."""
    prose = []
    unclosed = []
    marker = ""
    quote_depth = opened_at = 0
    for number, line in enumerate(content.splitlines(), 1):
        prefix = re.match(r"(?: {0,3}>[ \t]?)*", line)
        depth = prefix[0].count(">")
        fence = re.fullmatch(r" {0,3}(`{3,}|~{3,})(.*)", line[prefix.end():])
        if marker and depth < quote_depth:
            unclosed.append(opened_at)
            marker = ""
        if marker:
            if depth == quote_depth and fence and fence[1].startswith(marker) and not fence[2].strip():
                marker = ""
        elif fence and not (fence[1][0] == "`" and "`" in fence[2]):
            marker, quote_depth, opened_at = fence[1], depth, number
        else:
            prose.append(line)
    if marker:
        unclosed.append(opened_at)
    return prose, unclosed


def check_skill_links(path: Path, content: str) -> None:
    """Check inline file links, not examples of learner markup in code spans or fences."""
    directory = path.parent.resolve()
    lines, _ = scan_fences(content)
    prose = re.sub(r"`[^`\n]+`", "", "\n".join(lines))
    for match in re.finditer(r"\[[^\]\n]*\]\([ \t]*(?:<([^>\n]+)>|([^\s)]+))", prose):
        target = match.group(1) or match.group(2)
        try:
            link = urlparse(target)
            if link.scheme or link.netloc or not link.path:
                continue
            relative = Path(unquote(link.path))
            reference = (directory / relative).resolve()
        except (ValueError, OSError, RuntimeError) as error:
            fail("skills", f"{path.relative_to(ROOT)}: invalid skill reference {target}: {error}")
            continue
        if relative.is_absolute() or not reference.is_relative_to(directory):
            fail("skills", f"{path.relative_to(ROOT)}: link outside skill directory: {target}")
        elif not reference.exists():
            fail("skills", f"{path.relative_to(ROOT)}: missing skill reference: {target}")


def check_lifecycle_topology() -> None:
    expected_agent = AGENT_DIRECTORY / "github-skills-orchestrator.agent.md"
    agents = {p.relative_to(ROOT) for p in (ROOT / AGENT_DIRECTORY).glob("*.agent.md")}
    if agents != {expected_agent}:
        fail("lifecycle", f"expected only {expected_agent}; found {sorted(str(p) for p in agents)}")
    if (ROOT / "agents").exists():
        fail("lifecycle", f"legacy agents/ is not discovered; use {AGENT_DIRECTORY}/")

    expected_skills = {
        "github-skills-orchestrate",
        "github-skills-outline",
        "github-skills-bootstrap",
        "github-skills-review",
        "github-skills-publish",
    }
    on_disk = {p.parent.name for p in ROOT.glob("skills/*/SKILL.md")}
    if on_disk != expected_skills:
        fail("lifecycle", "expected exactly the five lifecycle skills under skills/")

    paths = markdown_files() + [ROOT / "evals/evals.json"]
    agent_reference = re.compile(
        r"@github-skills-[a-z0-9]+(?:-[a-z0-9]+)*"
        r"|\bgithub-skills-(?:outline-architect|exercise-builder|quality-reviewer|publisher)\b"
    )
    for path in paths:
        for name in agent_reference.findall(read(path)):
            if name != "@github-skills-orchestrator":
                fail("lifecycle", f"{path.relative_to(ROOT)}: obsolete specialist-agent reference {name}")

    # A line may name a pre-3.0 skill only alongside its replacement, as in a migration table row.
    for path in paths:
        for lineno, line in enumerate(read(path).splitlines(), start=1):
            for old, new in RENAMED_SKILLS.items():
                if re.search(rf"\b{old}\b", line) and not re.search(rf"(?<![\w-]){new}(?![\w-])", line):
                    fail(
                        "lifecycle",
                        f"{path.relative_to(ROOT)}:{lineno}: obsolete skill name {old}; use {new}",
                    )


def check_fence_balance() -> None:
    """An unbalanced code fence silently swallows the rest of a document.

    Fences inside blockquotes count too: this repository documents workflow
    skeletons and activity blocks as `> ```yaml` inside blockquotes, and an
    unclosed one there breaks rendering exactly the same way.
    """
    for path in markdown_files():
        rel = path.relative_to(ROOT)
        _, unclosed = scan_fences(read(path))
        for opened_at in unclosed:
            fail("fences", f"{rel}: unclosed code fence opened at line {opened_at}")


def check_yaml_blocks() -> None:
    """Workflow skeletons get copy-pasted into real exercises, so a skeleton
    that does not parse ships a broken exercise."""
    try:
        import yaml
    except ImportError:
        fail("yaml", "PyYAML is not installed; cannot validate YAML snippets")
        return

    total = 0
    for path in markdown_files():
        rel = path.relative_to(ROOT)
        text = read(path)
        for match in re.finditer(r"^([ ]*)```yaml\n(.*?)^\1```$", text, flags=re.DOTALL | re.MULTILINE):
            total += 1
            line = text[: match.start()].count("\n") + 1
            try:
                yaml.safe_load(textwrap.dedent(match.group(2)))
            except Exception as error:  # noqa: BLE001 - surface any parse problem
                fail("yaml", f"{rel}:{line}: YAML block does not parse: {error}")

    if total == 0:
        fail("yaml", "no YAML blocks found; the contract reference should contain workflow skeletons")


def _walk(node):
    """Yield every mapping in a parsed YAML document."""
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from _walk(value)


def collect_toolkit_refs() -> dict[str, set[str]]:
    """Collect every exercise-toolkit ref, in both the `uses:` and the toolkit
    `actions/checkout` `ref:` form.

    Parsing the YAML rather than grepping matters here: `0-start-exercise.yml`
    contains `ref: main` for a checkout of the *exercise* repository, which a
    naive `ref:` grep would wrongly report as an unpinned toolkit ref.
    """
    try:
        import yaml
    except ImportError:
        return {}

    refs: dict[str, set[str]] = {}

    def record(ref: str, where: str) -> None:
        refs.setdefault(ref, set()).add(where)

    for path in markdown_files():
        rel = str(path.relative_to(ROOT))
        text = read(path)

        for match in re.finditer(r"^([ ]*)```yaml\n(.*?)^\1```$", text, flags=re.DOTALL | re.MULTILINE):
            try:
                document = yaml.safe_load(textwrap.dedent(match.group(2)))
            except Exception:  # noqa: BLE001 - reported by check_yaml_blocks
                continue

            for mapping in _walk(document):
                uses = mapping.get("uses")
                if isinstance(uses, str) and uses.startswith("skills/exercise-toolkit"):
                    # A `uses:` with no `@ref` follows the toolkit default
                    # branch, exactly like an unpinned checkout.
                    ref = uses.rsplit("@", 1)[1].strip() if "@" in uses else ""
                    record(ref or "(unpinned)", rel)

                if mapping.get("repository") == "skills/exercise-toolkit":
                    # A checkout with no `ref` follows the toolkit's default
                    # branch, which is the `@main` problem by another name.
                    ref = mapping.get("ref")
                    record(str(ref).strip() if ref is not None and str(ref).strip() else "(unpinned)", rel)

        # Refs mentioned in prose, outside any YAML block. Placeholders such as
        # `@<ref>` are documentation, not real pins.
        for ref in re.findall(r"exercise-toolkit[^\s`\"']*@([^\s`\"')]+)", text):
            if "<" in ref or ">" in ref or ref in {"ref", "tag"}:
                continue
            record(ref, rel)

    return refs


def check_toolkit_refs() -> str | None:
    """The contract tells authors never to mix toolkit refs and never to use
    `@main`. The contract itself must obey both rules, and the check must be
    able to see a non-semver ref in order to reject it."""
    refs = collect_toolkit_refs()
    if not refs:
        fail("toolkit-ref", "no exercise-toolkit references found")
        return None

    tag_pattern = re.compile(r"^v[0-9]+\.[0-9]+\.[0-9]+$")

    non_tags = {ref: where for ref, where in refs.items() if not tag_pattern.fullmatch(ref)}
    for ref, where in sorted(non_tags.items()):
        fail("toolkit-ref", f"exercise-toolkit ref '{ref}' is not a release tag (in {', '.join(sorted(where))})")

    tags = {ref for ref in refs if tag_pattern.fullmatch(ref)}
    if len(tags) > 1:
        fail("toolkit-ref", f"mixed exercise-toolkit refs: {sorted(tags)}")
        return None

    if non_tags:
        return None

    return next(iter(tags)) if tags else None


def _markdown_block(text: str, heading: str) -> str | None:
    """Return the first ```markdown block that follows `heading`."""
    match = re.search(re.escape(heading) + r".*?^```markdown\n(.*?)^```$", text, flags=re.DOTALL | re.MULTILINE)
    return match.group(1) if match else None


def _check_step_skeleton(name: str, skeleton: str, numbered: bool) -> None:
    """A step skeleton must obey the step anatomy the contract imposes: one
    Theory with content, then either one unnumbered activity or activities
    numbered from 1, each with lazy `1.` instructions and its own recovery
    block, and only the final activity ending with the Mona instruction."""
    if skeleton.count("### 📖 Theory:") != 1:
        fail("contract", f"{name} must contain exactly one '### 📖 Theory:' heading")

    theory = re.search(r"### 📖 Theory:[^\n]*\n(.*?)(?=^#{1,3} )", skeleton, flags=re.DOTALL | re.MULTILINE)
    if theory is None or not [line for line in theory.group(1).splitlines() if line.strip()]:
        fail("contract", f"{name}'s Theory block has no content")

    parts = re.split(r"^(### ⌨️ Activity[^\n]*)\n", skeleton, flags=re.MULTILINE)
    activities = list(zip(parts[1::2], parts[2::2]))
    if numbered:
        expected = [f"### ⌨️ Activity {index}:" for index in range(1, len(activities) + 1)]
        if len(activities) < 2 or any(not heading.startswith(want) for (heading, _), want in zip(activities, expected)):
            fail("contract", f"{name} must number two or more activities from '### ⌨️ Activity 1:' with no gaps")
    elif len(activities) != 1 or not activities[0][0].startswith("### ⌨️ Activity:"):
        fail("contract", f"{name} must contain exactly one '### ⌨️ Activity:' heading")

    for index, (heading, body) in enumerate(activities, 1):
        if not re.search(r"^1\.\s+\S", body, flags=re.MULTILINE):
            fail("contract", f"{name}: '{heading}' has no numbered instructions")
        if re.search(r"^(?:[2-9]|\d{2,})\.\s", body, flags=re.MULTILINE):
            fail("contract", f"{name}: '{heading}' must number every instruction '1.'")
        if "<summary>Having trouble? 🤷</summary>" not in body:
            fail("contract", f"{name}: '{heading}' has no 'Having trouble? 🤷' block")
        last = index == len(activities)
        if last and MONA_LINE not in body:
            fail("contract", f"{name}: the final activity must end with '{MONA_LINE}'")
        if not last and MONA_LINE in body:
            fail("contract", f"{name}: only the final activity ends with the Mona instruction")


def check_contract_self_consistency() -> None:
    """The contract imposes step, README, and workflow rules. Its own skeletons
    must satisfy those rules, or the plugin contradicts itself."""
    path = ROOT / CONTRACT
    if not path.exists():
        fail("contract", f"{CONTRACT} is missing")
        return

    text = read(path)
    single = _markdown_block(text, "## Step skeleton")
    if single is None:
        fail("contract", "step skeleton block not found in the contract reference")
    else:
        _check_step_skeleton("step skeleton", single, numbered=False)

    several = _markdown_block(text, "### Step with several activities")
    if several is None:
        fail("contract", "multi-activity step skeleton block not found in the contract reference")
    else:
        _check_step_skeleton("multi-activity step skeleton", several, numbered=True)

    readme = _markdown_block(text, "## README skeleton")
    if readme is None:
        fail("contract", "README skeleton block not found in the contract reference")
    else:
        start = readme.find("### How to start this exercise")
        if readme.count(COPY_EXERCISE_IMAGE) != 1 or start < 0 or readme.find(COPY_EXERCISE_IMAGE) < start:
            fail("contract", "README skeleton must have exactly one canonical Copy Exercise badge under '### How to start this exercise'")
        lines = [line.strip() for line in readme.splitlines() if line.strip()]
        if len(lines) < 2 or lines[-2] != "---" or not lines[-1].startswith("&copy;"):
            fail("contract", "README skeleton must end with a '---' rule and the '&copy;' footer")

    final = re.search(r"^### Final `N-step\.yml`\n.*?^```yaml\n(.*?)^```$", text, flags=re.DOTALL | re.MULTILINE)
    if final is None or not re.search(r"^name: Step \d+ # Last step of the exercise$", final.group(1), flags=re.MULTILINE):
        fail("contract", "final N-step.yml skeleton must declare 'name: Step N # Last step of the exercise'")

    for section in (
        "## Step and activity rules",
        "## Activity block conventions",
        "## Template variables in step content",
        "### Copy Exercise badge rules",
        "### README footer",
        "## Workflow chaining rules",
        "## Permissions matrix",
        "## Pre-handoff checks",
    ):
        if section not in text:
            fail("contract", f"contract reference is missing section '{section}'")


def check_badges() -> None:
    """Badge drift means exercises stop looking consistent, which is the whole
    point of standardizing them. The Copy Exercise button is held to the image
    in skills/exercise-template's README."""
    seen: set[str] = set()
    known = set(CANONICAL_BADGES.values()) | {COPY_EXERCISE_IMAGE}

    for path in markdown_files():
        rel = path.relative_to(ROOT)
        for url in re.findall(r"https://img\.shields\.io/badge/[^)\s`\"']+", read(path)):
            if url in known:
                seen.add(url)
            elif "Copy%20Exercise" in url:
                fail("badges", f"{rel}: non-canonical Copy Exercise badge: {url}")
            else:
                fail("badges", f"{rel}: non-canonical shields.io badge: {url}")

    for kind, url in {**CANONICAL_BADGES, "copy-exercise": COPY_EXERCISE_IMAGE}.items():
        if url not in seen:
            fail("badges", f"canonical '{kind}' badge is not documented anywhere")


def check_badge_blocks() -> None:
    """A prompt or command badge leads one blockquote: the badge, a bare `>`
    line, then the fence language the badge requires. A blank line between them
    splits the quote, and a wrong language changes how the block renders."""
    badge_line = re.compile(
        r"^(?P<prefix>[ \t]*)> !\[(?P<alt>[^\]]*)\]\((?P<url>https://img\.shields\.io/badge/[^)\s]+)\)\s*$"
    )
    for path in markdown_files():
        rel = path.relative_to(ROOT)
        lines = read(path).splitlines()
        for index, line in enumerate(lines):
            match = badge_line.match(line)
            fence = BADGE_FENCES.get(match.group("url")) if match else None
            if fence is None:
                continue
            prefix = match.group("prefix")
            follow = [following.rstrip() for following in lines[index + 1 : index + 3]]
            if match.group("alt") != "Static Badge" or follow != [prefix + ">", prefix + "> ```" + fence]:
                fail(
                    "badge-blocks",
                    f"{rel}:{index + 1}: write '> ![Static Badge](...)', then '>', then '> ```{fence}' in one blockquote",
                )


def check_skeleton_slots() -> None:
    """Every template slot in the contract's skeletons must carry the
    `(replace-me: ...)` sentinel.

    A bare descriptive phrase such as `Exercise title` or `First instruction`
    reads as real content, so an author can copy a skeleton verbatim and pass
    the no-placeholder gate while shipping unusable learner content. One
    sentinel keeps the gate's single token sufficient.
    """
    path = ROOT / CONTRACT
    if not path.exists():
        return

    phrases = [
        "Exercise title", "One-line description of the exercise",
        "Target audience description", "Learning objectives",
        "Description of what the learner will create",
        "Prerequisite skill or exercise", "Other prerequisites",
        "Learning objective step", "Step name", "Theory title",
        "Activity title", "First instruction", "Second instruction",
        "Additional instructions as needed", "Troubleshooting tip or hint",
        "Additional troubleshooting tips as needed", "Accomplishment #",
        "Brief story or scenario to introduce the step",
        "One line introduction message for the exercise",
        "Natural follow-up Skills exercise",
        "Documentation link to learn more about the feature",
        "Other resources or calls to action",
        "Optional note relevant to this section",
    ]

    text = read(path)
    for match in re.finditer(r"^```(?:markdown|yaml)\n(.*?)^```$", text, flags=re.DOTALL | re.MULTILINE):
        block = match.group(1)
        base = text[: match.start()].count("\n") + 1
        for offset, line in enumerate(block.splitlines(), 1):
            for phrase in phrases:
                if phrase not in line:
                    continue
                # The phrase must appear inside a (replace-me: ...) wrapper.
                wrapped = re.search(r"\(replace-me:[^)]*" + re.escape(phrase), line)
                if not wrapped:
                    fail(
                        "skeleton-slots",
                        f"{CONTRACT}:{base + offset}: unmarked template slot {phrase!r}; "
                        f"wrap it as (replace-me: ...)",
                    )


def check_version_consistency() -> None:
    try:
        version = json.loads(read(ROOT / "plugin.json"))["version"]
        evals = json.loads(read(ROOT / "evals/evals.json"))
        readme = read(ROOT / "README.md")
    except (OSError, ValueError, KeyError, TypeError) as error:
        fail("version", f"cannot read version metadata: {error}")
        return
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        fail("version", "plugin version must be X.Y.Z")
        return
    if f"Current plugin version: **{version}**" not in readme:
        fail("version", "README current plugin version must match plugin.json")
    if f"## Behaviour changes in {version}" not in readme:
        fail("version", "README behaviour changes heading must match plugin.json")
    if not isinstance(evals, dict) or evals.get("plugin_version") != version:
        fail("version", "evals plugin_version must match plugin.json")


def check_lifecycle_policy() -> None:
    """Guard policy clauses and their shared references; evals cover semantic adherence."""
    requirements = {
        "skills/github-skills-outline/SKILL.md": (
            "interview-protocol.md", "exercise-outline-template.md", "outline-quality-rubric.md",
            "check-policy.md", "at most 5 steps", "a single issue", "30-60 minute",
            "first step easy", "ungraded", "user-approved exception", "private transfer",
            "own handle or a permitted organization",
        ),
        "skills/github-skills-bootstrap/SKILL.md": (
            "gh api user --jq .login", "own handle or a permitted organization",
            "build-owner preflight", "hard stop for github and skills", "no override flag",
            "another person's account", "before writing", "interview-protocol.md",
            "verify organization creation permission for a new target",
            "admin and push permission for an existing target",
            "check-policy.md", "never invents custom grading scripts", "ungraded",
            "user-approved exception", "at most 5 steps", "a single issue",
            "if: !github.event.repository.is_template", "keep push enabled",
            "git/ref/tags/tag", "github.run_number != 1", "grantbirki/comment",
            "bootstrap owns repository creation and the initial push", "local-first",
            "local-only", "references/repository-setup.md", "explicit authorization",
        ),
        "skills/github-skills-review/SKILL.md": (
            "default review stays report-only", "opt-in live-test", "throwaway",
            "private", "own handle", "ask before each step", "manifest", "default to keep",
            "explicit confirmation", "never delete the exercise repository itself",
            "anything the run did not create", "final learner-role sanity pass",
            "markdownlint --config", "cspell lint --config", "prettier --config",
            "nothing is added to the exercise repository", "missing tools are skipped",
            "references/testing-guide.md", "references/review-checklist.md",
            "local-only", "review never creates the source repository",
            "canonical badges are exceptions", "external url and empty alt text",
            "do not flag these documented forms", "approved default branch",
        ),
        "skills/github-skills-review/references/review-checklist.md": (
            "exercise-specific images", "canonical badges are exceptions",
            "external url and empty alt text", "static badge",
            "do not apply these exceptions to arbitrary images", "approved default branch",
        ),
        "skills/github-skills-publish/SKILL.md": (
            "ask destination first", "path a: contribute to skills by private transfer",
            "path b: transfer to another organization", "path c: legacy private skills repository",
            "path d: make the existing repository public in place",
            "recommended default", "another destination organization", "mutually exclusive",
            "push only to the source", "never create or push to the destination before transfer",
            "publish never creates a repository or performs the initial push",
            "return to bootstrap for authorized remote creation/push",
            "private-to-public", "owner/name must stay unchanged",
            "stop if public-readiness checks are incomplete",
            "obtain explicit authorization naming owner/repo and the private-to-public change",
            "never make a skills repository public",
            "gh repo edit owner/repo --visibility public --accept-visibility-change-consequences",
            "never create anything new in skills", "never start in github/skills",
            "viewercancreaterepositories", "skills org owner", "before transfer",
            "template_owner=skills", "keep the name unchanged", "all workflows",
            "gh api -x post repos/owner/repo/transfer -f new_owner=skills",
            "stop at private", "post-transfer checks", "references/repository-settings.md",
            "do not make a post-transfer content commit", "finalize questions",
            "own handle or a permitted organization", "personal or organizational source",
            "verified source admin/push access", "does not need to be moved into the personal handle first",
        ),
        "skills/github-skills-orchestrate/references/interview-protocol.md": (
            "design-tree rounds", "number questions", "every question", "recommendation",
            '"yes" accepts', "facts are looked up, not asked", "full outline interview",
            "short bootstrap interview", "destination path", "review and approval",
            "local-first", "repository creation/push authorization",
            "own handle or a permitted organization", "build-owner preflight",
        ),
        "skills/github-skills-bootstrap/references/repository-setup.md": (
            "local-first", "remote-first", "local-only for now", "publish never creates",
            "gh repo create owner/name visibility", "explicit visibility approval",
            "before any push", "enabled=false", "is_template=true", "do not push",
            "same recorded repository id", "never force-push", "all workflows",
            "empty list is not proof of success", "leave actions disabled", "disabled_manually",
            "approved default branch", "including default-branch alignment",
            "cannot be verified, do not push", "do not silently rename a branch",
            "own handle or a permitted organization", "explicitly selected",
            "gh api users/owner --jq .type", "case-insensitively",
            "viewercancreaterepositories=true", "false or unknown",
            "permissions.admin", "permissions.push",
            "creation permission is not required merely to update an existing repository",
            "after creation", "never silently substitute the personal account",
            "stop for github and skills", "personal user owner must match the authenticated login",
        ),
        "skills/github-skills-bootstrap/references/check-policy.md": (
            "ungraded", "user-approved", "do not invent custom grading scripts",
            "start-exercise.yml", "find-exercise-issue.yml", "finish-exercise.yml",
            "continue-on-error: true", "results_table", "step-results-table.md",
            "run: exit 1", "blocking",
        ),
        "skills/github-skills-review/references/testing-guide.md": (
            "created_by_run", "repository_id", "head_sha", "step_approvals",
            '"repository"', '"branch"', '"issue"', '"pull_request"', '"workflow_run"',
            "protected source id", "default is keep", "ask before each step",
            "untouched", "passing grading", "not applicable", "private repositories consume actions minutes",
            "copy-only readme change", "do not use an empty commit",
        ),
        "skills/github-skills-publish/references/repository-settings.md": (
            "is_template=true", "has_wiki=false", "has_discussions=false", "has_projects=false",
            "allow_squash_merge=true", "allow_merge_commit=false", "allow_rebase_merge=false",
            "delete_branch_on_merge=true", "ruleset", "team access", "dri", "dependabot",
            "copilot autofix", "private",
        ),
    }
    for relative in (
        "README.md",
        ".github/copilot-instructions.md",
        "instructions/github-skills-exercises.instructions.md",
        str(CONTRACT),
        "skills/github-skills-outline/references/exercise-outline-template.md",
        "skills/github-skills-outline/references/outline-quality-rubric.md",
    ):
        requirements[relative] = ("own handle or a permitted organization",)
    requirements[str(CONTRACT)] += (
        "canonical badges are exceptions", "external url and empty alt text",
        "workflow skeletons assume main", "another approved default",
    )
    for relative, phrases in requirements.items():
        content = required_text(relative, "policy")
        text = re.sub(r"\s+", " ", content.replace("`", "").replace("*", "")).lower()
        for phrase in phrases:
            if phrase not in text:
                fail("policy", f"{relative}: missing policy clause {phrase!r}")

    for relative in (
        "skills/github-skills-orchestrate/SKILL.md",
        str(AGENT_DIRECTORY / "github-skills-orchestrator.agent.md"),
    ):
        text = required_text(relative, "policy").lower()
        for phrase in (
            "never auto-publish", "build-owner preflight", "own handle",
            "permitted organization", "default keep", "destination",
        ):
            if phrase not in text:
                fail("policy", f"{relative}: missing coordinator gate {phrase!r}")

    review = required_text("skills/github-skills-review/SKILL.md", "policy")
    severity_rows = (
        ("unapproved custom check", "Blocking findings"),
        ("Mixed or unpinned toolkit", "Blocking findings"),
        ("Unapproved or prohibited build owner", "Blocking findings"),
        ("template_owner", "Blocking findings"),
        ("More than 5 steps", "Important findings"),
        ("First step is not easy", "Important findings"),
        ("Lint, spelling", "Advisory findings"),
        ("Duration outside 30-60", "Advisory findings"),
    )
    for finding, severity in severity_rows:
        if not any(finding in line and f"| {severity} |" in line for line in review.splitlines()):
            fail("policy", f"review severity for {finding!r} must be {severity}")
    if "organizational ownership alone is not a finding" not in review:
        fail("policy", "review must accept permitted organizational ownership")

    for path in [
        *ROOT.glob("skills/**/*.md"), *ROOT.glob("com.github.copilot/agents/*.agent.md"),
        ROOT / ".github/copilot-instructions.md", ROOT / "instructions/github-skills-exercises.instructions.md",
        ROOT / "README.md", ROOT / "evals/evals.json",
    ]:
        text = re.sub(r"\s+", " ", required_text(path.relative_to(ROOT), "policy")).lower()
        for obsolete in (
            "personal-handle-only", "personal-handle hard stop", "personal-handle start rule",
            "refuses a non-personal owner", "non-personal pre-publish ownership",
            "bootstrap only builds in", "exercise not in the authenticated user's own handle",
            "source whose owner equals the authenticated personal login",
        ):
            if obsolete in text:
                fail("policy", f"{path.relative_to(ROOT)}: obsolete personal-only ownership clause {obsolete!r}")

    policy = required_text("skills/github-skills-bootstrap/references/check-policy.md", "policy")
    actions = set(re.findall(r"^\| `([^`]+)` \|", policy, flags=re.MULTILINE))
    if actions != CHECK_ACTIONS:
        fail("policy", f"grading allowlist changed: {sorted(actions)}")

    for path in [*ROOT.glob("skills/*/SKILL.md"), ROOT / CONTRACT,
                 ROOT / "instructions/github-skills-exercises.instructions.md"]:
        text = re.sub(r"\s+", " ", required_text(path.relative_to(ROOT), "policy")).lower()
        for forbidden in (
            "or a custom script", "grading jobs, local actions, or scripts",
            "prefer shared local actions or scripts", "open the next issue",
            "use custom grading scripts", "write custom grading scripts",
        ):
            if forbidden in text:
                fail("policy", f"{path.relative_to(ROOT)}: custom-check or multi-issue guidance {forbidden!r}")

    publish = required_text("skills/github-skills-publish/SKILL.md", "policy")
    if re.search(r"\bgh\s+repo\s+create\b|\b(?:user|orgs/[^/\s]+)/repos\b", publish):
        fail("policy", "publish must not contain repository creation commands; creation belongs to bootstrap")
    bootstrap = required_text("skills/github-skills-bootstrap/SKILL.md", "policy")
    if any(phrase in bootstrap.lower() for phrase in (
        "publication owns repository creation", "repository creation belongs to\n`github-skills-publish`",
        "do not create, rename, or push a github repository from this skill",
    )):
        fail("policy", "bootstrap must not defer repository creation or the initial push to publish")
    setup = required_text("skills/github-skills-bootstrap/references/repository-setup.md", "policy")
    for command in re.findall(r"^\s*gh repo create[^\n]+", setup, flags=re.MULTILINE):
        if re.search(r"--(?:push|template|add-readme|license|gitignore)\b", command):
            fail("policy", "bootstrap creation must stay empty and must not push before disabling Actions")


def expression_body(value: object, *, wrapped: bool = False) -> str:
    if not isinstance(value, str):
        return ""
    match = re.fullmatch(r"\s*\$\{\{\s*(.*?)\s*\}\}\s*", value, flags=re.DOTALL)
    if wrapped and match is None:
        return ""
    return re.sub(r"\s+", " ", match.group(1) if match else value).strip()


def valid_success_predicate(check: str, action: str, predicate: str) -> bool:
    """Canonical output predicates must assert the result, not just action execution."""
    outcome = f"steps.{check}.outcome == 'success'"
    if action.endswith("/wait-for-workflow"):
        conclusion = f"steps.{check}.outputs.conclusion == 'success'"
        return predicate in {conclusion, f"{outcome} && {conclusion}"}
    if action.endswith("/repository-elapsed-time"):
        output = f"steps.{check}.outputs.minutes"
        prefix = f"{outcome} && {output} != '' && fromJSON({output}) "
        return re.fullmatch(re.escape(prefix) + r"(?:>=|>|<=|<) \d+", predicate) is not None
    return predicate == outcome


def workflow_step_number(name: object) -> str | None:
    if not isinstance(name, str):
        return None
    match = re.match(r"^Step\s+(\d+)(?:\s|$)", name)
    return match.group(1) if match else None


def check_workflow_policy() -> None:
    """Check executable skeletons, not just the prose describing their invariants."""
    import yaml

    text = required_text(CONTRACT, "workflow-policy")
    seen_workflows: set[str] = set()
    workflow_jobs = {
        "start_exercise": "start-exercise.yml",
        "find_exercise": "find-exercise-issue.yml",
        "finish_exercise": "finish-exercise.yml",
    }
    transition_jobs = {"post_next_step_content", "post_review_content"}
    for match in re.finditer(r"^```yaml\n(.*?)^```$", text, flags=re.DOTALL | re.MULTILINE):
        block = match.group(1)
        try:
            document = yaml.safe_load(block)
        except yaml.YAMLError:
            continue  # Reported by check_yaml_blocks.
        if not isinstance(document, dict):
            continue
        jobs = document.get("jobs", {})
        if not isinstance(jobs, dict) or any(not isinstance(job, dict) for job in jobs.values()):
            fail("workflow-policy", "jobs must map names to job objects")
            continue
        for job_name, job in jobs.items():
            if job_name not in workflow_jobs and job_name not in transition_jobs and job_name != "check_step_work":
                fail("workflow-policy", f"unsupported workflow job role {job_name}; grading belongs in check_step_work")
                continue
            if "uses" in job:
                target = str(job["uses"]).partition("@")[0]
                workflow = target.removeprefix("skills/exercise-toolkit/.github/workflows/")
                if (not target.startswith("skills/exercise-toolkit/.github/workflows/")
                        or workflow not in TOOLKIT_WORKFLOWS):
                    fail("workflow-policy", f"unsupported reusable workflow {target}; use toolkit start/find/finish")
                elif workflow_jobs.get(job_name) != workflow:
                    fail("workflow-policy", f"{job_name} cannot call {workflow}; keep the canonical job roles")
                else:
                    seen_workflows.add(workflow)
                if "steps" in job:
                    fail("workflow-policy", f"reusable job {job_name} must not contain inline steps")
                continue
            if job_name in workflow_jobs:
                fail("workflow-policy", f"{job_name} must call its toolkit reusable workflow, not inline steps")
                continue
            if job_name == "check_step_work":
                continue
            steps = job.get("steps", [])
            if not isinstance(steps, list) or any(not isinstance(step, dict) for step in steps):
                fail("workflow-policy", "transition steps must be a list of step objects")
                continue
            for step in steps:
                if ("uses" in step) == ("run" in step):
                    fail("workflow-policy", "each transition step must have either uses or run")
                if "uses" in step:
                    action, _, pin = str(step["uses"]).partition("@")
                    if action not in INFRASTRUCTURE_ACTIONS:
                        fail("workflow-policy", f"unsupported transition action {step['uses']}; no grading outside check_step_work")
                    if not pin:
                        fail("workflow-policy", f"unpinned action {step['uses']}")
                if "run" in step:
                    command = step["run"]
                    if not isinstance(command, str) or not command.strip() or any(
                        re.fullmatch(
                            r'gh workflow (?:enable "Step [1-9]\d*"|disable "\$\{\{\s*github\.workflow\s*\}\}")',
                            line.strip(),
                        ) is None for line in command.splitlines()
                    ):
                        fail("workflow-policy", "unsupported transition command; only canonical enable/disable commands may run")
        if "find_exercise" in jobs:
            if expression_body(jobs["find_exercise"].get("if")) != INITIALIZATION_GUARD:
                fail("workflow-policy", "learner steps must guard branch initialization, not a workflow run number")
            events = document.get("on", document.get(True, {}))
            if isinstance(events, dict) and "push" in events:
                push = events["push"]
                if not isinstance(push, dict) or not push.get("paths"):
                    fail("workflow-policy", "learner-step pushes require a narrow paths filter")
        if "start_exercise" in jobs:
            # PyYAML's YAML 1.1 loader treats the unquoted `on` key as True.
            events = document.get("on", document.get(True, {}))
            if not isinstance(events, dict) or "push" not in events:
                fail("workflow-policy", "Step 0 must keep push enabled")
            elif not isinstance(events["push"], dict) or not events["push"].get("paths"):
                fail("workflow-policy", "Step 0 push must have paths for the initial copy")
            condition = str(jobs["start_exercise"].get("if", "")).strip()
            if condition != "!github.event.repository.is_template":
                fail("workflow-policy", "Step 0 must keep its is_template guard without excluding the first run")
            if not str(jobs["start_exercise"].get("uses", "")).startswith(
                "skills/exercise-toolkit/.github/workflows/start-exercise.yml@"
            ):
                fail("workflow-policy", "Step 0 must use the toolkit start workflow")

        grading = jobs.get("check_step_work")
        if grading is None:
            continue
        start = block.find("# START: Check practical exercise")
        end = block.find("# END: Check practical exercise")
        if not 0 <= start < end:
            fail("workflow-policy", "grading requires ordered START/END practical-check markers")
        practical = block[start:end] if 0 <= start < end else ""
        steps = grading.get("steps", [])
        if not isinstance(steps, list) or any(not isinstance(step, dict) for step in steps):
            fail("workflow-policy", "grading steps must be a list of step objects")
            continue
        checks = []
        tables = []
        for step in steps:
            uses = str(step.get("uses", ""))
            action, _, pin = uses.partition("@")
            if action in CHECK_ACTIONS:
                check_id = step.get("id")
                if not check_id or step.get("continue-on-error") is not True:
                    fail("workflow-policy", "each check needs an id and continue-on-error: true")
                if uses not in practical:
                    fail("workflow-policy", "grading check must be inside practical-check markers")
                checks.append((str(check_id), action))
            elif uses and action not in INFRASTRUCTURE_ACTIONS:
                fail("workflow-policy", f"non-allowlisted grading action {uses}")
            if uses and not pin:
                fail("workflow-policy", f"unpinned action {uses}")
            if "run" in step and (
                step["run"] != "exit 1"
                or step is not steps[-1]
            ):
                fail("workflow-policy", "custom grading command; only the final failure gate may run")
            options = step.get("with", {})
            if not isinstance(options, dict):
                fail("workflow-policy", "action inputs must be a mapping")
                continue
            if action.endswith("/wait-for-workflow"):
                if (not options.get("workflow-id") or not options.get("head-sha")
                        or options.get("status", "completed") != "completed"):
                    fail("workflow-policy", "wait-for-workflow must bind a completed learner workflow and revision")
                if grading.get("permissions", {}).get("actions") != "read":
                    fail("workflow-policy", "wait-for-workflow grading needs actions: read")
            if action == "peter-evans/find-comment":
                pattern = options.get("body-regex", "")
                step_number = workflow_step_number(document.get("name"))
                states = (
                    "I'll watch your progress in the background to provide feedback.",
                    "Let's see if I have some feedback for you...",
                )
                try:
                    covers_states = (
                        step_number is not None
                        and all(re.search(pattern, state) for state in (
                            *states,
                            f"## Step {step_number} - Fail",
                            f"## Step {step_number} - Passed",
                        ))
                        if pattern else False
                    )
                except (TypeError, re.error):
                    covers_states = False
                if options.get("comment-author") != "github-actions[bot]" or not covers_states:
                    fail("workflow-policy", "feedback lookup must protect learner comments and cover retries")
            if str(options.get("file", "")).endswith("/step-results-table.md"):
                if action != "GrantBirki/comment":
                    fail("workflow-policy", "results feedback must use GrantBirki/comment")
                try:
                    variables = yaml.safe_load(options.get("vars", "")) or {}
                    tables.extend(variables.get("results_table", []))
                except (yaml.YAMLError, AttributeError, TypeError):
                    fail("workflow-policy", "invalid results_table variables")
        if not checks:
            fail("workflow-policy", "grading skeleton must demonstrate an allowlisted check")
        if len({check for check, _ in checks}) != len(checks):
            fail("workflow-policy", "grading check ids must be unique")
        gate = "contains(steps.*.outcome, 'failure')"
        for check, action in checks:
            predicates = [
                expression_body(row.get("passed"), wrapped=True)
                for row in tables if isinstance(row, dict)
            ]
            predicate = next((value for value in predicates if valid_success_predicate(check, action, value)), None)
            if predicate is None:
                fail("workflow-policy", f"missing results_table row with action-specific success predicate for {check}")
            elif action.endswith(("/wait-for-workflow", "/repository-elapsed-time")):
                gate += f" || !({predicate})"
        if not steps or steps[-1].get("run") != "exit 1" or expression_body(steps[-1].get("if")) != gate:
            fail("workflow-policy", "grading must end with the explicit failure gate, negating output predicates")
        transition = jobs.get("post_next_step_content", jobs.get("post_review_content", {}))
        needs = transition.get("needs", [])
        if not isinstance(needs, list) or "check_step_work" not in needs:
            fail("workflow-policy", "transition must depend on check_step_work")
    if seen_workflows != TOOLKIT_WORKFLOWS:
        fail("workflow-policy", "skeletons must demonstrate all three toolkit start/find/finish workflows")


def check_snapshot(today: date | None = None) -> None:
    """Missing/stale provenance warns; missing teaching material is a separate policy failure."""
    def warn(message: str) -> None:
        print(f"  warning: snapshot provenance: {message}")

    try:
        snapshot = json.loads(read(ROOT / SNAPSHOT))
    except (OSError, ValueError) as error:
        warn(f"cannot read {SNAPSHOT}: {error}")
        return
    if not isinstance(snapshot, dict):
        warn("manifest must be an object")
        return
    if snapshot.get("repository") != "skills/exercise-creator":
        warn("missing source repository skills/exercise-creator")
    stale_after_days = snapshot.get("stale_after_days", 180)
    if type(stale_after_days) is not int:
        warn("missing or invalid stale_after_days; using 180 days")
        stale_after_days = 180
    try:
        reviewed = date.fromisoformat(snapshot["reviewed_on"])
        age = ((today or date.today()) - reviewed).days
        if age < 0 or age > stale_after_days:
            warn(f"snapshot review date {reviewed} is stale or in the future; review the pinned sources")
    except (KeyError, TypeError, ValueError):
        warn("missing or invalid reviewed_on date")
    entries = snapshot.get("files", [])
    if not isinstance(entries, list):
        warn("files must be a list")
        return
    indexed = {entry.get("path"): entry for entry in entries
               if isinstance(entry, dict) and isinstance(entry.get("path"), str)}
    for path in sorted(SNAPSHOT_FILES):
        entry = indexed.get(path, {})
        commit = entry.get("commit", "")
        sources = entry.get("sources")
        if (not isinstance(commit, str) or not re.fullmatch(r"[a-f0-9]{40}", commit)
                or not isinstance(sources, list) or not sources
                or any(not isinstance(source, str) or not source for source in sources)):
            warn(f"{path}: missing commit SHA or source paths")
        elif path.endswith(".md") and (ROOT / path).is_file():
            content = read(ROOT / path)
            if commit not in content or "skills/exercise-creator" not in content:
                warn(f"{path}: missing source/commit header")
    license_path = snapshot.get("license")
    if (not isinstance(license_path, str) or
            license_path != "skills/github-skills-orchestrate/references/LICENSE.exercise-creator.txt"
            or not (ROOT / license_path).is_file()):
        warn("missing snapshot license attribution")


def check_reference_configs() -> None:
    for relative in sorted(SNAPSHOT_FILES):
        if not (ROOT / relative).is_file():
            fail("references", f"missing bundled snapshot material {relative}")
    base = ROOT / "skills/github-skills-review/references"
    required = {
        "prettier": {"printWidth": 100},
        "cspell": {"ignoreRandomStrings": True, "useGitignore": True},
        "markdownlint": {
            "line-length": False, "first-line-h1": False, "heading-increment": False,
            "no-duplicate-heading": False, "no-blanks-blockquote": False, "no-bare-urls": False,
            "single-h1": False, "no-alt-text": False, "code-block-style": {"style": "fenced"},
            "no-inline-html": {"allowed_elements": ["a", "img", "details", "summary", "p", "br"]},
        },
    }
    for name, options in required.items():
        try:
            config = json.loads(read(base / f"{name}.json"))
        except (OSError, ValueError) as error:
            fail("references", f"cannot read {name} config: {error}")
            continue
        if not isinstance(config, dict) or any(config.get(key) != value for key, value in options.items()):
            fail("references", f"{name} config differs from the bundled policy")


def check_readme_links() -> None:
    root = ROOT.resolve()
    text = required_text("README.md", "readme-link")
    for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
        clean = target.strip()
        if not clean or clean.startswith(("#", "http://", "https://", "mailto:")):
            continue
        path_part = urlparse(clean).path
        if not path_part:
            continue
        resolved = (root / path_part.lstrip("/")).resolve()
        try:
            relative = resolved.relative_to(root)
        except ValueError:
            fail("readme-link", f"link escapes repository root: {clean}")
            continue
        # Optional provenance is reported by check_snapshot, not a mandatory link target.
        if not resolved.exists() and relative != SNAPSHOT:
            fail("readme-link", f"broken local link target: {clean}")


def check_policy_evals() -> None:
    try:
        document = json.loads(read(ROOT / "evals/evals.json"))
        evals = document["evals"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        fail("evals", f"cannot read eval cases: {error}")
        return
    required = {"protected-owner-refusal", "unsupported-check", "skills-private-transfer",
                "personal-publish", "live-test-cleanup", "legacy-skills-finalize", "custom-org-transfer",
                "bootstrap-local-first", "bootstrap-remote-first", "publish-local-only",
                "public-in-place", "skills-public-refusal", "bootstrap-organization",
                "organization-permission-refusal", "other-user-owner-refusal",
                "organization-skills-transfer", "bootstrap-existing-organization", "organization-review",
                "canonical-image-review", "non-main-default-branch"}
    if not isinstance(evals, list) or any(not isinstance(case, dict) for case in evals):
        fail("evals", "evals must be a list of objects")
        return
    cases = {case.get("scenario"): case for case in evals if isinstance(case.get("scenario"), str)}
    for name in sorted(required):
        case = cases.get(name, {})
        if not case.get("prompt") or not case.get("expected_output") or not case.get("expectations"):
            fail("evals", f"missing behavioral eval {name}")
    ids = [case.get("id") for case in evals]
    if any(type(value) is not int for value in ids):
        fail("evals", "eval IDs must be unique integers")
    elif len(set(ids)) != len(ids):
        fail("evals", "eval IDs must be unique integers")


def check_toolkit_tag_online(ref: str | None) -> None:
    """A draft release appears in the releases API but has no git tag, so
    pinning it breaks every generated workflow."""
    if ref is None:
        fail("toolkit-tag", "no toolkit ref found to verify")
        return

    import urllib.error
    import urllib.request

    url = f"https://api.github.com/repos/skills/exercise-toolkit/git/ref/tags/{ref}"
    try:
        with urllib.request.urlopen(url, timeout=20) as response:  # noqa: S310 - fixed https host
            json.load(response)
        print(f"  toolkit tag {ref} resolves")
    except urllib.error.HTTPError as error:
        if error.code == 404:
            fail("toolkit-tag", f"pinned toolkit ref {ref} has no git tag (draft release?)")
        else:
            print(f"  warning: could not verify {ref}: HTTP {error.code}")
    except Exception as error:  # noqa: BLE001 - network issues should not fail the gate
        print(f"  warning: could not verify {ref}: {error}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="also verify the pinned toolkit tag resolves")
    args = parser.parse_args()

    check_manifest()
    check_agents()
    check_skill_discovery()
    check_lifecycle_topology()
    check_fence_balance()
    check_yaml_blocks()
    ref = check_toolkit_refs()
    check_contract_self_consistency()
    check_skeleton_slots()
    check_badges()
    check_badge_blocks()
    check_version_consistency()
    check_lifecycle_policy()
    check_workflow_policy()
    check_snapshot()
    check_reference_configs()
    check_readme_links()
    check_policy_evals()

    if args.online:
        check_toolkit_tag_online(ref)

    if failures:
        print("Content validation failures:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print(f"Content validation passed (toolkit ref: {ref}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
