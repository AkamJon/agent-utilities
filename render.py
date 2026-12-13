#!/usr/bin/env python3
"""Render tools.tsv into this repo's README table, a consumer's AGENTS.md block, or a list of commands.

  render.py readme [--check]
  render.py agents FILE [--platform macos|windows] [--no-guardrails] [--check]
  render.py commands [--platform macos|windows]

readme and agents rewrite only the text between their BEGIN/END markers. With --check they change nothing
and exit 1 when the file is out of date. agents --no-guardrails leaves out every note part marked `guardrail:`
and the scanner category's scope, so the block only says what is installed and how to run it.
Standard library only, so it runs with plain `python3 -I`.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE / "tools.tsv"
README = HERE / "README.md"

CATEGORIES = {
    "search": "Search, diff, and code",
    "lint": "Check your own edits",
    "data": "Data",
    "scan": "Scanners",
    "network": "Network and TLS",
    "helpers": "Images, terminal sessions, and shell helpers",
}
# Category labels that carry a guardrail; agents --no-guardrails uses the plain label from CATEGORIES.
GUARDED_CATEGORIES = {"scan": "Scanners (only on the user's own code and images)"}
GUARDRAIL = "guardrail: "
PLATFORMS = ("macos", "windows")
README_MARKERS = ("<!-- BEGIN tools -->", "<!-- END tools -->")
AGENTS_MARKERS = ("<!-- BEGIN agent-utilities -->", "<!-- END agent-utilities -->")


@dataclass(frozen=True)
class Tool:
    command: str
    category: str
    purpose: str
    macos: str
    windows: str
    note: str

    def install(self, platform: str) -> str:
        return self.macos if platform == "macos" else self.windows

    def available(self, platform: str) -> bool:
        return self.install(platform) not in ("", "-")

    def note_text(self, guardrails: bool = True) -> str:
        """The note; its `; `-separated parts marked `guardrail:` are unmarked, or dropped without guardrails."""
        parts = []
        for part in self.note.split("; ") if self.note else []:
            if part.startswith(GUARDRAIL):
                if not guardrails:
                    continue
                part = part[len(GUARDRAIL):]
            parts.append(part)
        return "; ".join(parts)

    def runner(self, platform: str) -> str | None:
        """uvx or npx when the tool runs on demand instead of being installed, else None."""
        kind = self.install(platform).partition(":")[0]
        return kind if kind in ("uvx", "npx") else None


def load_tools() -> list[Tool]:
    tools: list[Tool] = []
    for n, line in enumerate(TOOLS.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        fields = line.split("|")
        if len(fields) != 6:
            sys.exit(
                f"{TOOLS.name}:{n}: expected 6 |-separated fields, found {len(fields)}"
            )
        tool = Tool(*(f.strip() for f in fields))
        if tool.category not in CATEGORIES:
            sys.exit(f"{TOOLS.name}:{n}: unknown category {tool.category!r}")
        for platform in PLATFORMS:
            value = tool.install(platform)
            if value not in ("", "-") and value.partition(":")[0] not in (
                "brew",
                "cask",
                "winget",
                "scoop",
                "pipx",
                "npm",
                "uvx",
                "npx",
            ):
                sys.exit(f"{TOOLS.name}:{n}: unknown {platform} installer {value!r}")
        tools.append(tool)
    commands = [t.command for t in tools]
    if dupes := sorted({c for c in commands if commands.count(c) > 1}):
        sys.exit(f"{TOOLS.name}: duplicate commands: {', '.join(dupes)}")
    return tools


def by_category(
    tools: list[Tool], guardrails: bool = True
) -> list[tuple[str, list[Tool]]]:
    return [
        (
            GUARDED_CATEGORIES.get(key, label) if guardrails else label,
            [t for t in tools if t.category == key],
        )
        for key, label in CATEGORIES.items()
    ]


def readme_block(tools: list[Tool]) -> str:
    def cell(value: str) -> str:
        return {"": "", "-": "none"}.get(value, f"`{value}`")

    lines = [
        "| Command | Purpose | macOS | Windows | Agent note |",
        "| --- | --- | --- | --- | --- |",
    ]
    for label, group in by_category(tools):
        if group:
            lines.append(f"| **{label}** | | | | |")
        lines += [
            f"| `{t.command}` | {t.purpose} | {cell(t.macos)} | {cell(t.windows)} | {t.note.replace(GUARDRAIL, "*guardrail:* ")} |"
            for t in group
        ]
    return "\n".join(lines) + "\n"


def agents_block(tools: list[Tool], platform: str, guardrails: bool = True) -> str:
    lines = [
        "<!-- Generated from agent-utilities/tools.tsv by render.py; edit that file, not this block. -->",
    ]
    for label, group in by_category(tools, guardrails):
        group = [t for t in group if t.available(platform)]
        if not group:
            continue
        names = {
            t: f"`{t.runner(platform)} {t.command}`"
            if t.runner(platform)
            else f"`{t.command}`"
            for t in group
        }
        lines.append(f"- {label}: {', '.join(names.values())}.")
        lines += [
            f"  - {names[t]}: {t.note_text(guardrails)}"
            for t in group
            if t.note_text(guardrails)
        ]
    return "\n".join(lines) + "\n"


def replace_block(path: Path, markers: tuple[str, str], block: str, check: bool) -> int:
    text = path.read_text(encoding="utf-8")
    begin, end = markers
    start, stop = text.find(begin), text.find(end)
    if start < 0 or stop < start:
        print(f"{path}: missing {begin} ... {end} markers", file=sys.stderr)
        return 2
    head = text[: start + len(begin)] + "\n"
    updated = head + block + text[stop:]
    if updated == text:
        return 0
    if check:
        print(
            f"{path}: out of date with tools.tsv; regenerate it with render.py",
            file=sys.stderr,
        )
        return 1
    path.write_text(updated, encoding="utf-8")
    print(f"updated {path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="action", required=True)
    readme = sub.add_parser(
        "readme", help="rewrite the tools table in this repo's README.md"
    )
    readme.add_argument("--check", action="store_true")
    agents = sub.add_parser(
        "agents", help="rewrite the agent-utilities block in an AGENTS.md"
    )
    agents.add_argument("file", type=Path)
    agents.add_argument("--platform", choices=PLATFORMS, default="macos")
    agents.add_argument(
        "--no-guardrails",
        action="store_true",
        help="leave out notes marked guardrail: (tools and how to run them only)",
    )
    agents.add_argument("--check", action="store_true")
    commands = sub.add_parser(
        "commands", help="print the installed commands for a platform, one per line"
    )
    commands.add_argument("--platform", choices=PLATFORMS, default="macos")
    args = parser.parse_args()

    tools = load_tools()
    if args.action == "readme":
        return replace_block(README, README_MARKERS, readme_block(tools), args.check)
    if args.action == "agents":
        return replace_block(
            args.file, AGENTS_MARKERS, agents_block(tools, args.platform, not args.no_guardrails),
            args.check,
        )
    for t in tools:
        if t.available(args.platform) and not t.runner(args.platform):
            print(t.command)
    return 0


if __name__ == "__main__":
    sys.exit(main())
