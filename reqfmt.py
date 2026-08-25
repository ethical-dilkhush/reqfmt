"""reqfmt - Format requirements.txt files with consistent casing and sorting."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from typing import List, Optional, Sequence


_REQ_RE = re.compile(r"^([A-Za-z0-9_.-]+)(?:\s*\[([^\]]+)\])?\s*(.*)$")
_INLINE_COMMENT = re.compile(r"\s+#.*$")


class ReqFmtError(Exception):
    """Base error for reqfmt."""


@dataclass(order=True)
class Requirement:
    """A single normalized requirement line."""

    sort_key: str
    raw: str
    original: Optional[str] = None
    comment: Optional[str] = None
    line_type: str = "req"  # req | blank | comment | unknown


def _normalize_extras(text: str) -> str:
    return re.sub(r"\s*,\s*", ",", text.strip())


def _parse_requirements(text: str) -> List[Requirement]:
    """Parse requirements text into structured Requirement objects."""
    lines = text.splitlines()
    results: List[Requirement] = []

    for raw_line in lines:
        stripped = raw_line.strip()

        if stripped == "":
            results.append(Requirement(sort_key="", raw="", line_type="blank"))
            continue

        if stripped.startswith("#"):
            results.append(Requirement(sort_key="", raw=stripped, line_type="comment"))
            continue

        if stripped.startswith("-"):
            results.append(Requirement(sort_key="", raw=stripped, line_type="unknown"))
            continue

        if "#" in stripped:
            req_part, comment_part = stripped.split("#", 1)
            req_part = req_part.strip()
            comment_part = "#" + comment_part.strip()
        else:
            req_part = stripped
            comment_part = None

        match = _REQ_RE.match(req_part)
        if match:
            pkg, extras, spec = match.groups()
            pkg = pkg.strip().lower()
            extras = _normalize_extras(extras) if extras else None
            spec = (spec or "").strip()
            if extras:
                base = f"{pkg}[{extras}]"
            else:
                base = pkg
            raw = base if not spec else f"{base}{spec}"
            results.append(Requirement(
                sort_key=pkg,
                raw=raw,
                original=stripped,
                comment=comment_part,
                line_type="req",
            ))
        else:
            results.append(Requirement(sort_key="", raw=stripped, line_type="unknown"))

    return results


def _dedupe(requirements: Sequence[Requirement]) -> List[Requirement]:
    """Remove duplicate requirements, keeping first occurrence."""
    seen = set()
    unique: List[Requirement] = []
    for req in requirements:
        if req.line_type == "req":
            key = req.raw.lower()
            if key in seen:
                continue
            seen.add(key)
        unique.append(req)
    return unique


def _format_requirements(requirements: Sequence[Requirement], *, sort: bool = True, drop_comments: bool = False) -> List[str]:
    """Format a sequence of Requirement objects back to lines."""
    reqs = [r for r in requirements if r.line_type == "req"]
    others = [r for r in requirements if r.line_type != "req"]

    if sort:
        reqs = sorted(reqs, key=lambda r: r.sort_key)

    # Dedupe after sorting so stable ordering is preserved.
    reqs = _dedupe(reqs)

    formatted: List[str] = []
    for group in (others, reqs):
        for req in group:
            if req.line_type == "blank":
                formatted.append("")
            elif req.line_type == "comment":
                formatted.append(req.raw)
            elif req.line_type == "unknown":
                formatted.append(req.raw)
            else:
                line = req.raw
                if req.comment and not drop_comments:
                    line = f"{line} {req.comment}"
                formatted.append(line)

    # Strip leading/trailing blank lines.
    while formatted and formatted[0] == "":
        formatted.pop(0)
    while formatted and formatted[-1] == "":
        formatted.pop()

    # Collapse multiple consecutive blank lines to at most one.
    collapsed: List[str] = []
    prev_blank = False
    for line in formatted:
        if line == "":
            if not prev_blank:
                collapsed.append("")
            prev_blank = True
        else:
            collapsed.append(line)
            prev_blank = False

    return collapsed


def format_requirements(text: str, *, sort: bool = True, drop_comments: bool = False) -> str:
    """Format requirements text and return a string.

    Args:
        text: raw requirements.txt content.
        sort: if True, sort requirements alphabetically by package name.
        drop_comments: if True, strip inline comments from requirement lines.

    Returns:
        Formatted requirements text.
    """
    requirements = _parse_requirements(text)
    lines = _format_requirements(requirements, sort=sort, drop_comments=drop_comments)
    return "\n".join(lines) + ("\n" if lines else "")


def diff_requirements(original: str, formatted: str) -> str:
    """Return a human-readable summary of differences between original and formatted."""
    orig_lines = original.splitlines()
    fmt_lines = formatted.rstrip("\n").splitlines()

    changes = []
    max_lines = max(len(orig_lines), len(fmt_lines))
    for i in range(max_lines):
        o = orig_lines[i] if i < len(orig_lines) else "<missing>"
        f = fmt_lines[i] if i < len(fmt_lines) else "<missing>"
        if o != f:
            changes.append(f"L{i + 1}: {o!r} -> {f!r}")

    if not changes:
        return "No changes."
    return "\n".join(changes)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        prog="reqfmt",
        description="Format requirements.txt files with consistent casing and sorting.",
    )
    parser.add_argument("path", nargs="?", default="requirements.txt", help="Path to requirements file (default: requirements.txt)")
    parser.add_argument("--no-sort", action="store_true", help="Do not sort requirements")
    parser.add_argument("--drop-comments", action="store_true", help="Strip inline comments")
    parser.add_argument("--diff", action="store_true", help="Print diff instead of overwriting")
    parser.add_argument("--check", action="store_true", help="Exit 1 if file would change, 0 otherwise")
    parser.add_argument("-o", "--output", help="Write formatted output to this path")

    args = parser.parse_args(list(argv) if argv is not None else None)

    try:
        with open(args.path, "r", encoding="utf-8") as fh:
            original = fh.read()
    except FileNotFoundError:
        print(f"reqfmt: file not found: {args.path}", file=sys.stderr)
        return 1

    formatted = format_requirements(
        original,
        sort=not args.no_sort,
        drop_comments=args.drop_comments,
    )

    if args.diff:
        print(diff_requirements(original, formatted))
        return 0

    if args.check:
        if original != formatted:
            print(f"reqfmt: {args.path} would be reformatted", file=sys.stderr)
            return 1
        print(f"reqfmt: {args.path} is formatted correctly")
        return 0

    destination = args.output or args.path
    with open(destination, "w", encoding="utf-8") as fh:
        fh.write(formatted)

    return 0
