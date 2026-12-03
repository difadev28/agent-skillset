"""Zero-dependency YAML frontmatter parser for Markdown customization files.

Supports the subset of YAML used by Agent Skills (SKILL.md), Claude/Antigravity
agents, and rule files:
- Simple scalars (`key: value`, single/double quoted strings, booleans)
- Multiline folded/literal blocks (`>`, `>-`, `|`, `|-`)
- Inline lists (`[a, b, c]`)
- Block lists (`- item`)
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class FrontmatterError(ValueError):
    """Raised when YAML frontmatter is malformed."""


def _strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and (
        (value[0] == '"' and value[-1] == '"')
        or (value[0] == "'" and value[-1] == "'")
    ):
        return value[1:-1]
    return value


def _parse_scalar(raw: str) -> Any:
    val = raw.strip()
    if val == "":
        return ""
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        return [_strip_quotes(item) for item in inner.split(",") if item.strip()]
    if val.lower() == "true":
        return True
    if val.lower() == "false":
        return False
    return _strip_quotes(val)


def parse_frontmatter(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
    """Return `(frontmatter_dict, body)` for a Markdown document.

    If the file does not start with `---`, returns `(None, text)`.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text

    end_idx: Optional[int] = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break

    if end_idx is None:
        raise FrontmatterError("Unclosed YAML frontmatter (missing closing '---').")

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n")
    data: Dict[str, Any] = {}

    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not match:
            raise FrontmatterError(
                f"Invalid frontmatter line {i + 2}: {line!r}"
            )

        key, rest = match.group(1), match.group(2).strip()

        # Multiline block scalar (`>`, `>-`, `|`, `|-`)
        if rest in (">", ">-", "|", "|-"):
            folded = rest.startswith(">")
            block_lines: List[str] = []
            i += 1
            while i < len(fm_lines):
                next_line = fm_lines[i]
                if next_line.strip() == "":
                    block_lines.append("")
                    i += 1
                elif next_line.startswith((" ", "\t")):
                    block_lines.append(next_line.strip() if folded else next_line.lstrip())
                    i += 1
                else:
                    break
            if folded:
                # Fold consecutive non-empty lines with spaces; preserve paragraph breaks
                paragraphs: List[str] = []
                buf: List[str] = []
                for bl in block_lines:
                    if bl == "":
                        if buf:
                            paragraphs.append(" ".join(buf))
                            buf = []
                    else:
                        buf.append(bl)
                if buf:
                    paragraphs.append(" ".join(buf))
                data[key] = "\n\n".join(paragraphs).strip()
            else:
                data[key] = "\n".join(block_lines).strip()
            continue

        # Block list following an empty value (`key:\n  - a\n  - b`)
        if rest == "":
            items: List[str] = []
            j = i + 1
            while j < len(fm_lines):
                next_line = fm_lines[j]
                if not next_line.strip():
                    j += 1
                    continue
                list_match = re.match(r"^\s+-\s+(.*)$", next_line)
                if list_match:
                    items.append(_strip_quotes(list_match.group(1)))
                    j += 1
                else:
                    break
            if items:
                data[key] = items
                i = j
                continue
            data[key] = ""
            i += 1
            continue

        data[key] = _parse_scalar(rest)
        i += 1

    return data, body


def load_markdown_with_frontmatter(path: Path) -> Tuple[Optional[Dict[str, Any]], str]:
    """Read a Markdown file and parse its frontmatter."""
    return parse_frontmatter(path.read_text(encoding="utf-8"))
