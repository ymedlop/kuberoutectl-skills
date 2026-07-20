---
name: credential-inspection
description: Check which provider credentials are valid or expiring, inspect one in detail, and renew it when the provider supports it.
---
<!-- Frontmatter is generic metadata for humans and index/marketplace scanning. It is NOT parsed at runtime by any specific AI client. -->

# Credential inspection

**Use this when** the user asks "is my access still valid?", "why can't I reach
this cluster?", or "my login expired — fix it". A **credential** is a usable
identity inside a provider; kuberoutectl tracks its health so you can tell an
expired login apart from a genuinely missing cluster.

## Commands

Read-only:

```
kuberoutectl credential list
kuberoutectl credential list --provider azure
kuberoutectl credential show <id>
```

Mutating / interactive:

```
kuberoutectl credential renew <id>
```

## Steps

1. **Survey health.** Run `kuberoutectl credential list` (optionally
   `--provider <name>`). Look for anything flagged expired or unhealthy.
2. **Inspect the problem one.** Run `kuberoutectl credential show <id>` for detail
   on a specific credential.
3. **Renew if supported.** If a credential is expired and the provider supports
   renewal, run `kuberoutectl credential renew <id>` — after confirming with the
   user, since it may open an interactive login. Not every provider can renew:
   static credentials (e.g. kubeconfig client certs) can't be re-authenticated
   from here; in that case tell the user the credential must be refreshed at its
   source.

## Reading the result

- `credential list` — one row per credential with its provider and health status.
  Health reflects the last sync, so re-sync first if the data looks stale (see
  [`sync-and-verify`](../sync-and-verify/SKILL.md)).
- `credential show` — full detail for one credential.
- Whether a credential *can* be renewed is a provider capability — check
  `kuberoutectl inventory providers` if unsure.
- `-o json` gives structured output for both list and show.

## Safety

- `credential list` / `show` are read-only.
- `credential renew` **may trigger an interactive provider login** (browser or
  device flow) and re-authenticates a real identity. Confirm with the user before
  running it, and let them complete any prompt their cloud shows. It does not
  delete anything.
- kuberoutectl does not store secrets itself — it reads health and delegates auth
  to the provider CLI. Never ask the user to paste tokens or keys into it.

## Choosing the right command

- "Which of my logins are still good?" → `credential list`.
- "Details on this one credential" → `credential show`.
- "My access expired, renew it" → `credential renew` (confirm first; may be
  interactive; not all providers support it).

## References

- Overview: https://ymedlop.github.io/kuberoutectl/
- Provider guides (per-cloud auth): https://ymedlop.github.io/kuberoutectl/guides/
