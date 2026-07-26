#!/usr/bin/env python3
"""Assert no assistant or vendor name leaks into vendor-neutral content.

The README promises skills carry "no assumptions about which assistant, agent
framework, or MCP client is reading them". A promise enforced only by review erodes
one pull request at a time, so it is enforced here instead.

Scope, and why:

  * CHECKED   — skills/ and patterns/. This is the portable content.
  * EXEMPT    — .claude-plugin/ and .mcp.json (client packaging is client-specific
                by definition), README.md and CONTRIBUTING.md (they must be able to
                *discuss* clients), scripts/ (this file names the vendors it
                forbids).

kuberoutectl's own surface — commands, flags, MCP tool names — is product surface
and is welcome anywhere. Only *client* names are forbidden.

Run locally:  python3 scripts/verify-neutrality.py
"""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

CHECKED_DIRS = ("skills", "patterns")
DENYLIST = [
    "claude",
    "anthropic",
    "codex",
    "openai",
    "chatgpt",
    "gemini",
    "copilot",
    "cursor",
    "windsurf",
]
# Word-boundary match so "kuberoutectl.io/..." and ordinary prose are unaffected.
PATTERN = re.compile(r"\b(" + "|".join(DENYLIST) + r")\b", re.IGNORECASE)


def main():
    hits = []
    checked = 0

    for directory in CHECKED_DIRS:
        for path in sorted((ROOT / directory).rglob("*.md")):
            checked += 1
            for number, line in enumerate(path.read_text().split("\n"), start=1):
                match = PATTERN.search(line)
                if match:
                    hits.append((path.relative_to(ROOT), number, match.group(1), line.strip()))

    if not checked:
        print("error: no content found to check", file=sys.stderr)
        return 2

    for path, number, word, line in hits:
        print(f"VENDOR NAME: {path}:{number} '{word}' — {line[:80]}", file=sys.stderr)

    if hits:
        print("", file=sys.stderr)
        print(f"{len(hits)} vendor/assistant name(s) in vendor-neutral content.", file=sys.stderr)
        print("Client-specific material belongs in .claude-plugin/ or .mcp.json,", file=sys.stderr)
        print("never in a SKILL.md or a pattern.", file=sys.stderr)
        return 1

    print(f"Neutrality ok: {checked} files, no vendor names.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
