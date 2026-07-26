# Reading kuberoutectl output

Shared reference for every skill. Covers the JSON field names, the `action_hint`
decision table, and the freshness rule. Skills link here instead of restating it.

Every listed command accepts `-o json` (global flag). Text output is for humans;
JSON is what an assistant should parse.

## Field reference

### Target (`target list`, `target inspect`)

| Field | Meaning |
|-------|---------|
| `id` | Stable, fully qualified handle. `<provider>:<scope>:<region>:<name>`. The only safe reference in scripts. |
| `alias` | Short human handle. Convenient, **not guaranteed unique across environments**. |
| `name` | The cluster's own name in the provider. Also not unique across scopes. |
| `provider_id` | `azure` / `aws` / `gcp` / `kubeconfig`. |
| `scope_id` | The administrative boundary: subscription, account, or project. **The authority for "is this prod?"** |
| `source_id` | Which discovered access source produced it. Joins to `inventory sources`. |
| `credential_id` | The identity used to reach it. Joins to `credential list`. |
| `kind` / `platform` | `aks` / `eks` / `gke` / kubeconfig context. |
| `region` | Provider region. |
| `endpoint` | Control plane address. Fingerprint for verifying you reached the right cluster. |
| `kubernetes_version` | Server version as last discovered. |
| `health` | `valid` / `expired` / `unknown` — as of the last sync, not live. |
| `action_hint` | What to do next. See table below. |
| `last_seen_at` | When this target was last confirmed by a sync. |
| `system_labels` | Provider-derived, namespaced `kuberoutectl.io/*`. Selectable. |
| `metadata` | Provider-specific extras (`project`, `location`, `status`, `account`, …). |

### Credential (`credential list`, `credential show`)

`id`, `provider_id`, `source_id`, `name`, `identity`, `health`, `action_hint`,
`last_seen_at`, `metadata`.

`identity` is the human-readable principal (user, service account, profile).

**`identity` is absent, not empty, when no session exists.** The key is omitted from
the object entirely — verified over both `-o json` and MCP `list_credentials`:

```json
{ "id": "aws:default", "provider_id": "aws", "name": "default",
  "health": "unknown", "action_hint": "manual",
  "metadata": { "profile": "default", "auth_type": "unknown", "account": "" } }
```

No `identity` key at all. Code testing `identity == ""` will not catch this — test
for absence. Note that the nested `metadata.account` *is* an empty string here, so
the two are not interchangeable signals.

Read it correctly: a missing `identity` with `health: unknown` means **no session
was ever established** for that source — not that the credential is broken.

### Provider (`inventory providers`)

`id` plus `capabilities`:

| Capability | Use it to decide |
|------------|------------------|
| `can_renew` | Whether `credential renew` is even possible. |
| `can_reauth` | Whether an interactive re-login flow exists. |
| `can_discover_scopes` | Whether `inventory scopes` will be populated. |
| `can_switch_context` | Whether `target use` can write kubeconfig natively. |
| `static_credentials` | Credentials come from a file/profile, not a live session. |
| `overlay_provider` | Provider layers over another's discovery rather than owning it. |

Check capabilities **before** offering an action. Example: the `kubeconfig`
provider reports `can_renew: false` / `can_reauth: false`, so `credential renew`
on one of its credentials can never succeed.

## The `action_hint` decision table

`action_hint` is the single most useful field for an assistant. Prefer it over
eyeballing the `HEALTH` column.

| `action_hint` | Meaning | Correct next step |
|---------------|---------|-------------------|
| `use` | Ready to select | `kuberoutectl target use <ref>` |
| `renew` | Identity expired, provider can re-authenticate | `kuberoutectl credential renew <id>` — confirm with the user first; may open a browser |
| `manual` | Provider cannot re-authenticate from here | Fix at the source (provider CLI login, profile, kubeconfig file). **Do not** run `credential renew` |

`health: unknown` is not a failure. It usually means "never observed" — most often
no provider session exists yet. Report it as *unknown*, never as *broken*.

## The freshness rule

`health`, `action_hint`, and `kubernetes_version` are **snapshots from the last
sync**, not live probes. `kuberoutectl current` prints two independent clocks:

```
Selected   7d ago
Last sync  1d ago
```

- `Selected` — how long ago the user picked this target.
- `Last sync` — how old the provider-derived facts are.

Rule: if `Last sync` is older than roughly a day, treat health as a **hypothesis**.
Re-sync before telling a user their access is broken, and say which of the two
clocks you are quoting.

## Text output samples

`kuberoutectl target list`

```
ALIAS         PLATFORM  REGION        HEALTH  PROVIDER
cluster-test  gke       europe-west3  valid   gcp
```

`kuberoutectl credential list`

```
ID                                           PROVIDER  IDENTITY                         HEALTH   ACTION
gcp:account:user@example.com                 gcp       user@example.com                 valid    use
aws:default                                  aws                                        unknown  manual
```

`kuberoutectl inventory providers`

```
PROVIDER    RENEW  REAUTH  SCOPES  SWITCH  STATIC
aws         yes    yes     yes     yes     yes
azure       yes    yes     yes     yes     no
gcp         yes    yes     yes     yes     no
kubeconfig  no     no      yes     yes     yes
```

## References

- Overview: https://ymedlop.github.io/kuberoutectl/
- Organizing (labels, selectors, visibility): https://ymedlop.github.io/kuberoutectl/organizing/
