---
name: label-and-collection-management
description: Organize targets with user labels, saved selector-driven collections, and visibility (hide/unhide).
---
<!-- Frontmatter is generic metadata for humans and index/marketplace scanning. It is NOT parsed at runtime by any specific AI client. -->

# Label and collection management

**Use this when** the user wants to organize their clusters — tag them, group them
into saved views, or hide clusters they never use so the default list stays clean.

Three tools, from lightest to heaviest:

- **Labels** — key=value tags on a target. User labels survive resyncs.
- **Collections** — saved, named views over targets, driven by a selector (and/or
  explicit static members). A collection is a live query, not a folder.
- **Visibility** — hide/unhide targets from the default `target list`.

## Commands

Read-only:

```
kuberoutectl target label list <alias|id|name>
kuberoutectl collection list
kuberoutectl collection show <name>
kuberoutectl target list --all
kuberoutectl target list --selector hidden=true
```

Mutating (safe, reversible; user labels and visibility survive resyncs):

```
kuberoutectl target label add <alias|id|name> <key>=<value>
kuberoutectl target label remove <alias|id|name> <key>
kuberoutectl collection create <name> --selector env=prod
kuberoutectl collection create <name> --selector "region in [westeurope, eu-west-1]" --description "EU prod"
kuberoutectl collection use <name>
kuberoutectl collection delete <name>
kuberoutectl target hide <alias|id|name>
kuberoutectl target hide --selector env=dev
kuberoutectl target unhide <alias|id|name>
```

## Steps

**Labeling:**

1. `kuberoutectl target label add <alias> env=prod` — add or update a tag.
2. `kuberoutectl target label list <alias>` — confirm the target's labels.

**Collections:**

1. Build a selector that matches the intended targets. Selectors accept
   `key=value` equalities (comma-joined or repeated) and `key in [a, b]` in-lists.
   Sanity-check it first with `kuberoutectl target list --selector <expr>`.
2. `kuberoutectl collection create <name> --selector <expr>` — save the view. Add
   `--static <target-id>` (repeatable) to pin explicit members, and
   `--description` for a human note.
3. `kuberoutectl collection show <name>` — verify the current members.
4. `kuberoutectl collection use <name>` — make it the current view.

**Visibility:**

- `kuberoutectl target hide <alias>` or `--selector <expr>` to drop noisy clusters
  from the default list. They remain under `target list --all` and
  `--selector hidden=true`, and `target unhide` reverses it.

## Reading the result

- `label list` — the user labels on one target (system labels show via
  `target inspect`).
- `collection show` — the collection's definition (selector + static members) and
  the targets it currently resolves to. Because it's selector-driven, membership
  updates automatically as targets and labels change.
- `target list --selector hidden=true` — exactly the hidden targets.
- `-o json` is available for structured output.

## Safety

- All the read commands are read-only.
- Label, collection, and hide/unhide operations are **safe and reversible**, and
  user labels + visibility **persist across `sync`**. Prefer `target hide` over
  deleting a target when the user just wants it out of the way — hiding is
  reversible and survives resync, whereas deleting is a cache operation (see
  [`sync-and-verify`](../sync-and-verify/SKILL.md)).
- `collection delete` removes a saved **view**, not any targets or credentials.
  Still, confirm the collection name with the user before deleting.

## Choosing the right command

- "Tag this cluster" → `target label add`.
- "Group all prod clusters" → `collection create --selector env=prod`.
- "Switch to my prod view" → `collection use`.
- "Stop showing me these dev clusters" → `target hide` (reversible).
- "Show me everything, including hidden" → `target list --all`.

## References

- Organizing guide (labels, collections, selectors, visibility):
  https://ymedlop.github.io/kuberoutectl/organizing/
- Overview: https://ymedlop.github.io/kuberoutectl/
