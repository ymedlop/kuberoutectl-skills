# Contributing

Adding or changing an operator skill. Short rules, all of them enforceable.

## The shape of a skill

One directory per skill under `skills/`, `kebab-case`, containing `SKILL.md`.
Sections in this order:

```markdown
---
name: <slug matching the directory — verify-frontmatter.py asserts this>
description: <one line; what it does and when to reach for it>
license: Apache-2.0
metadata:
  version: "1.0.0"
  tested-with:
    kuberoutectl: "<verbatim `kuberoutectl version` of the build you ran>"
---

# Title

**Use this when** … one user intent.

## Preconditions       — what must already be true
## Commands            — grouped read-only / mutating, with MCP equivalents
## Steps               — happy path, numbered
## Reading the result  — real output, then how to interpret it
## Fields              — links to patterns/, plus the joins this skill uses
## Safety              — tier per command, what to confirm first
## Common pitfalls     — at least three
## Choosing the right command
## References          — absolute links into the kuberoutectl docs
```

`Preconditions`, `Fields`, and `Common pitfalls` are required. They are where the
non-obvious knowledge lives.

## Non-negotiables

**One skill, one intent.** If the title needs "and", it is two skills.

**Depth over breadth.** This repository holds three skills, not twelve. Two earlier
ones were removed for describing tools that had never been run — and they were also
the two largest files in the repo. Before proposing a new skill, ask whether the
knowledge belongs in `patterns/` (shared, cross-cutting) or as a section of an
existing skill. A new top-level skill needs an intent none of the three covers, plus
evidence you actually ran it.

**Run every command before committing it.** Paste real output; redact identifiers
(account ids, emails, IP addresses). Never invent a sample. A fabricated column
layout is worse than no example, because it will be trusted.

**Verify the empty and error cases too, not just the populated one.** Checking the
column layout of a successful run and then *assuming* what zero results look like
is how wrong claims get in. It has already happened here: two files stated that a
non-matching selector "prints an empty list", when text output actually prints
`No targets. Run kuberoutectl sync <provider> first.` — advice that misdirects,
since the cache may be perfectly fine. Run the empty case.

**A guard must not restate a fact the docs already encode — it must read it.**
Duplicating a fact into a constant creates a second source of truth, and the guard
then validates itself instead of the documentation. `verify-mcp-tools.py` parses
the read-only column out of the inventory table for exactly this reason; an earlier
version held the same list in a Python `set` and would pass even after the table
was edited to contradict it.

**Prove a new guard fails.** Break the thing it checks, confirm a non-zero exit,
revert. A guard that has only ever passed has not been shown to check anything.
Check that your *break* landed, too — a no-op edit produces a passing guard that
looks like a tested one.

**`tested-with` is a factual claim.** It is the verbatim `kuberoutectl version`
output of the build you ran while verifying that skill — including a
`0.0.0-snapshot-<sha>`. Never a guessed release number. `verify-frontmatter.py`
checks the field is present; nothing can check it is true, which is exactly why it
must not be invented.

**MCP first, and name the gaps.** The plugin ships the MCP server, so every skill
carries an `## MCP tools` table: which tool covers each step, and where you must drop
to the CLI. Distinguish two kinds of absence — a genuine gap (`doctor`,
`setup aws-sso` have no tool) from a deliberate guardrail (`credential renew`,
`target delete`, `target clear`, `target hide`/`unhide` are withheld in **both**
modes). Never present a shell as a way around the second kind. Map:
[`patterns/mcp-tools.md`](patterns/mcp-tools.md).

**The shipped server must stay `--read-only`.** `verify-manifests.py` asserts it.
Shipping full mode would hand every installing client `use_target` and
`sync_provider` without asking.

**A new skill needs landing-page content.** `landing-page/src/lib/site-data.ts`
derives its list from `plugin.json`, and throws at build time if a listed skill has
no blurb. That is deliberate: the page cannot silently omit a skill it ships.

**Wire a new skill into the manifest.** Add it to `.claude-plugin/plugin.json`
`skills[]`. `verify-manifests.py` fails on a skill that exists on disk but no
manifest lists — otherwise it installs for nobody and nothing complains.

**Every referenced command and long flag must exist.** `scripts/verify-commands.sh`
asserts this against the latest stable release, in CI and weekly. It scans fenced
code blocks in `skills/*/SKILL.md` and `patterns/*.md`. If your
example must show a command that does not exist, do not put it in a fence.

**State the safety tier.** Every command belongs to exactly one tier in
[`patterns/safety-model.md`](patterns/safety-model.md). Say which. Never document a
mutating command without saying what it changes and whether to confirm first.

**Reference, don't duplicate.** Link to the kuberoutectl docs by absolute URL, and
to [`patterns/`](patterns/) for anything shared. When two skills would explain the
same thing, it belongs in `patterns/`.

**Cross-link both directions.** If skill A hands off to skill B, B should say
where its inputs come from.

**No mutating cloud or cluster actions.** Ever. Recommending an action is in scope;
taking one is not. Read-only tool families only: `get`, `list`, `describe`,
`inspect`, `show`, `logs`, `events`, `top`. Never `create`, `apply`, `patch`,
`delete`, `scale`, `restart`, `drain`, `rotate`, `exec`, `port-forward`.

**Make uncertainty explicit.** Say when a value is a snapshot rather than a live
fact, and name what you cannot see. Separate facts from interpretation.

## Vendor neutrality

kuberoutectl's own surface — commands, flags, MCP tool names like `list_targets` —
is product surface and belongs anywhere.

Assistant-specific and client-specific material — config file formats, client
names, framework wiring — lives in `.claude-plugin/` and [`.mcp.json`](.mcp.json),
the two artifacts that exist to be client-specific. It is never a precondition in a
`SKILL.md`.

No `SKILL.md` or pattern names an assistant, vendor, or agent framework.
Frontmatter stays generic metadata; no client-specific keys. `verify-neutrality.py`
enforces this against a denylist — `claude`, `anthropic`, `codex`, `openai`,
`chatgpt`, `gemini`, `copilot`, `cursor`, `windsurf` — checking `skills/` and
`patterns/`, and exempting `.claude-plugin/`, `README`, `CONTRIBUTING`, and
`scripts/`.

## Why this repository ships no agents

Every claim here is checked by a guard. An agent's core promises — confirm before
writing, restore the user's context, do not widen the audited scope — **cannot be
checked mechanically**, and an agent that loops over `target use` would be
simultaneously the highest-risk and least-verifiable artifact in the repository.
Agent frontmatter also carries client vocabulary (`tools: [execute, read, …]`) that
`verify-neutrality.py` cannot detect, since it greps vendor names rather than
conventions.

So orchestration lives elsewhere, where it can be exercised end to end against real
MCP servers. This repository stays the knowledge layer such an orchestrator
consumes. A pull request adding `agents/` should expect that question first.

## Tags

Closed vocabulary. Adding a tag is its own pull request.

```
identity  destination  discovery  routing  troubleshooting  status  setup
safety  interactive  read-only  mcp  multi-cluster  aws  azure  gcp
mutating:kubeconfig  mutating:local-config  destructive:opt-in
```

Any `mutating:*` or `destructive:*` tag obliges a matching Safety section.

## Writing style

- Happy path first, detail below. Progressive disclosure.
- Tell the reader **what to check and why**, not a rigid keystroke script — skills
  are reused across environments and over-specific steps rot.
- Show good and bad where a mistake is likely.
- Do not restate what the reader already knows. Spend the words on what is
  counter-intuitive: which field to trust, which command looks right and is not.
- Keep a skill to roughly one or two screens of reading. Longer means it is two
  skills, or content that belongs in `patterns/`.

## Before opening a pull request

- [ ] All seven guards pass — see below
- [ ] New skill lives under `skills/` and is listed in `.claude-plugin/plugin.json`
- [ ] `metadata.tested-with.kuberoutectl` is the build you actually ran
- [ ] Every output sample was copied from a real run, with identifiers redacted
- [ ] The **empty** and error cases were run, not assumed
- [ ] Safety tier stated for every command
- [ ] `Preconditions`, `Fields`, `Common pitfalls` present; three or more pitfalls
- [ ] [`INDEX.md`](INDEX.md) updated: intent table, tag table, symptom routing
- [ ] Tags come from the closed vocabulary above
- [ ] Cross-links added in both directions, and sibling links use `../<skill>/`
- [ ] No mutating cloud or cluster action anywhere in the skill
- [ ] No assistant or vendor names in `skills/` or `patterns/`
- [ ] Any new guard was proven to fail, and the break was confirmed to have landed

## Running the checks locally

```bash
# landing page (needs node 22)
cd landing-page && npm ci && npm run build

# need kuberoutectl on PATH
scripts/verify-commands.sh            # CLI commands + long flags exist  (bash 4+)
python3 scripts/verify-mcp-tools.py   # documented MCP tools match the server

# no CLI needed
python3 scripts/verify-links.py       # links resolve, sibling links canonical
python3 scripts/verify-frontmatter.py # required fields, name == directory
python3 scripts/verify-manifests.py   # manifests match the filesystem
python3 scripts/verify-neutrality.py  # no vendor names in neutral content
python3 scripts/verify-copies.py      # per-skill pattern copies are identical
```

`verify-commands.sh` needs bash 4 or newer — macOS ships bash 3.2, so either
install a newer bash or rely on CI. CI runs the CLI-dependent pair against the
latest stable kuberoutectl release, and the other four in a separate job so a
release-download outage cannot mask a broken link or an unwired manifest.

What each guard catches:

| Guard | Catches |
|-------|---------|
| `verify-commands.sh` | a renamed or removed CLI command, or a flag that no longer exists |
| `verify-mcp-tools.py` | a new, renamed, or removed MCP tool; a doc claiming a write tool is safe under `--read-only` |
| `verify-links.py` | a cross-link broken by a rename; a sibling link written `../../skills/…` instead of `../…` |
| `verify-frontmatter.py` | a missing required field; a `name` that drifted from its directory |
| `verify-manifests.py` | a skill on disk that no manifest lists; a dead manifest path; mismatched versions; a shipped MCP server missing `--read-only` |
| `verify-neutrality.py` | an assistant or vendor name in a skill or pattern |
| `verify-copies.py` | a per-skill pattern copy that has drifted from its canon |

Zero third-party dependencies by design: frontmatter is hand-parsed, manifests use
`json` from stdlib, and `content-manifest.yaml` gets a line scan rather than a YAML
parse. CI needs no `pip install`.
