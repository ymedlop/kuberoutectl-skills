---
name: inventory-discovery
description: Discover what Kubernetes access a user has — check prerequisites, sync a provider, and list the resulting targets.
---
<!-- Frontmatter is generic metadata for humans and index/marketplace scanning. It is NOT parsed at runtime by any specific AI client. -->

# Inventory discovery

**Use this when** the user asks some form of "what Kubernetes clusters / access do
I have?", or is starting fresh and nothing has been discovered yet.

kuberoutectl talks to a provider's own CLI (Azure, AWS, GCP) or reads local
kubeconfig files, then records what it finds in a local JSON cache. Discovery is
the first step before selecting or organizing anything.

## Commands

Read-only:

```
kuberoutectl doctor
kuberoutectl inventory providers
kuberoutectl inventory sources
kuberoutectl inventory scopes
kuberoutectl target list
```

Mutating (safe, idempotent — updates the local cache, keeps user labels):

```
kuberoutectl sync azure
kuberoutectl sync aws
kuberoutectl sync gcp
kuberoutectl sync kubeconfig
```

## Steps

1. **Check prerequisites.** Run `kuberoutectl doctor`. It reports whether each
   provider's CLI is reachable and how binaries resolve. If a provider's CLI is
   missing or the user isn't logged in, point them at the matching
   [provider guide](https://ymedlop.github.io/kuberoutectl/guides/) before syncing.
2. **Pick the provider(s).** Ask the user which cloud they use, or infer from
   `doctor`. Only sync providers they actually have.
3. **Sync.** Run `kuberoutectl sync <provider>` for each one (e.g.
   `kuberoutectl sync azure`). This discovers clusters and credential health and
   writes them to the cache.
4. **Show what was found.** Run `kuberoutectl target list`. Add `-o json` when you
   need to parse the results programmatically.

## Reading the result

- `doctor` — a per-provider readiness view. Anything not "ok" is why a later sync
  would come up empty; resolve it first.
- `inventory providers` — registered providers and their capability flags (e.g.
  whether credentials can be renewed). `inventory sources` / `inventory scopes`
  show the concrete access sources and administrative boundaries (subscriptions,
  accounts, projects) discovered under them.
- `target list` — the selectable clusters. The `ALIAS` column is a short handle
  usable anywhere an `<alias|id|name>` is accepted. Hidden targets are omitted by
  default (see [`label-and-collection-management`](../label-and-collection-management/SKILL.md)).
- `-o json` on any of these gives structured output for filtering.

## Safety

- `doctor` and every `inventory`/`target list` command are read-only.
- `sync` is safe to re-run: it refreshes the cache and **preserves user labels
  and visibility choices**. No confirmation needed.
- `sync` may trigger the provider CLI's own login flow if the session expired —
  let the user complete any interactive auth their cloud prompts for.

## Choosing the right command

- "Is my setup working?" → `doctor`.
- "What clouds / accounts am I connected to?" → `inventory providers` / `scopes`.
- "What clusters can I reach?" → `sync <provider>` then `target list`.

## References

- Overview: https://ymedlop.github.io/kuberoutectl/
- Provider setup guides: https://ymedlop.github.io/kuberoutectl/guides/
- Installation: https://ymedlop.github.io/kuberoutectl/installation/
