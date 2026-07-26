# Changelog

Versions are this repository's own, not kuberoutectl's. Bumping
`.claude-plugin/marketplace.json` → `metadata.version` on `main` cuts a release —
see [`.github/workflows/create-release.yml`](.github/workflows/create-release.yml).
A release is blocked unless all six guards pass against the latest stable CLI, and
unless this file has a matching `##` section.

## 0.1.0

First packaged release. Not yet published to a marketplace.

**Skills** — three, covering the operator loop:

- `inventory-discovery` — prerequisites, provider setup, multi-account AWS, sync, verification
- `target-selection` — verify a loose reference resolves to the intended cluster, then select it
- `access-triage` — separate a missing prerequisite, an expired identity, a stale cache, and an absent cluster

**MCP first.** The plugin ships `.mcp.json` running `kuberoutectl mcp --read-only`,
so installing registers the tools and the skills prefer them over shelling out. Each
skill carries a routing table naming which tool covers each step, and distinguishing
a genuine gap (`doctor`, `setup aws-sso` have no tool) from a deliberate guardrail
(`credential renew`, `target delete`, `target clear`, `target hide`/`unhide` are
withheld in both modes).

**Shared patterns** carry the cross-cutting knowledge, linked rather than repeated:
field reference and the `action_hint` table, alias-vs-id resolution, the four safety
tiers, selector grammar, and the MCP tool map.

**Six drift guards**, in CI and weekly against the latest stable release: commands
and flags, MCP tool surface, links, frontmatter, manifests, vendor-neutrality.

Verified against **kuberoutectl v1.1.0**.
