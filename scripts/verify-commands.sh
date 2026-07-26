#!/usr/bin/env bash
# Drift guard: every `kuberoutectl ...` command and long flag referenced anywhere
# in this repo's documentation must still exist in the installed CLI. This is what
# keeps a standalone skills repo from silently rotting against a newer
# kuberoutectl.
#
# Scans fenced code blocks in:  skills/*/SKILL.md, patterns/*.md
#
# CI runs it against the LATEST STABLE release (see
# .github/workflows/verify-commands.yml). Run it locally with `kuberoutectl` on
# PATH: `scripts/verify-commands.sh`. Needs bash 4+ (macOS ships 3.2).
#
# How it works, per command line found in a fenced block:
#   * take the leading run of subcommand-like tokens (lowercase words) as the
#     command path, stopping at the first placeholder / flag / value token;
#   * assert `kuberoutectl <path> --help` exits 0 (the command still exists);
#   * assert every long flag (--foo) on that line appears in that help text.
#
# MCP tool names cannot be checked this way — they only exist inside a running
# server. `scripts/verify-mcp-tools.py` covers those.
set -euo pipefail

if ! command -v kuberoutectl >/dev/null 2>&1; then
  echo "error: kuberoutectl not found on PATH" >&2
  exit 2
fi

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
fail=0
declare -A seen

while IFS= read -r line; do
  line="${line#"${line%%[![:space:]]*}"}"   # ltrim
  [[ "$line" == kuberoutectl\ * ]] || continue

  read -ra toks <<< "$line"

  # Longest leading run of subcommand-like tokens = the command path.
  path=()
  for t in "${toks[@]:1}"; do
    [[ "$t" =~ ^[a-z][a-z-]*$ ]] || break
    path+=("$t")
  done
  [ ${#path[@]} -gt 0 ] || continue

  # Long flags anywhere on the line.
  flags=()
  for t in "${toks[@]:1}"; do
    [[ "$t" =~ ^--[a-z][a-z-]*$ ]] && flags+=("$t")
  done

  key="${path[*]} :: ${flags[*]:-}"
  [[ -n "${seen[$key]:-}" ]] && continue
  seen[$key]=1

  if ! help="$(kuberoutectl "${path[@]}" --help 2>&1)"; then
    echo "DRIFT: 'kuberoutectl ${path[*]}' no longer exists" >&2
    fail=1
    continue
  fi

  for f in "${flags[@]:-}"; do
    [ -n "$f" ] || continue
    if ! grep -q -- "$f" <<< "$help"; then
      echo "DRIFT: flag '$f' not found on 'kuberoutectl ${path[*]}'" >&2
      fail=1
    fi
  done

  echo "ok: kuberoutectl ${path[*]} ${flags[*]:-}"
done < <(
  # Only scan inside fenced code blocks — never prose that happens to start
  # with the word "kuberoutectl".
  while IFS= read -r f; do
    awk '/^[[:space:]]*```/ { infence = !infence; next } infence' "$f"
  done < <(
    find "$root" -mindepth 2 -name '*.md' \
      \( -path "$root/skills/*/SKILL.md" -o -path "$root/patterns/*" \) \
      -not -path "$root/.git/*" | sort
  ) | grep -E '^[[:space:]]*kuberoutectl '
)

if [ "$fail" -ne 0 ]; then
  echo "" >&2
  echo "Command drift detected. Update the affected SKILL.md files to match the" >&2
  echo "current CLI (run 'kuberoutectl <cmd> --help' to see the new surface)." >&2
  exit 1
fi

echo ""
echo "All referenced commands and flags exist in $(kuberoutectl version)."
