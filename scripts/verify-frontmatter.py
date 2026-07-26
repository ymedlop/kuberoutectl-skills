#!/usr/bin/env python3
"""Assert every skill declares the frontmatter the manifests rely on.

A manifest points at a *directory*; a client displays the `name` inside it. Those
two can drift silently after a rename, which is why `name` is checked against the
directory rather than merely for presence.

Hand-parsed on purpose: frontmatter here is a fixed block with at most two levels
of nesting, so a ~25-line parser avoids making PyYAML a CI dependency.

What this CANNOT do: verify that `tested-with` is true. It checks the field is
present and non-empty. Truthfulness is the author's claim, recorded at authoring
time; whether the commands still work against the current CLI is what
verify-commands.sh and verify-mcp-tools.py answer.

Run locally:  python3 scripts/verify-frontmatter.py
"""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

SKILL_REQUIRED = [
    ("name",),
    ("description",),
    ("license",),
    ("metadata", "version"),
    ("metadata", "tested-with", "kuberoutectl"),
]


def parse_frontmatter(path):
    """Return a nested dict of the leading --- block, or None if absent."""
    lines = path.read_text().split("\n")
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = lines.index("---", 1)
    except ValueError:
        return None

    root, stack = {}, [(-1, {})]
    stack[0] = (-1, root)
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        key, _, value = raw.strip().partition(":")
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        container = stack[-1][1]
        value = value.strip().strip('"').strip("'")
        if value:
            container[key.strip()] = value
        else:
            child = {}
            container[key.strip()] = child
            stack.append((indent, child))
    return root


def get(data, path):
    for part in path:
        if not isinstance(data, dict) or part not in data:
            return None
        data = data[part]
    return data if isinstance(data, str) else None


def check(path, required, expect_name=None):
    problems = []
    data = parse_frontmatter(path)
    if data is None:
        return [f"{path.relative_to(ROOT)}: no frontmatter block"]

    for field in required:
        if not get(data, field):
            problems.append(
                f"{path.relative_to(ROOT)}: missing or empty '{'.'.join(field)}'"
            )

    if expect_name and data.get("name") not in (None, expect_name):
        problems.append(
            f"{path.relative_to(ROOT)}: name is '{data['name']}' "
            f"but the directory is '{expect_name}'"
        )
    return problems


def main():
    problems, skills = [], 0

    for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
        skills += 1
        problems += check(path, SKILL_REQUIRED, expect_name=path.parent.name)

    if not skills:
        print("error: no skills found under skills/", file=sys.stderr)
        return 2

    for problem in problems:
        print(f"FRONTMATTER: {problem}", file=sys.stderr)

    if problems:
        print("", file=sys.stderr)
        print("Required in every skills/*/SKILL.md:", file=sys.stderr)
        print("  name (== directory), description, license,", file=sys.stderr)
        print("  metadata.version, metadata.tested-with.kuberoutectl", file=sys.stderr)
        return 1

    print(f"Frontmatter ok: {skills} skills.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
