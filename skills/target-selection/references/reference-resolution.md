# Reference resolution: alias vs id vs name

Anywhere kuberoutectl accepts `<alias|id|name>`, all three work. They are not
equally safe.

| Reference | Shape | Unique? | Use for |
|-----------|-------|---------|---------|
| `alias` | `cluster-test` | **No** — short handle, can collide across environments | Interactive convenience, after verification |
| `name` | `cluster-test` | **No** — same cluster name can exist in many scopes | Human conversation only |
| `id` | `gcp:project-9adf8303-cb36-474f-b12:europe-west3:cluster-test` | **Yes** — encodes provider, scope, region, name | Scripts, collections' `--static`, anything with blast radius |

## The rule

**Read with an alias. Act with an id.**

Any command that changes what `kubectl` talks to
([Tier 3](safety-model.md#tier-3--changes-what-kubectl-talks-to)) should be given
the full `id` when the user's phrasing was loose — "prod", "the EU cluster", "that
one". The cost of resolving is one read-only call; the cost of guessing wrong is
running against the wrong cluster.

## Ambiguity check

Before acting on a name or alias, confirm there is exactly one candidate:

```
kuberoutectl target list -o json
```

Then count matches on `name` (or `alias`) client-side. More than one result means
the reference is unsafe — show the user the candidates with their `scope_id` and
`region`, and ask which one. Never pick the first row.

Full workflow: [`target-selection`](https://github.com/ymedlop/kuberoutectl-skills/blob/main/skills/target-selection/SKILL.md).

## Getting the id

```
kuberoutectl target list --wide
kuberoutectl target inspect <alias>
```

`--wide` adds the full ID column to the list. `target inspect` prints it as the
`ID` line, alongside `Scope` and `Credential` — the two joins that tell you which
administrative boundary and which identity are actually involved.

## Other reference types

- **Credential id** — from `credential list`. A target's `credential_id` field
  points at it. Not interchangeable with a target reference.
- **Collection name** — collections are referenced by name only; there is no id.
  `--static` members inside a collection must be **full target ids**, not aliases.
- **Scope id** — from `inventory scopes`, e.g.
  `gcp:project:project-9adf8303-cb36-474f-b12`. Used for correlation against cloud
  providers, not as a command argument.
