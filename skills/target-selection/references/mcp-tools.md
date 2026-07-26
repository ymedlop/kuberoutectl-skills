# MCP tools

`kuberoutectl mcp` serves MCP over **stdio**. This plugin ships that server in
[`.mcp.json`](https://github.com/ymedlop/kuberoutectl-skills/blob/main/.mcp.json), so installing the plugin gives you the tools and the
skills together — no separate setup.

Skills prefer MCP and fall back to the CLI. This file is the reference behind that
rule: the tool inventory, what `--read-only` guarantees, and — most importantly —
**what the MCP surface does not cover**.

## The routing rule

1. If a tool exists for the task, call the tool.
2. If no tool exists, use the CLI command, and say why you dropped to a shell.
3. Never shell out to reach something the MCP deliberately withholds — that is a
   safety boundary, not a coverage gap. See "Withheld on purpose" below.

## Tool inventory

Twelve tools in full mode. Nine under `--read-only`, which is what this plugin ships.

| Tool | Arguments | Tier | In `--read-only` |
|------|-----------|------|------------------|
| `list_targets` | `provider`, `selector`, `include_hidden` | read | yes |
| `get_target` | `ref` *(required)* | read | yes |
| `list_credentials` | `provider` | read | yes |
| `list_providers` | — | read | yes |
| `list_scopes` | — | read | yes |
| `list_sources` | — | read | yes |
| `list_collections` | — | read | yes |
| `get_collection` | `name` *(required)* | read | yes |
| `get_status` | — | read | yes |
| `sync_provider` | `provider` *(required)* | cache write | **no** |
| `use_target` | `ref` *(required)*, `activate` | kubeconfig write | **no** |
| `create_or_update_collection` | `name` *(required)*, `description`, `selector`, `static_ids` | cache write | **no** |

`provider` accepts `azure`, `aws`, `gcp`, and `kubeconfig`. The CLI's
`target list --help` still advertises only `(azure|aws)` — that text is stale, and
the tool schema is the more accurate source. `selector` takes the same grammar as
`--selector`, bare and namespaced keys both: [`selectors.md`](selectors.md).

## Coverage map

What the CLI can do, and whether a tool covers it.

| CLI capability | MCP tool | Notes |
|----------------|----------|-------|
| `target list` | `list_targets` | `include_hidden` is the `--all` equivalent |
| `target inspect` | `get_target` | |
| `current` | `get_status` | richest single call — selection + `synced_at` + full target |
| `credential list` | `list_credentials` | |
| `inventory providers` / `sources` / `scopes` | `list_providers` / `list_sources` / `list_scopes` | |
| `collection list` / `show` | `list_collections` / `get_collection` | |
| `sync <provider>` | `sync_provider` | full mode only |
| `target use` | `use_target` + `activate: true` | full mode only |
| `target use --no-kubeconfig` | `use_target`, `activate` unset | full mode only |
| `collection create` | `create_or_update_collection` | full mode only |
| `version` | *partial* | the MCP `initialize` handshake returns `serverInfo.version` with the same build string |
| `doctor` | **none** | prerequisite checks are CLI-only |
| `setup aws-sso` | **none** | writes `~/.aws/config`; CLI-only |
| `credential show` | **none** | `list_credentials` returns the same fields for every credential — filter client-side |
| `collection use` | **none** | you can read collections over MCP but not make one current |
| `target label add` / `remove` / `list` | **none** | `get_target` returns `system_labels`; whether it also returns *user* labels is **untested** — no user label existed on the verification target |

## Withheld on purpose

These have no tool in **either** mode, and that is the design, not a gap:

```
target delete      target clear      credential renew
target hide        target unhide
```

Every destructive or interactive action is absent. The server's own description says
it: *"No secrets and no destructive actions are exposed."* If a user needs one of
these, route them to the CLI skill and tell them why the tool does not exist —
do not present the shell as a workaround for a guardrail.

`--read-only` additionally withholds `sync_provider`, `use_target`, and
`create_or_update_collection`. That is **structural**: the tools are not registered,
so a client cannot call them by name.

## Reading tool results

Wrapper keys are named for what they return, singular or plural: `list_targets` →
`targets`, `get_target` → `target`, `list_credentials` → `credentials`,
`list_providers` → `providers`, `get_status` → `status`. The objects inside are the
same shapes the CLI's `-o json` returns, so [`reading-output.md`](reading-output.md)
applies unchanged.

Raw protocol clients get the payload twice — a text block containing JSON, and a
`structuredContent` object. Read `structuredContent`; decoding the text block is
double work. Many clients unwrap this for you.

**Empty is a payload; not-found is an error.** Verified:

```
list_targets(selector: "hidden=true")  →  {"targets":[]}
get_target(ref: "no-such-cluster")     →  error: no target matches "no-such-cluster"
```

A list tool answers "nothing matched" with an empty array. `get_target` raises a tool
error, so handle the error path rather than checking for an empty object.

**The list tools never editorialise.** The CLI in text mode answers every
zero-result case with `No targets. Run kuberoutectl sync <provider> first.` —
misleading when the cache is fine and only the filter excluded everything. MCP
returns `{"targets":[]}` and nothing else. This is the main reason to prefer the MCP
path: it does not hand you a wrong next step. To tell "no match" from "empty cache",
call again without the filter, or check `get_status` → `synced_at`.

`get_status` in full:

```json
{
  "status": {
    "selection": { "target_id": "gcp:project-…:europe-west3:cluster-test",
                   "updated_at": "2026-07-18T16:01:20Z" },
    "synced_at": "2026-07-24T21:03:13Z",
    "target": { "health": "valid", "action_hint": "use", "…": "…" }
  }
}
```

`selection.updated_at` and `synced_at` are the two independent clocks the CLI prints
as `Selected` and `Last sync`. Quote which one you mean.

## Running the server yourself

Only needed if you are not installing the plugin:

```
kuberoutectl mcp --read-only
kuberoutectl mcp
```

No port, no HTTP listener, no daemon — the client owns the process lifetime. Any
client that can launch a stdio MCP server takes a `command` plus `args`; the shipped
[`.mcp.json`](https://github.com/ymedlop/kuberoutectl-skills/blob/main/.mcp.json) is the reference shape. Use an absolute path
(`/usr/local/bin/kuberoutectl`) if the client does not inherit your shell `PATH`.

### The environment the server actually gets

kuberoutectl shells out to the provider CLIs (`az`, `aws`, `gcloud`, `kubectl`) and
reads their credential state. The spawned server inherits the **client's**
environment, which is often not your login shell's:

- `PATH` must include the provider CLIs, or `sync_provider` fails while the same
  command works fine in your terminal.
- Provider auth state comes from the usual locations (`~/.aws/config`, `~/.azure`,
  `~/.config/gcloud`, `~/.kube/config`) — the client must run as the user who
  logged in.
- No kuberoutectl-specific environment variables or secrets are required. **If a
  client config asks you for an API key or token, it is not talking to
  kuberoutectl.**

### Symptoms

| Symptom | Cause |
|---------|-------|
| `server is closing: EOF` | stdin closed. Not an error in itself — piping a fixed string closes stdin before the server can answer. |
| Tool list is 9 long | You are in `--read-only`. Expected. |
| Tools return empty lists | Cache never synced. Check `get_status` → `synced_at`. |
| `sync_provider` fails, CLI works fine | Client environment lacks `PATH` to the provider CLI. |
| Client cannot find `kuberoutectl` | Use an absolute path in `command`. |

## References

- Overview: https://ymedlop.github.io/kuberoutectl/
- Safety tiers: [`safety-model.md`](safety-model.md)
