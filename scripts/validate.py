#!/usr/bin/env python3
"""Validate all skills, agents, and rules in agent-skills-hub.

Checks enforced:
- Naming conventions (lowercase kebab-case)
- Required YAML frontmatter fields & matching names
- Progressive disclosure line-count budget for SKILL.md
- Relative markdown link integrity (no broken references or script links)
- Rule file size limits (Antigravity 24 KB per-file cap & aggregate budget)
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from frontmatter import FrontmatterError, load_markdown_with_frontmatter  # noqa: E402

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

SKILL_LINE_WARN = 250
DESC_MIN_LEN = 20
DESC_MAX_LEN = 1024
RULE_BYTES_WARN = 12_000
RULE_BYTES_MAX = 24_000
RULES_TOTAL_BYTES_WARN = 60_000  # ~15k tokens buffer under Antigravity's 20k budget


@dataclass
class Issue:
    severity: str  # "ERROR" | "WARN"
    path: Path
    message: str


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def _check_relative_links(md_path: Path, body: str, issues: List[Issue]) -> None:
    # Strip fenced code blocks before checking links
    cleaned = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
    for match in LINK_RE.finditer(cleaned):
        raw_target = match.group(1).strip()
        if not raw_target or raw_target.startswith(
            ("http://", "https://", "mailto:", "#", "file://")
        ):
            continue
        target_no_anchor = raw_target.split("#", 1)[0].strip()
        if not target_no_anchor:
            continue
        resolved = (md_path.parent / target_no_anchor).resolve()
        if not resolved.exists():
            issues.append(
                Issue(
                    "ERROR",
                    md_path,
                    f"Broken relative link: '{raw_target}' (resolved to {_rel(resolved)})",
                )
            )


def validate_skills(issues: List[Issue]) -> int:
    skills_dir = REPO_ROOT / "skills"
    if not skills_dir.exists():
        return 0

    seen_names: Dict[str, Path] = {}
    count = 0

    for entry in sorted(skills_dir.iterdir()):
        if entry.name.startswith("."):
            continue
        if not entry.is_dir():
            issues.append(
                Issue("WARN", entry, "Unexpected non-directory inside skills/")
            )
            continue

        count += 1
        if not KEBAB_RE.match(entry.name):
            issues.append(
                Issue(
                    "ERROR",
                    entry,
                    f"Skill directory '{entry.name}' must be lowercase kebab-case.",
                )
            )

        skill_md = entry / "SKILL.md"
        if not skill_md.exists():
            issues.append(Issue("ERROR", entry, "Missing required SKILL.md file."))
            continue

        try:
            fm, body = load_markdown_with_frontmatter(skill_md)
        except FrontmatterError as exc:
            issues.append(Issue("ERROR", skill_md, str(exc)))
            continue

        if not fm:
            issues.append(
                Issue("ERROR", skill_md, "Missing YAML frontmatter block.")
            )
            continue

        name = fm.get("name")
        desc = fm.get("description")

        if not isinstance(name, str) or not name.strip():
            issues.append(
                Issue("ERROR", skill_md, "Frontmatter missing required 'name'.")
            )
        else:
            if name != entry.name:
                issues.append(
                    Issue(
                        "ERROR",
                        skill_md,
                        f"Frontmatter name '{name}' does not match directory '{entry.name}'.",
                    )
                )
            if name in seen_names:
                issues.append(
                    Issue(
                        "ERROR",
                        skill_md,
                        f"Duplicate skill name '{name}' (also in {_rel(seen_names[name])}).",
                    )
                )
            seen_names[name] = skill_md

        if not isinstance(desc, str) or len(desc.strip()) < DESC_MIN_LEN:
            issues.append(
                Issue(
                    "ERROR",
                    skill_md,
                    f"Frontmatter 'description' must be at least {DESC_MIN_LEN} characters explaining what & when to trigger.",
                )
            )
        elif len(desc.strip()) > DESC_MAX_LEN:
            issues.append(
                Issue(
                    "WARN",
                    skill_md,
                    f"Frontmatter 'description' is {len(desc.strip())} chars (recommended <= {DESC_MAX_LEN}).",
                )
            )

        if not body.strip():
            issues.append(
                Issue("ERROR", skill_md, "SKILL.md body instructions cannot be empty.")
            )

        line_count = len(skill_md.read_text(encoding="utf-8").splitlines())
        if line_count > SKILL_LINE_WARN:
            issues.append(
                Issue(
                    "WARN",
                    skill_md,
                    f"SKILL.md has {line_count} lines (recommended <= {SKILL_LINE_WARN}; move bulky docs to references/).",
                )
            )

        _check_relative_links(skill_md, body, issues)

    return count


def validate_agents(issues: List[Issue]) -> int:
    agents_dir = REPO_ROOT / "agents"
    if not agents_dir.exists():
        return 0

    seen_names: Dict[str, Path] = {}
    count = 0

    for entry in sorted(agents_dir.iterdir()):
        if entry.name.startswith("."):
            continue
        if not entry.is_file() or entry.suffix != ".md":
            issues.append(
                Issue("WARN", entry, "Agents should be Markdown files (agents/<name>.md).")
            )
            continue

        count += 1
        stem = entry.stem
        if not KEBAB_RE.match(stem):
            issues.append(
                Issue(
                    "ERROR",
                    entry,
                    f"Agent filename '{entry.name}' must be lowercase kebab-case.",
                )
            )

        try:
            fm, body = load_markdown_with_frontmatter(entry)
        except FrontmatterError as exc:
            issues.append(Issue("ERROR", entry, str(exc)))
            continue

        if not fm:
            issues.append(Issue("ERROR", entry, "Missing YAML frontmatter block."))
            continue

        name = fm.get("name")
        desc = fm.get("description")

        if not isinstance(name, str) or not name.strip():
            issues.append(
                Issue("ERROR", entry, "Frontmatter missing required 'name'.")
            )
        else:
            if name != stem:
                issues.append(
                    Issue(
                        "ERROR",
                        entry,
                        f"Frontmatter name '{name}' does not match filename '{stem}'.",
                    )
                )
            if name in seen_names:
                issues.append(
                    Issue(
                        "ERROR",
                        entry,
                        f"Duplicate agent name '{name}' (also in {_rel(seen_names[name])}).",
                    )
                )
            seen_names[name] = entry

        if not isinstance(desc, str) or len(desc.strip()) < DESC_MIN_LEN:
            issues.append(
                Issue(
                    "ERROR",
                    entry,
                    f"Frontmatter 'description' must be at least {DESC_MIN_LEN} characters.",
                )
            )

        if not body.strip():
            issues.append(Issue("ERROR", entry, "Agent prompt body cannot be empty."))

        _check_relative_links(entry, body, issues)

    return count


def validate_rules(issues: List[Issue]) -> int:
    rules_dir = REPO_ROOT / "rules"
    if not rules_dir.exists():
        return 0

    count = 0
    total_bytes = 0

    for entry in sorted(rules_dir.iterdir()):
        if entry.name.startswith("."):
            continue
        if not entry.is_file() or entry.suffix != ".md":
            issues.append(
                Issue("WARN", entry, "Rules should be Markdown files (rules/<name>.md).")
            )
            continue

        count += 1
        if not KEBAB_RE.match(entry.stem):
            issues.append(
                Issue(
                    "ERROR",
                    entry,
                    f"Rule filename '{entry.name}' must be lowercase kebab-case.",
                )
            )

        raw_bytes = entry.read_bytes()
        size = len(raw_bytes)
        total_bytes += size

        if size == 0:
            issues.append(Issue("ERROR", entry, "Rule file cannot be empty."))
        elif size > RULE_BYTES_MAX:
            issues.append(
                Issue(
                    "ERROR",
                    entry,
                    f"Rule file is {size} bytes, exceeding Antigravity's {RULE_BYTES_MAX}-byte per-file limit.",
                )
            )
        elif size > RULE_BYTES_WARN:
            issues.append(
                Issue(
                    "WARN",
                    entry,
                    f"Rule file is {size} bytes (recommended <= {RULE_BYTES_WARN} bytes to preserve context budget).",
                )
            )

        text = raw_bytes.decode("utf-8")
        try:
            _, body = load_markdown_with_frontmatter(entry)
        except FrontmatterError as exc:
            issues.append(Issue("ERROR", entry, str(exc)))
            continue
        _check_relative_links(entry, body or text, issues)

    if total_bytes > RULES_TOTAL_BYTES_WARN:
        issues.append(
            Issue(
                "WARN",
                rules_dir,
                f"Aggregate rules size is {total_bytes} bytes (watch Antigravity's 20,000-token global rules budget).",
            )
        )

    return count


def run_validation(strict: bool = False) -> Tuple[int, List[Issue]]:
    issues: List[Issue] = []
    n_skills = validate_skills(issues)
    n_agents = validate_agents(issues)
    n_rules = validate_rules(issues)

    errors = [i for i in issues if i.severity == "ERROR"]
    warns = [i for i in issues if i.severity == "WARN"]

    for issue in issues:
        prefix = "[ERROR]" if issue.severity == "ERROR" else "[WARN] "
        print(f"{prefix} {_rel(issue.path)}: {issue.message}")

    summary = (
        f"Validated {n_skills} skills, {n_agents} agents, {n_rules} rules: "
        f"{len(errors)} error(s), {len(warns)} warning(s)."
    )
    print(summary)

    failed = bool(errors) or (strict and bool(warns))
    return (1 if failed else 0), issues


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate skills, agents, and rules in agent-skills-hub."
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as errors (non-zero exit code).",
    )
    args = parser.parse_args(argv)
    code, _ = run_validation(strict=args.strict)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
