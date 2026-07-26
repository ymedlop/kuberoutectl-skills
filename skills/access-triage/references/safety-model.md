# Safety model

Four tiers. Every command and MCP tool in this repo belongs to exactly one. Skills
state the tier next to the command; this file is the single definition.

## Tier 1 — Read-only

No state changes anywhere. Safe to run unprompted, in any environment.

```
kuberoutectl doctor
kuberoutectl version
kuberoutectl current
kuberoutectl inventory providers
kuberoutectl inventory sources
kuberoutectl inventory scopes
kuberoutectl target list
kuberoutectl target inspect <alias|id|name>
kuberoutectl target label list <alias|id|name>
kuberoutectl credential list
kuberoutectl credential show <id>
kuberoutectl collection list
kuberoutectl collection show <name>
```

MCP equivalents: `list_targets`, `get_target`, `list_credentials`,
`list_providers`, `list_scopes`, `list_sources`, `list_collections`,
`get_collection`, `get_status`. These nine are exactly what
`kuberoutectl mcp --read-only` exposes.

## Tier 2 — Local cache changes, idempotent

Rewrites the local JSON cache from the provider's current reality. Re-runnable.
**User labels, collections, and visibility survive.** No confirmation needed.

```
kuberoutectl sync azure
kuberoutectl sync aws
kuberoutectl sync gcp
kuberoutectl sync kubeconfig
```

Also here: labels, collections, and visibility, which are local-only, reversible,
and survive resync.

```
kuberoutectl target label add <alias|id|name> <key>=<value>
kuberoutectl target label remove <alias|id|name> <key>
kuberoutectl target hide <alias|id|name>
kuberoutectl target unhide <alias|id|name>
kuberoutectl collection create <name> --selector <expr>
kuberoutectl collection use <name>
```

MCP: `sync_provider`, `create_or_update_collection`.

Caveat: `sync` may trigger the provider CLI's own login flow if the session
expired. Let the user complete it.

## Tier 3 — Changes what `kubectl` talks to

Immediate, externally visible effect: rewrites `~/.kube/config` and moves the
active context. **Confirm which cluster before running.**

```
kuberoutectl target use <alias|id|name>
```

MCP: `use_target` with `activate: true`.

Non-mutating variants — record the selection only, leave kubeconfig untouched:

```
kuberoutectl target use <alias|id|name> --no-kubeconfig
```

MCP: `use_target` with `activate` unset or false.

Before any Tier 3 call on a reference the user gave loosely ("prod", "the EU
one"), run the [`target-selection`](https://github.com/ymedlop/kuberoutectl-skills/blob/main/skills/target-selection/SKILL.md)
skill first. Aliases are not unique.

## Tier 4 — Destructive or interactive. Always confirm.

```
kuberoutectl target delete <alias|id|name>
kuberoutectl target clear
kuberoutectl credential renew <id>
```

- `target delete` — removes one target from the local cache. No built-in prompt.
  A later `sync` re-adds it if the cluster still exists. Prefer `target hide` when
  the user just wants it out of the way.
- `target clear` — removes **all** targets. Prompts unless `--yes` is passed.
  **Never pass `--yes` on the user's behalf without explicit confirmation.**
- `credential renew` — re-authenticates a real identity, may open a browser or
  device-code flow. Check `capabilities.can_renew` first (see
  [`reading-output`](reading-output.md)); it is impossible on providers that
  report `can_renew: false`.

**None of Tier 4 is reachable over MCP.** The MCP server exposes no delete, no
clear, no renew, and no secret material — in either mode.

## Things kuberoutectl never does

- It does not store secrets. It reads health and delegates authentication to the
  provider CLI. Never ask a user to paste a token or key into it.
- It does not mutate cloud resources or cluster state. The only external write in
  the whole surface is `~/.kube/config` (Tier 3) and, for
  `setup aws-sso`, appending missing profiles to `~/.aws/config`.
