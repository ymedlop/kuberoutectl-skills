---
name: release-and-status
description: Report what kuberoutectl version the user runs and what target or collection they are currently pointed at.
---
<!-- Frontmatter is generic metadata for humans and index/marketplace scanning. It is NOT parsed at runtime by any specific AI client. -->

# Release and status

**Use this when** the user asks "what version am I on?", "what am I pointed at
right now?", or you need that context before diagnosing a problem or filing a bug.

This is **user-facing status**, not the maintainer release process — it never
publishes or tags anything.

## Commands

Read-only:

```
kuberoutectl version
kuberoutectl current
```

## Steps

1. **Version.** Run `kuberoutectl version`. It prints the version, commit, and
   build date baked into the binary. Use this when a behavior might be a
   already-fixed bug, or to confirm an upgrade landed.
2. **Current selection.** Run `kuberoutectl current` to report the target or
   collection recorded by the last `target use` / `collection use`, its health as
   of the last sync, and how fresh that information is.

## Reading the result

- `version` — e.g. `kuberoutectl 1.0.0 (commit abc1234, built 2026-01-01T…)`. The
  version has **no leading `v`** (the release tag `v1.0.0` becomes `1.0.0` here).
  If it reports an older version than expected, an earlier binary may be shadowing
  it on `PATH` — see the installation troubleshooting docs.
- `current` — what the user is pointed at plus staleness. If it says nothing is
  selected, route them through
  [`target-selection`](../target-selection/SKILL.md). If the recorded selection is
  stale or unhealthy, a [`sync-and-verify`](../sync-and-verify/SKILL.md) refresh is
  the next step.
- `-o json` is available for both.

## Safety

- Both commands are strictly read-only. Nothing is written or published.

## Choosing the right command

- "What version am I running?" → `version`.
- "What cluster/view am I on?" → `current`.

## References

- Overview: https://ymedlop.github.io/kuberoutectl/
- Installation & version troubleshooting: https://ymedlop.github.io/kuberoutectl/installation/
