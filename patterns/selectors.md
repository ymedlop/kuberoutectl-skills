# Selectors and label keys

Selectors filter `target list` and define collection membership. Same grammar in
both places, and in the MCP `list_targets` / `create_or_update_collection` tools.

## Grammar

Two clause forms:

```
key=value                 equality
key in [a, b]             in-list
```

Clauses combine by comma-joining inside one `--selector`, or by repeating the
flag. Both mean AND.

```
kuberoutectl target list --selector env=prod
kuberoutectl target list --selector env=prod,team=platform
kuberoutectl target list --selector env=prod --selector team=platform
kuberoutectl target list --selector "region in [westeurope, eu-west-1]"
```

Quote any clause containing spaces or brackets.

## Which keys exist

Two namespaces, both selectable.

### System labels — provider-derived, refreshed every sync

Stored namespaced under `kuberoutectl.io/`. You did not set them and cannot edit
them.

| Key | Bare shorthand | Example value |
|-----|----------------|---------------|
| `kuberoutectl.io/provider` | `provider` | `gcp` |
| `kuberoutectl.io/platform` | `platform` | `gke` |
| `kuberoutectl.io/region` | `region` | `europe-west3` |
| `kuberoutectl.io/health` | `health` | `valid` |
| `kuberoutectl.io/source` | `source` | `gcp:source` |

**Both forms select.** Verified: each of these returns the same target.

```
kuberoutectl target list --selector kuberoutectl.io/region=europe-west3
kuberoutectl target list --selector region=europe-west3
kuberoutectl target list --selector "region in [europe-west3, eu-west-1]"
```

The CLI's own `--help` uses the bare form, so expect to meet both in the wild. A
selector on an unknown key matches nothing rather than erroring — `nosuch=x`
returns zero targets — so an empty result never distinguishes "no match" from
"typo'd key".

The bare shorthand shares a namespace with your own labels. If you set a user label
whose key collides with a system one (`region`, `health`, `provider`, `platform`,
`source`), which value a bare selector matches is not documented here because it
has not been tested — use the `kuberoutectl.io/` form when you need certainty.

See the exact set for a target with `kuberoutectl target inspect <ref>` — the
`system-label` lines — or the `system_labels` object in `-o json`.

### User labels — yours, survive resync

Bare keys, no namespace. Set with `target label add`. Convention only; no schema
is enforced.

```
kuberoutectl target label add <alias> env=prod
kuberoutectl target list --selector env=prod
```

### The `hidden` pseudo-key

Visibility is selectable but is not a normal label:

```
kuberoutectl target list --selector hidden=true    # only hidden targets
kuberoutectl target list --all                     # visible + hidden
```

Default `target list` omits hidden targets entirely.

## Always dry-run a selector before saving it

A collection is a **live query**, not a folder. Membership changes silently as
targets and labels change. Check what the expression matches *today* before
freezing it into a collection:

```
kuberoutectl target list --selector env=prod
kuberoutectl collection create prod --selector env=prod
kuberoutectl collection show prod
```

And re-check with `collection show` before acting on a collection later — the last
sync may have moved members in or out.

## Pitfalls

- **Selectors match labels only.** There is no selector for `endpoint`,
  `kubernetes_version`, or `last_seen_at`. Filter those client-side from
  `-o json`.
- **`--provider` is a separate flag**, not a selector clause. Equivalent to
  `--selector kuberoutectl.io/provider=<id>`.
- **A non-matching selector prints a misleading message — but only in text mode.**
  Zero results look identical for every cause: an unsynced cache, a typo'd key, a
  filter that simply matches nothing. Verified, all three transports:

  | Transport | Zero-result output |
  |-----------|--------------------|
  | CLI, text | `No targets. Run `kuberoutectl sync <provider>` first.` — exit 0 |
  | CLI, `-o json` | `[]` |
  | MCP `list_targets` | `{"targets":[]}` |

  The text message appears even when targets exist and only the filter excluded
  them. **Do not relay the sync advice** without checking, or you send the user to
  re-sync a cache that is fine. Use `-o json` or the MCP tool — neither editorialises
  — then compare against an unfiltered call to tell "no match" from "empty cache".
  Verify the key exists with `target inspect` before concluding the fleet is empty.
- **Selecting on `kuberoutectl.io/health`** freezes a snapshot value into a
  collection definition. Membership then flips on every sync. Usually not what
  the user wants.

## References

- Organizing guide: https://ymedlop.github.io/kuberoutectl/organizing/
