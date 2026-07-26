# CLAUDE.md

## Purpose

This repository is a **kuberoutectl skills library**: reusable patterns and playbooks
for using kuberoutectl — the CLI and its MCP server — in multi-cluster,
multi-provider Kubernetes workflows.

**Scope is one tool.** kuberoutectl is the only MCP server this repository documents
or assumes. Skills may hand off to `kubectl` at the point where kuberoutectl's job
ends, but nothing here depends on a Kubernetes MCP or a cloud MCP.

The goal is to help SREs and platform engineers:
- understand how to use kuberoutectl effectively,
- adopt safe, repeatable patterns for identity and destination brokering,
- prefer the kuberoutectl MCP tools over shelling out, and know where no tool exists,
- troubleshoot common access problems in multi-cluster environments.

## Core principles

When working in this repository, you must:

- Treat all operations as **read-only** by default.
- Prioritize **clarity, reusability, and safety** over cleverness.
- Keep examples **realistic but generic** enough to be adapted to different environments.
- Focus on **patterns**, not just one-off commands.
- Make **uncertainty explicit** when guidance depends on environment specifics.

## Scope of skills

Skills in this repository should focus on patterns such as:

- Discovering what access exists: prerequisites, provider setup, sync, and telling an
  empty cache apart from a permissions boundary.
- Validating that a target reference corresponds to the cluster the user actually
  means, before anything acts on it.
- Diagnosing identity or credential problems for a given cluster or provider.

Currently **out of scope**, and deliberately so:

- Auditing permissions across a fleet, and correlating cluster symptoms with cloud
  infrastructure evidence. Both existed as skills and were removed: they described
  `kubectl auth can-i --as` runs and cloud MCP queries that had never been executed,
  in a repository whose whole claim is that everything in it was. They come back with
  evidence, not with intent.
- Labels, collections, and visibility. The commands exist; the selector grammar is
  documented in `patterns/selectors.md`; there is no dedicated skill yet.

Skills should **not**:
- propose mutating actions on clusters or cloud resources,
- rely on environment-specific secrets or credentials,
- assume a single-cluster or single-provider setup unless explicitly stated,
- describe a tool or command the author has not run.

## MCP usage rules

**One server: kuberoutectl.** The plugin ships it in `.mcp.json`, running
`kuberoutectl mcp --read-only`.

The tool surface is a **known, closed set** — twelve tools, nine under
`--read-only` — so there is no need to guess from name prefixes. The full inventory,
the coverage map, and what has no tool at all live in `patterns/mcp-tools.md`, and
`scripts/verify-mcp-tools.py` asserts that file against a live server.

Read the tier, not the tool name:

| Tier | Over MCP | Examples |
|------|----------|----------|
| 1 — read-only | the nine read tools | `list_targets`, `get_target`, `get_status`, `list_credentials` |
| 2 — local cache | full mode only | `sync_provider` |
| 3 — kubeconfig | full mode only | `use_target` with `activate: true` |
| 4 — destructive | **never exposed** | `target delete`, `target clear`, `credential renew` |

Two consequences worth stating plainly:

- **`sync_provider` is legitimate.** It refreshes the local cache and preserves user
  labels, collections, and visibility. Do not reject it for containing the word
  "sync" — judge by tier, which is why the prefix heuristics that used to be here
  were wrong.
- **What the MCP withholds is a guardrail, not a coverage gap.** Every destructive or
  interactive action is absent in *both* modes. Never reach for a shell to get around
  that. `doctor` and `setup aws-sso` *are* genuine gaps, and skills say so.

Tier definitions: `patterns/safety-model.md`.

## Skill structure

Each skill should follow a consistent structure:

- **Name**: short, descriptive title.
- **Purpose**: 1–2 sentences explaining what the skill achieves.
- **When to use**: typical scenarios and prerequisites.
- **MCP tools**: a table mapping each step to its tool, and naming the steps where
  the CLI is the only path.
- **Pattern**: step-by-step usage pattern.
- **Examples**: concrete commands, with real captured output.
- **Expected output**: what to expect and how to interpret it.
- **Common pitfalls**: mistakes to avoid and how to recover.
- **Safety notes**: explicit read-only guarantees and scope boundaries.

Keep skills concise (ideally 1–2 pages) and focused on a single pattern.

## Evidence and examples

When writing or improving skills:

- Prefer:
  - exact identifiers,
  - timestamps where relevant,
  - provider-specific evidence,
  - explicit visibility gaps.

- Do not present:
  - guesses as facts,
  - weak hypotheses as conclusions,
  - environment-specific assumptions as universal rules.

Separate:
- facts,
- interpretation,
- uncertainty,
- recommended next steps.

## Editing behavior

When editing repository files:

- Preserve existing intent and structure unless there is a clear improvement.
- Avoid unnecessary reformatting or unrelated cleanup.
- Keep changes easy to review.
- Favor additive changes (new sections, new examples) unless replacement is clearly better.
- Ensure new or updated skills align with the core principles and scope defined in this file.

## Documentation quality

High-quality documentation in this repo should be:

- **Actionable**: a reader should be able to follow the skill end-to-end.
- **Reusable**: patterns should apply across environments with minor adaptation.
- **Safe**: no skill should encourage or imply mutating actions.
- **Discoverable**: clear names, tags, and cross-references between related skills.

When proposing new skills or improvements:

- Aim for clarity over completeness.
- Use headings and bullet points for easy scanning.
- Include at least one realistic example per skill.
- Call out any provider-specific or environment-specific assumptions explicitly.

## Success criteria

A task in this repository is complete when:

- the skill or documentation change is clear, actionable, and aligned with this file,
- examples are realistic and safe,
- uncertainty and assumptions are made explicit,
- no mutating actions are proposed,
- the change improves reusability or discoverability of patterns.
