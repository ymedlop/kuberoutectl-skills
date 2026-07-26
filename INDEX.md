# Skill index

Three operator skills, five shared pattern references. Tags come from a closed
vocabulary — see [CONTRIBUTING](CONTRIBUTING.md#tags).

Deliberately small. Every command, flag, MCP tool, and output sample here has been
run against a real CLI, a real MCP server, and a real cluster, and a guard in
`scripts/` re-checks it. Breadth is easy to add and hard to keep true.

The plugin ships the MCP server ([`.mcp.json`](.mcp.json), read-only), so skills
prefer MCP tools and fall back to the CLI only where no tool exists —
[`patterns/mcp-tools.md`](patterns/mcp-tools.md) is the map. "How to run the server"
is plugin configuration, not an operator skill, which is why there is no skill for
it.

## By intent

| Skill | Use it when the user wants to… | Tags |
|-------|-------------------------------|------|
| [`inventory-discovery`](skills/inventory-discovery/SKILL.md) | find out what access they have, set up a provider, or refresh a stale list | `discovery` `identity` `setup` `multi-cluster` `aws` `azure` `gcp` `mutating:local-config` `destructive:opt-in` |
| [`target-selection`](skills/target-selection/SKILL.md) | point `kubectl` at the right cluster, and be sure it *is* the right one | `destination` `routing` `safety` `mutating:kubeconfig` |
| [`access-triage`](skills/access-triage/SKILL.md) | find out why access is not working, check credential health, or get baseline status | `identity` `troubleshooting` `status` `interactive` |

## By tag

| Tag | Skills |
|-----|--------|
| `identity` | inventory-discovery · access-triage |
| `destination` | target-selection |
| `discovery` | inventory-discovery |
| `routing` | target-selection |
| `troubleshooting` | access-triage |
| `status` | access-triage |
| `setup` | inventory-discovery |
| `safety` | target-selection |
| `interactive` | access-triage |
| `multi-cluster` | inventory-discovery |
| `aws` · `azure` · `gcp` | inventory-discovery |
| `mutating:kubeconfig` | target-selection |
| `mutating:local-config` | inventory-discovery |
| `destructive:opt-in` | inventory-discovery |

## Shared patterns

Referenced by skills instead of being repeated in each one. These carry the
cross-cutting knowledge, which is why three skills can cover what twelve did.

| Pattern | Contents |
|---------|----------|
| [`patterns/reading-output.md`](patterns/reading-output.md) | JSON field reference, the `action_hint` decision table, the freshness rule |
| [`patterns/reference-resolution.md`](patterns/reference-resolution.md) | alias vs id vs name; when an alias is unsafe |
| [`patterns/safety-model.md`](patterns/safety-model.md) | the four safety tiers, per command and per MCP tool |
| [`patterns/selectors.md`](patterns/selectors.md) | selector grammar, bare vs namespaced keys, the misleading empty-result message |
| [`patterns/mcp-tools.md`](patterns/mcp-tools.md) | tool inventory, the MCP-first routing rule, and what the MCP surface does not cover |

## Routing by symptom

| The user says… | Start here |
|----------------|------------|
| "what clusters do I have?" | [`inventory-discovery`](skills/inventory-discovery/SKILL.md) |
| "this list is stale" | [`inventory-discovery`](skills/inventory-discovery/SKILL.md) |
| "I only see one AWS account" | [`inventory-discovery`](skills/inventory-discovery/SKILL.md) |
| "switch me to prod" | [`target-selection`](skills/target-selection/SKILL.md) |
| "which cluster am I on?" | [`target-selection`](skills/target-selection/SKILL.md) |
| "kubectl says unauthorized" | [`access-triage`](skills/access-triage/SKILL.md) |
| "my login expired" | [`access-triage`](skills/access-triage/SKILL.md) |
| "a cluster disappeared" | [`access-triage`](skills/access-triage/SKILL.md) |
| "what version am I on?" | [`access-triage`](skills/access-triage/SKILL.md) |
| "connect this to my AI client" | [`patterns/mcp-tools.md`](patterns/mcp-tools.md) — reference, not a skill |

## Not covered yet

Named so a reader knows the boundary rather than guessing:

| Topic | Where it stands |
|-------|-----------------|
| Labels, collections, visibility | Commands exist (`target label`, `collection *`, `target hide`). Selector grammar is in [`patterns/selectors.md`](patterns/selectors.md); no dedicated skill. |
| Fleet-wide permission audits | Removed pending real verification — needs a multi-cluster fleet and live `kubectl auth can-i --as` runs. |
| Correlating cluster symptoms with cloud evidence | Removed pending real verification — needs a connected cloud MCP. |

Both removals were about verifiability, not scope: they were the two largest files
in the repository and the only ones describing tools that had never been run.
