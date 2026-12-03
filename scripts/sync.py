#!/usr/bin/env python3
"""Safe symlink manager for syncing agent-skills-hub to Antigravity & Claude Code.

Target paths:
- Global (--global, default):
  - Antigravity: ~/.gemini/config/{skills,agents,rules}
  - Claude Code: ~/.claude/{skills,agents,rules}
- Project (--project <dir>):
  - Antigravity: <dir>/.agents/{skills,agents,rules}
  - Claude Code: <dir>/.claude/{skills,agents,rules}

Safety guarantees:
- Never modifies or deletes unmanaged files or symlinks pointing outside this repo
  unless --force is explicitly provided.
- Supports --dry-run to preview all filesystem changes.
- Supports --prune to clean up stale symlinks pointing into this repo.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from frontmatter import FrontmatterError, load_markdown_with_frontmatter  # noqa: E402

CATEGORIES = ("skills", "agents", "rules")
TARGETS = ("antigravity", "claude")


def _is_within_repo(path: Path) -> bool:
    """Return True if path resolves inside REPO_ROOT (even if target no longer exists)."""
    try:
        resolved = path.resolve(strict=False)
        resolved.relative_to(REPO_ROOT.resolve())
        return True
    except ValueError:
        return False


def _is_managed_symlink(link_path: Path) -> bool:
    if not link_path.is_symlink():
        return False
    raw_target = Path(os.readlink(link_path))
    if not raw_target.is_absolute():
        raw_target = link_path.parent / raw_target
    return _is_within_repo(raw_target)


def discover_items(category: str) -> List[Tuple[str, Path]]:
    """Discover installable items for a category as `(item_name, source_path)`."""
    base = REPO_ROOT / category
    if not base.exists():
        return []

    items: List[Tuple[str, Path]] = []
    for entry in sorted(base.iterdir()):
        if entry.name.startswith("."):
            continue
        if category == "skills":
            if entry.is_dir() and (entry / "SKILL.md").exists():
                items.append((entry.name, entry))
        else:
            if entry.is_file() and entry.suffix == ".md":
                items.append((entry.name, entry))
    return items


def target_root(target: str, project: Optional[Path]) -> Path:
    if project is not None:
        return project / (".agents" if target == "antigravity" else ".claude")
    home = Path.home()
    return (
        home / ".gemini" / "config"
        if target == "antigravity"
        else home / ".claude"
    )


def selected_targets(target_arg: str) -> List[str]:
    return list(TARGETS) if target_arg == "all" else [target_arg]


def selected_categories(only_arg: Optional[str]) -> List[str]:
    if not only_arg:
        return list(CATEGORIES)
    cats = [c.strip() for c in only_arg.split(",") if c.strip()]
    invalid = [c for c in cats if c not in CATEGORIES]
    if invalid:
        raise SystemExit(
            f"Invalid category in --only: {', '.join(invalid)}. Choose from: {', '.join(CATEGORIES)}"
        )
    return cats


def cmd_list(_args: argparse.Namespace) -> int:
    for category in CATEGORIES:
        items = discover_items(category)
        print(f"\n{category.upper()} ({len(items)})")
        print("-" * 60)
        if not items:
            print("  (none)")
            continue
        for name, path in items:
            md_path = path / "SKILL.md" if category == "skills" else path
            desc = ""
            try:
                fm, body = load_markdown_with_frontmatter(md_path)
                if fm and isinstance(fm.get("description"), str):
                    desc = fm["description"].strip()
                else:
                    for line in body.splitlines():
                        line = line.strip()
                        if line.startswith("#"):
                            desc = line.lstrip("#").strip()
                            break
            except FrontmatterError:
                desc = "(invalid frontmatter)"
            if len(desc) > 84:
                desc = desc[:81] + "..."
            label = name[:-3] if name.endswith(".md") else name
            print(f"  {label:<24} {desc}")
    print()
    return 0


def cmd_install(args: argparse.Namespace) -> int:
    project = Path(args.project).expanduser().resolve() if args.project else None
    targets = selected_targets(args.target)
    categories = selected_categories(args.only)
    item_filter = (
        {x.strip() for x in args.items.split(",") if x.strip()}
        if args.items
        else None
    )

    linked = 0
    up_to_date = 0
    skipped = 0
    pruned = 0

    for target in targets:
        root = target_root(target, project)
        for category in categories:
            dest_dir = root / category
            items = discover_items(category)
            valid_dest_names = set()

            for name, src in items:
                stem = name[:-3] if name.endswith(".md") else name
                if item_filter and stem not in item_filter and name not in item_filter:
                    continue
                valid_dest_names.add(name)
                dest = dest_dir / name

                if dest.is_symlink() and dest.resolve(strict=False) == src.resolve():
                    up_to_date += 1
                    if args.verbose:
                        print(f"  [ok]     {dest} -> {src}")
                    continue

                if dest.exists() or dest.is_symlink():
                    if _is_managed_symlink(dest) or args.force:
                        action = "relink"
                        if not args.dry_run:
                            if dest.is_symlink() or dest.is_file():
                                dest.unlink()
                            else:
                                shutil.rmtree(dest)
                    else:
                        skipped += 1
                        print(
                            f"  [skip]   {dest} already exists and is not managed by agent-skills-hub (use --force to override)"
                        )
                        continue
                else:
                    action = "link"

                prefix = "[dry-run]" if args.dry_run else f"[{action}]"
                print(f"  {prefix:<9} {dest} -> {src}")
                if not args.dry_run:
                    dest_dir.mkdir(parents=True, exist_ok=True)
                    dest.symlink_to(src)
                linked += 1

            # Optional stale symlink cleanup (only removes links pointing into this repo)
            if args.prune and dest_dir.exists():
                for existing in sorted(dest_dir.iterdir()):
                    if existing.name in valid_dest_names:
                        continue
                    if _is_managed_symlink(existing):
                        prefix = "[dry-run]" if args.dry_run else "[prune]"
                        print(f"  {prefix:<9} {existing}")
                        if not args.dry_run:
                            existing.unlink()
                        pruned += 1

    scope = f"project ({project})" if project else "global"
    mode = " (dry-run)" if args.dry_run else ""
    print(
        f"\nInstall complete [{scope}, target={args.target}]{mode}: "
        f"{linked} linked, {up_to_date} up-to-date, {skipped} skipped, {pruned} pruned."
    )
    return 0


def cmd_uninstall(args: argparse.Namespace) -> int:
    project = Path(args.project).expanduser().resolve() if args.project else None
    targets = selected_targets(args.target)
    categories = selected_categories(args.only)

    removed = 0
    for target in targets:
        root = target_root(target, project)
        for category in categories:
            dest_dir = root / category
            if not dest_dir.exists():
                continue
            for entry in sorted(dest_dir.iterdir()):
                if _is_managed_symlink(entry):
                    prefix = "[dry-run]" if args.dry_run else "[unlink]"
                    print(f"  {prefix:<9} {entry}")
                    if not args.dry_run:
                        entry.unlink()
                    removed += 1

    scope = f"project ({project})" if project else "global"
    mode = " (dry-run)" if args.dry_run else ""
    print(f"\nUninstall complete [{scope}, target={args.target}]{mode}: {removed} removed.")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    project = Path(args.project).expanduser().resolve() if args.project else None
    targets = selected_targets(args.target)
    scope = f"project ({project})" if project else "global"
    print(f"Installation status [{scope}] — source: {REPO_ROOT}\n")

    for target in targets:
        root = target_root(target, project)
        print(f"Target: {target} ({root})")
        for category in CATEGORIES:
            dest_dir = root / category
            expected = {name: src for name, src in discover_items(category)}
            managed_ok: List[str] = []
            managed_stale: List[str] = []
            unmanaged: List[str] = []

            if dest_dir.exists():
                for entry in sorted(dest_dir.iterdir()):
                    if _is_managed_symlink(entry):
                        if entry.name in expected and entry.exists():
                            managed_ok.append(entry.name)
                        else:
                            managed_stale.append(entry.name)
                    else:
                        unmanaged.append(entry.name)

            missing = sorted(set(expected.keys()) - set(managed_ok))
            print(
                f"  {category:<8} linked={len(managed_ok)}/{len(expected)} "
                f"missing={len(missing)} stale={len(managed_stale)} external={len(unmanaged)}"
            )
            if args.verbose:
                for m in managed_ok:
                    print(f"    + {m} (linked)")
                for m in missing:
                    print(f"    - {m} (not installed)")
                for m in managed_stale:
                    print(f"    ! {m} (stale managed link — run install --prune)")
                for m in unmanaged:
                    print(f"    ~ {m} (external / untouched)")
        print()
    return 0


def cmd_new(args: argparse.Namespace) -> int:
    kind = args.kind
    name = args.name.strip().lower()
    if not name or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in name):
        raise SystemExit("Name must be lowercase kebab-case (e.g. 'api-design').")

    title = " ".join(part.capitalize() for part in name.split("-"))

    if kind == "skill":
        dest_dir = REPO_ROOT / "skills" / name
        if dest_dir.exists():
            raise SystemExit(f"Skill already exists: {dest_dir}")
        tpl = (REPO_ROOT / "templates" / "skill" / "SKILL.md").read_text(encoding="utf-8")
        rendered = tpl.replace("{{NAME}}", name).replace("{{TITLE}}", title)
        (dest_dir / "references").mkdir(parents=True, exist_ok=True)
        (dest_dir / "SKILL.md").write_text(rendered, encoding="utf-8")
        print(f"Created skill scaffold: {dest_dir}")
        return 0

    if kind == "agent":
        dest = REPO_ROOT / "agents" / f"{name}.md"
        if dest.exists():
            raise SystemExit(f"Agent already exists: {dest}")
        tpl = (REPO_ROOT / "templates" / "agent.md").read_text(encoding="utf-8")
        rendered = tpl.replace("{{NAME}}", name).replace("{{TITLE}}", title)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(rendered, encoding="utf-8")
        print(f"Created agent scaffold: {dest}")
        return 0

    if kind == "rule":
        dest = REPO_ROOT / "rules" / f"{name}.md"
        if dest.exists():
            raise SystemExit(f"Rule already exists: {dest}")
        tpl = (REPO_ROOT / "templates" / "rule.md").read_text(encoding="utf-8")
        rendered = tpl.replace("{{NAME}}", name).replace("{{TITLE}}", title)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(rendered, encoding="utf-8")
        print(f"Created rule scaffold: {dest}")
        return 0

    raise SystemExit(f"Unknown kind: {kind}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hub",
        description="Manage and sync skills, agents, and rules for Orca (Antigravity & Claude Code).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List all skills, agents, and rules in this hub.")

    p_install = sub.add_parser(
        "install", help="Symlink skills, agents, and rules to Antigravity and/or Claude."
    )
    p_install.add_argument(
        "--project",
        help="Install into a project directory (.agents/ & .claude/) instead of global ~/.gemini/config & ~/.claude.",
    )
    p_install.add_argument(
        "--target",
        choices=("all", "antigravity", "claude"),
        default="all",
        help="Which runtime(s) to sync (default: all).",
    )
    p_install.add_argument(
        "--only",
        help="Comma-separated categories to install: skills,agents,rules.",
    )
    p_install.add_argument(
        "--items",
        help="Comma-separated item names to install (e.g. code-review,staff-reviewer).",
    )
    p_install.add_argument(
        "--prune",
        action="store_true",
        help="Remove stale symlinks pointing into this repo that no longer exist.",
    )
    p_install.add_argument(
        "--force",
        action="store_true",
        help="Overwrite unmanaged existing files/symlinks at destination.",
    )
    p_install.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without modifying the filesystem.",
    )
    p_install.add_argument("-v", "--verbose", action="store_true")

    p_uninstall = sub.add_parser(
        "uninstall", help="Remove managed symlinks created by this hub."
    )
    p_uninstall.add_argument("--project", help="Uninstall from a specific project.")
    p_uninstall.add_argument(
        "--target", choices=("all", "antigravity", "claude"), default="all"
    )
    p_uninstall.add_argument(
        "--only", help="Comma-separated categories to uninstall: skills,agents,rules."
    )
    p_uninstall.add_argument("--dry-run", action="store_true")

    p_status = sub.add_parser(
        "status", help="Inspect symlink status across Antigravity and Claude."
    )
    p_status.add_argument("--project", help="Check a specific project directory.")
    p_status.add_argument(
        "--target", choices=("all", "antigravity", "claude"), default="all"
    )
    p_status.add_argument("-v", "--verbose", action="store_true")

    p_new = sub.add_parser(
        "new", help="Scaffold a new skill, agent, or rule from templates/."
    )
    p_new.add_argument("kind", choices=("skill", "agent", "rule"))
    p_new.add_argument("name", help="Lowercase kebab-case name.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    dispatch = {
        "list": cmd_list,
        "install": cmd_install,
        "uninstall": cmd_uninstall,
        "status": cmd_status,
        "new": cmd_new,
    }
    return dispatch[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
