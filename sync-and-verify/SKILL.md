---
name: sync-and-verify
description: Refresh the local inventory from a provider without losing user labels, and verify the result. Covers cache cleanup (delete/clear) safely.
---
<!-- Frontmatter is generic metadata for humans and index/marketplace scanning. It is NOT parsed at runtime by any specific AI client. -->

# Sync and verify

**Use this when** the user wants to refresh their cluster inventory ("re-scan my
clusters", "I just created a new AKS", "this list looks stale"), and reassure them
their own labels and grouping survive. Also covers cleaning up stale cache
entries.

`sync` re-discovers clusters and credential health from a provider and updates the
local JSON cache. **User labels, collections, and visibility choices survive a
sync** — only provider-derived facts are refreshed.

## Commands

Mutating (safe, idempotent):

```
kuberoutectl sync azure
kuberoutectl sync aws
kuberoutectl sync gcp
kuberoutectl sync kubeconfig
```

Verify (read-only):

```
kuberoutectl target list
kuberoutectl target label list <alias|id|name>
kuberoutectl current
```

Cache cleanup (destructive — confirm with the user):

```
kuberoutectl target delete <alias|id|name>
kuberoutectl target clear
kuberoutectl target clear --yes
```

## Steps

1. **Sync.** Run `kuberoutectl sync <provider>` for the relevant cloud. Let the
   user complete any interactive login the provider prompts for.
2. **Verify the inventory.** Run `kuberoutectl target list` and confirm the
   expected clusters appear (new ones added, gone ones removed).
3. **Confirm labels survived.** For a target the user had tagged, run
   `kuberoutectl target label list <alias>` and show the labels are intact — this
   is the reassurance that re-syncing is safe.
4. **Confirm selection.** `kuberoutectl current` shows whether what they're
   pointed at is still present and healthy after the refresh.

## Reading the result

- After sync, `target list` reflects the provider's current reality. A cluster
  that vanished was deleted upstream; a new row is a newly discovered cluster.
- `label list` should still show the user's labels — if it doesn't, that's a bug
  worth reporting, not expected behavior.
- `-o json` is available for diffing before/after programmatically.

## Safety

- `sync` is **safe and idempotent** — re-run it freely. It never discards user
  labels, collections, or visibility.
- `target delete <ref>` removes **one** target from the local cache. It is a cache
  cleanup, not a permanent exclusion — a later `sync` re-adds it if the cluster
  still exists. There is no built-in prompt, so **confirm with the user first**.
  If they want it gone from the list but reversibly, prefer `target hide` (see
  [`label-and-collection-management`](../label-and-collection-management/SKILL.md)).
- `target clear` removes **all** targets from the cache. It prompts for
  confirmation unless `--yes` is given — **do not pass `--yes` on the user's
  behalf without explicit confirmation.** Scopes, credentials, and sources are
  kept, and a resync repopulates targets.

## Choosing the right command

- "Refresh my clusters" → `sync <provider>`.
- "Will I lose my labels?" → no; show `label list` after syncing to prove it.
- "Remove this one stale entry" → `target delete` (confirm; resync re-adds) or
  `target hide` (reversible, survives resync).
- "Wipe and rebuild the whole list" → `target clear` then `sync` (confirm; never
  auto-`--yes`).

## References

- Overview: https://ymedlop.github.io/kuberoutectl/
- Organizing (why labels/visibility survive): https://ymedlop.github.io/kuberoutectl/organizing/
- Provider guides: https://ymedlop.github.io/kuberoutectl/guides/
