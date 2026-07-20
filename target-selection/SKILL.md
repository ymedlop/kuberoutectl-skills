---
name: target-selection
description: Point kubectl at the right Kubernetes cluster — list, inspect, and select a target, with or without touching kubeconfig.
---
<!-- Frontmatter is generic metadata for humans and index/marketplace scanning. It is NOT parsed at runtime by any specific AI client. -->

# Target selection

**Use this when** the user wants to route `kubectl` at a specific cluster, or asks
"switch me to <cluster>", "which one am I on?", or "get me credentials for X".

A **target** is a selectable Kubernetes destination (an AKS/EKS/GKE cluster or a
kubeconfig context). Selecting one with `target use` fetches its credentials into
`~/.kube/config` and makes it the current `kubectl` context.

## Commands

Read-only:

```
kuberoutectl target list
kuberoutectl target list --all
kuberoutectl target list --provider azure
kuberoutectl target list --selector env=prod
kuberoutectl target inspect <alias|id|name>
kuberoutectl current
```

Mutating:

```
kuberoutectl target use <alias|id|name>
kuberoutectl target use <alias|id|name> --no-kubeconfig
```

## Steps

1. **Find the target.** Run `kuberoutectl target list`. Narrow with `--provider`
   or `--selector key=value` (repeatable) when the list is long. Use the `ALIAS`
   as the handle. `-w`/`--wide` also prints the full target ID.
2. **Confirm it's the right one.** If there's any ambiguity (similar names across
   environments), run `kuberoutectl target inspect <alias>` and confirm the
   provider, scope, and labels with the user before switching.
3. **Select it.** Run `kuberoutectl target use <alias>`. This updates
   `~/.kube/config` and sets the current `kubectl` context via the provider's
   native flow (e.g. `az aks get-credentials`, `aws eks update-kubeconfig`).
4. **Verify.** Run `kuberoutectl current` to confirm what's now selected.

Use `--no-kubeconfig` when the user wants to record the selection **without**
modifying their kubeconfig or changing their active `kubectl` context.

## Reading the result

- `target list` — one row per cluster: `ALIAS`, name, provider, scope, health.
  Hidden targets are excluded unless you pass `--all`; `--selector hidden=true`
  lists only hidden ones.
- `target inspect` — full detail for one target, including system and user labels.
- `current` — the target (or collection) recorded by the last `use`, its health as
  of the last sync, and how fresh that information is.
- `-o json` on any of these returns structured output.

## Safety

- `target list` / `inspect` / `current` are read-only.
- `target use` **modifies `~/.kube/config` and changes the active `kubectl`
  context** — a real, immediate change to what the user's `kubectl` talks to.
  Confirm *which* cluster before running it, especially when prod and non-prod
  targets look similar. Use `--no-kubeconfig` if they only want the selection
  recorded.
- If `target use` reports a credential problem, the credential likely needs
  renewing — see [`credential-inspection`](../credential-inspection/SKILL.md).

## Choosing the right command

- "What can I reach?" → `target list` (+ filters).
- "Tell me about this cluster" → `target inspect`.
- "Switch me to it" → `target use`.
- "Just remember my choice, don't touch kubeconfig" → `target use --no-kubeconfig`.
- "What am I on right now?" → `current`.

## References

- Overview: https://ymedlop.github.io/kuberoutectl/
- Organizing (labels, selectors, visibility): https://ymedlop.github.io/kuberoutectl/organizing/
- Provider guides: https://ymedlop.github.io/kuberoutectl/guides/
