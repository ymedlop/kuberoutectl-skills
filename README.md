# kuberoutectl skills

Vendor-neutral **operator skills** that teach any AI assistant how to drive the
[`kuberoutectl`](https://github.com/ymedlop/kuberoutectl) CLI on behalf of an end
user — discovering Kubernetes access, organizing it, and routing `kubectl` at the
right cluster.

Each skill is a plain Markdown file describing one user intent, the real commands
that satisfy it, how to read the output, and when to stop and confirm with the
user. They contain **no product-specific runtime framing** — no assumptions about
which assistant, agent framework, or MCP client is reading them.

> These are **operator** skills (how to *use* the shipped CLI). They are not the
> *developer* skills that live inside the kuberoutectl repo under `.claude/skills/`
> (how to *build* the CLI).

## Who this is for

- AI assistants and agents that can run shell commands on a user's machine.
- MCP servers or tools that surface CLI workflows to an assistant.
- Skill catalogs / marketplaces that index reusable, tool-specific skills.

## Using the skills

The CLI must be installed first — see
[Installing kuberoutectl](https://ymedlop.github.io/kuberoutectl/installation/).

Point your assistant at this repository (clone it, vendor the folder, or load a
single `SKILL.md`). When the user's request matches a skill's **"Use this when"**,
follow that skill's steps. The skills reference the CLI's own documentation by
absolute URL rather than duplicating it, so they stay short and the docs stay the
single source of truth.

## The skills

| Skill | Use it when the user wants to… |
|-------|--------------------------------|
| [`inventory-discovery`](inventory-discovery/SKILL.md) | find out what Kubernetes access they have |
| [`target-selection`](target-selection/SKILL.md) | point `kubectl` at the right cluster |
| [`label-and-collection-management`](label-and-collection-management/SKILL.md) | organize targets with labels, collections, and visibility |
| [`credential-inspection`](credential-inspection/SKILL.md) | check which access is valid or expiring, and renew it |
| [`sync-and-verify`](sync-and-verify/SKILL.md) | refresh the local inventory without losing their own labels |
| [`release-and-status`](release-and-status/SKILL.md) | see what version they run and what they are pointed at |

## Skill format

Every `SKILL.md` follows the same shape:

```markdown
---
name: <slug>
description: <one line, for humans and index/marketplace scanning>
---
<!-- Frontmatter is generic metadata, NOT parsed at runtime by any specific client. -->

# Title

**Use this when** … one user intent.

## Commands            — the real commands, read-only vs mutating
## Steps               — the happy path first
## Reading the result  — how to interpret output (text + `-o json`)
## Safety              — what mutates; what to confirm with the user first
## References          — absolute links into the kuberoutectl docs
```

Conventions:

- **One skill, one intent.** Map to a real workflow with real commands.
- **Reference, don't duplicate.** Link to the docs; never restate them.
- **Progressive disclosure.** Happy path first; detail below.
- **Safety is explicit.** Read-only vs mutating is always stated; destructive or
  interactive actions tell the assistant to confirm with the user first.
- **Vendor-neutral.** No assistant/vendor names, no client-specific frontmatter.

## Verified against

These skills are written and verified against **kuberoutectl v1.0.0**. The
[`verify-commands`](.github/workflows/verify-commands.yml) workflow re-checks every
referenced command and flag against the **latest stable** kuberoutectl release on
each change and weekly, so drift against a newer CLI surfaces as a failing check
rather than silently. Run it locally with `scripts/verify-commands.sh` (needs
`kuberoutectl` on `PATH`).

## License

Apache-2.0, matching kuberoutectl. See [LICENSE](LICENSE).
