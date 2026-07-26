# kuberoutectl skills

Vendor-neutral **operator skills** that teach any AI assistant how to drive
[`kuberoutectl`](https://github.com/ymedlop/kuberoutectl) on behalf of an end user
— discovering Kubernetes access, verifying it, organizing it, and routing
`kubectl` at the right cluster across providers.

Each skill is a plain Markdown file describing one user intent, the real commands
that satisfy it, real output and how to read it, and when to stop and confirm with
the user. They contain **no product-specific runtime framing** — no assumptions
about which assistant, agent framework, or MCP client is reading them.

> These are **operator** skills (how to *use* the shipped CLI). They are not the
> *developer* skills that live inside the kuberoutectl repo under `.claude/skills/`
> (how to *build* the CLI).

## What kuberoutectl is

An identity and destination broker for Kubernetes. It talks to each provider's own
CLI (Azure, AWS, GCP) or reads local kubeconfig files, records what it finds in a
local cache, and gives you two things a plain `kubectl` cannot:

- **Destinations** — every reachable cluster as a selectable *target*, with a
  stable id encoding provider, scope, and region.
- **Identities** — which credential reaches which cluster, and whether it is still
  good.

It stores no secrets. Authentication is always delegated to the provider CLI.

## Who this is for

- SREs and platform engineers working across several clusters and clouds.
- AI assistants and agents that can run shell commands on a user's machine.
- MCP clients that want kuberoutectl as a tool surface.
- Skill catalogs / marketplaces indexing reusable, tool-specific skills.

## Layout

```
skills/<name>/SKILL.md     3 operator skills, one intent each
patterns/*.md              shared references, linked not duplicated
.mcp.json                  the MCP server this plugin ships, read-only
.claude-plugin/            plugin + marketplace manifests
content-manifest.yaml      the layout contract, for any packager
landing-page/              Astro site, derived from the manifests at build time
scripts/*                  seven drift guards
```

## Three ways to consume this

**Install as a plugin.** Skills **and** the MCP server, in two commands:

```
/plugin marketplace add ymedlop/kuberoutectl-skills
/plugin install kuberoutectl-skills
```

The plugin declares [`.mcp.json`](.mcp.json), so installing also registers
`kuberoutectl mcp --read-only`. The skills can therefore *assume* the tools exist and
prefer them over shelling out.

**Shell-capable assistant, no install.** Point it at this repository — clone it,
vendor the folder, or load a single `SKILL.md`. When the user's request matches a
skill's **"Use this when"**, follow that skill.

**MCP client, without the plugin.** Run the server directly:

```bash
kuberoutectl mcp --read-only     # 9 read tools
kuberoutectl mcp                 # + sync, routing, collections
```

Tool inventory, the coverage map, what `--read-only` guarantees, and how to wire it
into any stdio client: [`patterns/mcp-tools.md`](patterns/mcp-tools.md).

The CLI must be installed either way — see
[Installing kuberoutectl](https://ymedlop.github.io/kuberoutectl/installation/).

## The skills

Three, on purpose. Every command, flag, MCP tool, and output sample below has been
run against a real CLI and a real cluster, and a guard re-checks it. Breadth is easy
to add and hard to keep true.

Full tagged index, routing by symptom, and what is deliberately **not** covered:
**[INDEX.md](INDEX.md)**.

| Skill | Use it when the user wants to… |
|-------|--------------------------------|
| [`inventory-discovery`](skills/inventory-discovery/SKILL.md) | find out what access they have, set up a provider, or refresh a stale list |
| [`target-selection`](skills/target-selection/SKILL.md) | point `kubectl` at the right cluster, and be sure it *is* the right one |
| [`access-triage`](skills/access-triage/SKILL.md) | find out why access is not working, check credential health, or get baseline status |

## Shared patterns

Anything two or more skills would repeat lives in [`patterns/`](patterns/) and is
linked, not duplicated:

| Pattern | Contents |
|---------|----------|
| [`reading-output`](patterns/reading-output.md) | JSON field reference, the `action_hint` decision table, the freshness rule |
| [`reference-resolution`](patterns/reference-resolution.md) | alias vs id vs name, and when an alias is unsafe |
| [`safety-model`](patterns/safety-model.md) | four safety tiers, per command and per MCP tool |
| [`selectors`](patterns/selectors.md) | selector grammar, bare vs namespaced keys, the misleading empty-result message |
| [`mcp-tools`](patterns/mcp-tools.md) | tool inventory, the routing rule, and **what the MCP surface does not cover** |

## MCP first

Skills prefer MCP tools and fall back to the CLI only where no tool exists — and
they say which. That is not a stylistic choice: the CLI in text mode answers every
zero-result query with `No targets. Run kuberoutectl sync <provider> first.`, which
misleads when the cache is fine. The MCP tools return `{"targets":[]}` and no advice.

What has **no** tool in either mode is equally deliberate:

```
target delete   target clear   credential renew   target hide   target unhide
```

Every destructive or interactive action is absent from the MCP surface. That is a
guardrail, not a coverage gap — do not present a shell as a way around it. `doctor`
and `setup aws-sso` *are* genuine gaps, and the skills name them as such.

Full coverage map: [`patterns/mcp-tools.md`](patterns/mcp-tools.md).

## Safety model

Four tiers. Every command and MCP tool sits in exactly one; skills state which.
Full definition in [`patterns/safety-model.md`](patterns/safety-model.md).

| Tier | Effect | Examples |
|------|--------|----------|
| 1 — read-only | Nothing changes | `doctor`, `target list`, `target inspect`, `credential list`, `current`, all 9 read MCP tools |
| 2 — local cache, idempotent | Refreshes the cache; user labels, collections, and visibility survive | `sync <provider>`, labels, collections, `hide` / `unhide` |
| 3 — changes what `kubectl` talks to | Rewrites `~/.kube/config`, moves the active context | `target use`, `use_target` with `activate: true` |
| 4 — destructive or interactive | Confirm first, always | `target delete`, `target clear`, `credential renew` |

Two properties worth knowing up front:

- **`kuberoutectl mcp` exposes no Tier 4 action in either mode** — no delete, no
  clear, no renew, no secret material.
- **`--read-only` is structural**, not advisory: the three write tools are not
  registered, so a client cannot call them.

## Skill format

```markdown
---
name: <slug — must match the directory name>
description: <one line, for humans and index/marketplace scanning>
license: Apache-2.0
metadata:
  version: "1.0.0"           # this skill's own version
  tested-with:
    kuberoutectl: "<the build the author actually ran>"
---

# Title

**Use this when** … one user intent.

## Preconditions       — what must already be true
## Commands            — read-only vs mutating, with MCP equivalents
## Steps               — the happy path first
## Reading the result  — real output, then interpretation
## Fields              — links to patterns/, plus the joins this skill uses
## Safety              — tier per command; what to confirm first
## Common pitfalls     — at least three
## Choosing the right command
## References          — absolute links into the kuberoutectl docs
```

Conventions:

- **One skill, one intent.** Map to a real workflow with real commands.
- **Reference, don't duplicate.** Link to the docs and to `patterns/`.
- **Real output only.** Every sample is copied from a live run, identifiers
  redacted. Nothing is invented.
- **Progressive disclosure.** Happy path first; detail below.
- **Safety is explicit.** Tier stated per command; destructive or interactive
  actions tell the assistant to confirm with the user first.
- **Vendor-neutral.** No assistant/vendor names outside `.claude-plugin/` and
  `.mcp.json`, no client-specific frontmatter. Enforced by `verify-neutrality.py`,
  not by convention.
- **Skills, not agents.** Everything here is checked by a guard. An agent's
  promises — confirm before writing, restore context, hold scope — cannot be
  checked mechanically, so orchestration lives where it can be exercised end to end
  against real MCP servers. This is the knowledge layer such an orchestrator
  consumes.
- **`tested-with` is a fact, not a formality.** It records the `kuberoutectl
  version` output of the build the author actually ran — a
  `0.0.0-snapshot-<sha>` if that is what it was. Never a guessed release number.

See [CONTRIBUTING.md](CONTRIBUTING.md) to add or change a skill.

## Releasing

Versions are this repository's own, not the CLI's. Bumping `metadata.version` in
`.claude-plugin/marketplace.json` on `main` cuts a release — but only after all six
guards pass against the latest stable kuberoutectl, and only if
[`CHANGELOG.md`](CHANGELOG.md) has a matching section. A documentation release that
fails its own drift checks would ship claims already known to be false.

The [landing page](landing-page/) deploys to GitHub Pages on the same principle: its
skill list, counts and version are read from the manifests at build time, so the page
cannot drift from what the plugin installs. Adding a skill to `plugin.json` without
giving the page content for it **fails the build**.

## Verified against

There is no hand-maintained "verified against version X" claim here, because such
a claim goes stale silently. What holds instead is mechanical: the
[`verify-commands`](.github/workflows/verify-commands.yml) workflow runs seven
guards on every change and weekly — two of them against whatever the **latest
stable** kuberoutectl release is. A green check means every command, flag, and MCP
tool named in this repository exists in that release. A red check names the drift.

Whichever release CI last ran against is recorded in that run's log — it prints
`kuberoutectl version` before the guards. That log, not a line in this README, is
the authority.

| Guard | Needs the CLI | Catches |
|-------|:---:|---------|
| [`verify-commands.sh`](scripts/verify-commands.sh) | yes | a renamed or removed command, or a flag that no longer exists |
| [`verify-mcp-tools.py`](scripts/verify-mcp-tools.py) | yes | a new, renamed, or removed MCP tool; a doc claiming a write tool is safe under `--read-only` |
| [`verify-links.py`](scripts/verify-links.py) | no | a cross-link broken by a rename; a sibling link written the non-canonical long way |
| [`verify-frontmatter.py`](scripts/verify-frontmatter.py) | no | a missing required field; a `name` that drifted from its directory |
| [`verify-manifests.py`](scripts/verify-manifests.py) | no | a skill on disk that no manifest lists; a dead path; mismatched versions |
| [`verify-neutrality.py`](scripts/verify-neutrality.py) | no | an assistant or vendor name leaking into a skill or pattern |
| [`verify-copies.py`](scripts/verify-copies.py) | no | a per-skill pattern copy that has drifted from its canon in `patterns/` |

The five that need no CLI run as a separate job, so a release-download outage
cannot mask a broken link or an unwired manifest.

Run them locally with `kuberoutectl` on `PATH`; `verify-commands.sh` also needs
bash 4+. Local runs verify against **your** installed build, which may be newer or
older than CI's.

Two of these guard promises this README makes rather than the CLI:
`verify-neutrality.py` enforces the vendor-neutrality claim above, and
`verify-manifests.py` enforces that what is installed matches what is here. A
promise checked only by review erodes one pull request at a time.

`kuberoutectl version` prints two shapes: `1.0.0` for a release (no leading `v` —
tag `v1.0.0` becomes `1.0.0`) and `0.0.0-snapshot-<sha>` for a development build.
A snapshot is not an outdated release. Reading the guards as proof of a *specific*
version is a mistake — they prove agreement with the build they ran against, and
nothing about any other build.

## License

Apache-2.0, matching kuberoutectl. See [LICENSE](LICENSE).
