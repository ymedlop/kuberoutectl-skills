#!/usr/bin/env python3
"""Assert the plugin manifests agree with the filesystem and with each other.

Two silent failure modes this exists to catch:

  * A skill is added under skills/ but never listed in plugin.json — it installs
    for nobody, and nothing complains.
  * A skill is renamed or removed and plugin.json keeps pointing at the dead path.

Both are invisible until someone tries to install. So the count is asserted in
*both* directions, not just that the listed paths resolve.

Also checks that the two manifests carry the same version, and that
content-manifest.yaml still declares the layout these paths assume.

Run locally:  python3 scripts/verify-manifests.py
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLUGIN = ROOT / ".claude-plugin" / "plugin.json"
MARKET = ROOT / ".claude-plugin" / "marketplace.json"
CONTENT = ROOT / "content-manifest.yaml"
MCP = ROOT / ".mcp.json"


def main():
    problems = []

    for required in (PLUGIN, MARKET, CONTENT, MCP):
        if not required.exists():
            print(f"error: {required.relative_to(ROOT)} is missing", file=sys.stderr)
            return 2

    plugin = json.loads(PLUGIN.read_text())
    market = json.loads(MARKET.read_text())

    # Every declared path must resolve.
    declared_skills = plugin.get("skills", [])
    for entry in declared_skills:
        if not (ROOT / entry.removeprefix("./")).exists():
            problems.append(f"plugin.json points at a path that does not exist: {entry}")

    # ...and every skill on disk must be declared. This is the direction that
    # catches a new skill nobody wired up.
    on_disk = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
    listed = {entry.strip("./").split("/")[-1] for entry in declared_skills}
    for name in sorted(on_disk - listed):
        problems.append(f"skills/{name}/ exists but is not listed in plugin.json")
    for name in sorted(listed - on_disk):
        problems.append(f"plugin.json lists '{name}' but skills/{name}/SKILL.md is absent")


    # Versions must agree, or a marketplace serves a different build than it names.
    market_version = market.get("metadata", {}).get("version")
    entry_versions = {p.get("version") for p in market.get("plugins", [])}
    # plugin.json needs its own version too: without one, a git-distributed plugin
    # uses the commit SHA, so every commit reads as a new version to every user.
    if not plugin.get("version"):
        problems.append("plugin.json has no version — git distribution would treat "
                        "every commit as a new release")
    entry_versions.add(plugin.get("version"))
    seen = entry_versions | {market_version}
    if len(seen) > 1:
        # sorted() would raise on a None mixed with strings — report, do not crash.
        problems.append(
            "version mismatch across manifests: "
            + ", ".join(repr(v) for v in sorted(seen, key=lambda v: (v is None, v)))
        )

    # The plugin ships the MCP server, so skills may assume the tools exist.
    # If that reference breaks, installing gives skills without their tools.
    declared_mcp = plugin.get("mcpServers")
    if not declared_mcp:
        problems.append("plugin.json no longer declares mcpServers — installing "
                        "would give skills without the MCP tools they prefer")
    elif not (ROOT / declared_mcp.removeprefix("./")).exists():
        problems.append(f"plugin.json mcpServers points at a missing file: {declared_mcp}")
    else:
        servers = json.loads(MCP.read_text()).get("mcpServers", {})
        if not servers:
            problems.append(".mcp.json declares no mcpServers")
        for name, spec in servers.items():
            args = spec.get("args", [])
            if "mcp" not in args:
                problems.append(f".mcp.json server '{name}' does not run `kuberoutectl mcp`")
            if "--read-only" not in args:
                problems.append(
                    f".mcp.json server '{name}' omits --read-only; the shipped server "
                    f"must not expose sync/routing/collection writes")

    # content-manifest.yaml must still describe this layout. Minimal line scan
    # rather than a YAML parse, to keep the repo dependency-free.
    content = CONTENT.read_text()
    for needed in ("skills:", "plugins:", "mcp-servers:", "source-dir: skills",
                   "mcp-config: .mcp.json"):
        if needed not in content:
            problems.append(f"content-manifest.yaml no longer declares '{needed}'")

    for problem in problems:
        print(f"MANIFEST: {problem}", file=sys.stderr)

    if problems:
        print("", file=sys.stderr)
        print("Manifest drift. Every skills/*/ directory must", file=sys.stderr)
        print("be listed in .claude-plugin/plugin.json, and the manifests must share", file=sys.stderr)
        print("one version.", file=sys.stderr)
        return 1

    print(
        f"Manifests ok: {len(on_disk)} skills, MCP server shipped read-only, "
        f"version {market_version}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
