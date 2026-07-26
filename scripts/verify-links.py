#!/usr/bin/env python3
"""Assert every relative Markdown link resolves, and is written the canonical way.

Cross-linking is a convention this repo relies on: skills hand off to each other
and to patterns/. A renamed or removed skill silently breaks those links, so this
check runs in CI alongside the command drift guard.

Two classes of failure are reported:

  * BROKEN     — the target does not exist.
  * NON-CANON  — the target exists but the path is written the long way round.
                 A skill linking a sibling must use `../<skill>/SKILL.md`, never
                 `../../skills/<skill>/SKILL.md`. Both resolve, so only a shape
                 check catches the second — and an over-eager find-and-replace
                 during the move to skills/ produces exactly that shape.

External (http/https) links are not fetched — only relative paths are resolved.
Skipped: `.git`; `node_modules`, `dist` and `.astro` under the landing page, whose
READMEs are third-party and full of links relative to their own repositories.

Run locally:  python3 scripts/verify-links.py
"""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(\s*(?!https?:|mailto:|#)([^)\s#]+)")
SKIP_DIRS = {".git", ".planning", "node_modules", "dist", ".astro"}
NON_CANON_SIBLING = re.compile(r"^\.\./\.\./skills/")


def main():
    broken = []
    non_canon = []

    for path in sorted(ROOT.rglob("*.md")):
        if SKIP_DIRS & set(path.parts):
            continue
        inside_skill = path.parent.parent.name == "skills"
        for match in LINK.finditer(path.read_text()):
            link = match.group(1)
            if not (path.parent / link).resolve().exists():
                broken.append((path.relative_to(ROOT), link))
            elif inside_skill and NON_CANON_SIBLING.match(link):
                non_canon.append((path.relative_to(ROOT), link))

    for source, target in broken:
        print(f"BROKEN LINK: {source} -> {target}", file=sys.stderr)
    for source, target in non_canon:
        canon = target.replace("../../skills/", "../", 1)
        print(f"NON-CANONICAL: {source} -> {target}  (use {canon})", file=sys.stderr)

    if broken or non_canon:
        print("", file=sys.stderr)
        if broken:
            print(f"{len(broken)} broken relative link(s). Fix the paths or restore", file=sys.stderr)
            print("the missing files.", file=sys.stderr)
        if non_canon:
            print(f"{len(non_canon)} non-canonical sibling link(s). Inside skills/, a", file=sys.stderr)
            print("sibling skill is ../<name>/SKILL.md — not ../../skills/<name>/.", file=sys.stderr)
        return 1

    print("All relative links resolve, and sibling links are canonical.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
