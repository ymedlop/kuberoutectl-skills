#!/usr/bin/env python3
"""Drift guard for the MCP tool surface.

`scripts/verify-commands.sh` checks CLI commands and flags. It cannot check MCP
tool names, because those only exist inside a running server. This script does:

  * starts `kuberoutectl mcp` and `kuberoutectl mcp --read-only` over stdio,
  * asks each for `tools/list`,
  * asserts every tool name documented in patterns/mcp-tools.md exists,
  * asserts no undocumented tool has appeared,
  * asserts `--read-only` withholds exactly the tools the doc says it withholds.

The expected read-only behaviour is read FROM the doc's inventory table, not from
a constant in this file. A constant would be a second source of truth: editing the
table to claim a write tool is read-only-safe would then still pass.

Run locally with `kuberoutectl` on PATH:  python3 scripts/verify-mcp-tools.py
"""

import json
import pathlib
import re
import select
import shutil
import subprocess
import sys

# A stdio server that starts but never answers would otherwise block forever on
# readline(). CI has a job timeout as a backstop; this fails fast and says why.
READ_TIMEOUT_SECONDS = 15

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = ROOT / "patterns" / "mcp-tools.md"

# Rows of the inventory table: | `tool_name` | args | tier | yes-or-no |
# The last cell is whether --read-only exposes it. Bold markers are stripped.
INVENTORY_ROW = re.compile(
    r"^\|\s*`([a-z_]+)`\s*\|[^|]*\|[^|]*\|\s*\**\s*(yes|no)\s*\**\s*\|",
    re.MULTILINE | re.IGNORECASE,
)


def server_tools(args):
    """Return the set of tool names a `kuberoutectl mcp [args]` server exposes."""
    proc = subprocess.Popen(
        ["kuberoutectl", "mcp", *args],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        bufsize=1,
    )

    def send(msg):
        proc.stdin.write(json.dumps(msg) + "\n")
        proc.stdin.flush()

    def read(what):
        ready, _, _ = select.select([proc.stdout], [], [], READ_TIMEOUT_SECONDS)
        if not ready:
            raise RuntimeError(
                f"server did not answer {what} within {READ_TIMEOUT_SECONDS}s"
            )
        line = proc.stdout.readline()
        if not line:
            raise RuntimeError(f"server closed before answering {what}")
        return line

    try:
        send({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "verify-mcp-tools", "version": "1"},
            },
        })
        read("initialize")
        send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        return {t["name"] for t in json.loads(read("tools/list"))["result"]["tools"]}
    finally:
        proc.stdin.close()
        proc.terminate()
        proc.wait(timeout=5)


def documented_inventory():
    """{tool_name: exposed_under_read_only} parsed from the SKILL.md table."""
    return {
        name: answer.lower() == "yes"
        for name, answer in INVENTORY_ROW.findall(SKILL.read_text())
    }


def main():
    if shutil.which("kuberoutectl") is None:
        print("error: kuberoutectl not found on PATH", file=sys.stderr)
        return 2

    fail = False
    inventory = documented_inventory()
    if not inventory:
        print(f"error: no tool rows found in {SKILL.relative_to(ROOT)}", file=sys.stderr)
        return 2

    documented = set(inventory)
    full = server_tools([])
    read_only = server_tools(["--read-only"])

    for name in sorted(documented - full):
        print(f"DRIFT: tool '{name}' is documented but the server does not expose it", file=sys.stderr)
        fail = True

    for name in sorted(full - documented):
        print(f"DRIFT: tool '{name}' is exposed but undocumented in {SKILL.relative_to(ROOT)}", file=sys.stderr)
        fail = True

    # Compare the doc's claim against the server, per tool the doc knows about.
    for name in sorted(documented & full):
        claims_exposed = inventory[name]
        actually_exposed = name in read_only
        if claims_exposed and not actually_exposed:
            print(
                f"DRIFT: '{name}' is documented as available under --read-only "
                f"but the server withholds it",
                file=sys.stderr,
            )
            fail = True
        elif not claims_exposed and actually_exposed:
            print(
                f"DRIFT: '{name}' is documented as withheld under --read-only "
                f"but the server exposes it",
                file=sys.stderr,
            )
            fail = True

    # Independent safety assertion: --read-only must never be a superset.
    for name in sorted(read_only - full):
        print(f"DRIFT: '{name}' appears under --read-only but not in full mode", file=sys.stderr)
        fail = True

    if fail:
        print("", file=sys.stderr)
        print("MCP tool drift detected. Update the tool inventory and CLI/MCP mapping", file=sys.stderr)
        print("tables in patterns/mcp-tools.md to match the current server.", file=sys.stderr)
        return 1

    print(f"MCP tools ok: {len(full)} in full mode, {len(read_only)} under --read-only.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
