#!/usr/bin/env python3
"""Assert each skill carries byte-identical copies of the patterns it cites.

A plugin manifest lists skill *directories*. Anything outside them — `patterns/`
included — may not travel to an installed client, which would leave every
`../../patterns/…` link dangling. Both reference implementations we studied
(fortify/skills, microsoft/azure-skills) solved this by duplicating shared reference
files into each skill rather than sharing a folder; fortify ships five copies of
`fcli-install.md`.

Duplication without a check is how copies drift. So: `patterns/` stays the canon,
each skill gets `references/` copies of what it cites, and this guard asserts

  * every pattern a skill links to exists in its references/ and is byte-identical,
  * the copy set is transitively closed — a copied pattern that links to a sibling
    pattern brings that sibling too, or its same-directory link breaks,
  * no orphan copies: a references/ file nothing links to is dead weight,
  * patterns contain no relative path links. This is what makes byte-identity
    possible: a `../` link resolves differently at patterns/x.md than at
    skills/y/references/x.md. Use absolute URLs instead.

Run locally:  python3 scripts/verify-copies.py
"""

import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PATTERNS = ROOT / "patterns"
SKILLS = ROOT / "skills"

LINK = re.compile(r"\]\(\s*(?!https?:|mailto:|#)([^)\s#]+)")
REF_LINK = re.compile(r"\]\(\s*references/([a-z0-9-]+\.md)")


def digest(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    problems = []

    canon = {p.name: p for p in sorted(PATTERNS.glob("*.md"))}
    if not canon:
        print("error: no patterns found under patterns/", file=sys.stderr)
        return 2

    # A pattern must be relocatable, or its copies cannot be identical.
    for name, path in canon.items():
        for match in LINK.finditer(path.read_text()):
            target = match.group(1)
            if "/" in target:
                problems.append(
                    f"patterns/{name} links to '{target}' — patterns are copied to a "
                    f"different depth, so relative path links break. Use an absolute URL."
                )

    # Which patterns does each pattern need beside it?
    deps = {
        name: {m.group(1) for m in LINK.finditer(p.read_text()) if m.group(1) in canon}
        for name, p in canon.items()
    }

    def closure(seeds):
        out, stack = set(), list(seeds)
        while stack:
            cur = stack.pop()
            if cur in out:
                continue
            out.add(cur)
            stack.extend(deps[cur] - out)
        return out

    skills = sorted(d for d in SKILLS.iterdir() if (d / "SKILL.md").exists())
    total_copies = 0

    for skill in skills:
        text = (skill / "SKILL.md").read_text()
        cited = {m.group(1) for m in REF_LINK.finditer(text)}

        unknown = cited - set(canon)
        for name in sorted(unknown):
            problems.append(f"skills/{skill.name} links references/{name}, which is not a pattern")

        required = closure(cited & set(canon))
        refs = skill / "references"
        present = {p.name for p in refs.glob("*.md")} if refs.is_dir() else set()
        total_copies += len(present)

        for name in sorted(required - present):
            why = "cited" if name in cited else "needed by a cited pattern"
            problems.append(f"skills/{skill.name}/references/{name} is missing ({why})")

        for name in sorted(present - required):
            problems.append(
                f"skills/{skill.name}/references/{name} is an orphan — nothing links to it"
            )

        for name in sorted(required & present):
            if digest(canon[name]) != digest(refs / name):
                problems.append(
                    f"skills/{skill.name}/references/{name} has drifted from patterns/{name} "
                    f"— copy the canon over it"
                )

    for problem in problems:
        print(f"COPY: {problem}", file=sys.stderr)

    if problems:
        print("", file=sys.stderr)
        print("patterns/ is the canon. Refresh a skill's copies with:", file=sys.stderr)
        print("  cp patterns/<name>.md skills/<skill>/references/<name>.md", file=sys.stderr)
        return 1

    print(
        f"Copies ok: {len(canon)} patterns, {total_copies} copies across "
        f"{len(skills)} skills, all byte-identical."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
