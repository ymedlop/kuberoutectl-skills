import { readFileSync, readdirSync } from "node:fs";
import { fileURLToPath } from "node:url";

/**
 * Site content, derived from the repository rather than hand-maintained.
 *
 * The skill list, version, and read-only guarantee come from the manifests at build
 * time, so this page cannot drift from what the plugin actually installs. Same
 * principle as the guards in scripts/: read the source of truth, never restate it.
 */
const repoRoot = new URL("../../../", import.meta.url);
const read = (rel: string) =>
  JSON.parse(readFileSync(fileURLToPath(new URL(rel, repoRoot)), "utf8"));

const plugin = read(".claude-plugin/plugin.json");
const marketplace = read(".claude-plugin/marketplace.json");
const mcp = read(".mcp.json");

const mcpServerName = Object.keys(mcp.mcpServers)[0];
const mcpArgs: string[] = mcp.mcpServers[mcpServerName].args ?? [];

export const site = {
  name: "kuberoutectl skills",
  tagline:
    "Operator skills that teach any AI assistant to discover, verify, and route Kubernetes access across Azure, AWS, GCP, and kubeconfig.",
  repo: plugin.repository as string,
  docs: plugin.homepage as string,
  version: marketplace.metadata.version as string,
  license: plugin.license as string,
  readOnlyServer: mcpArgs.includes("--read-only"),
  verifiedAgainst: "kuberoutectl v1.1.0",
};

const blurbs: Record<string, { title: string; body: string }> = {
  "inventory-discovery": {
    title: "Inventory discovery",
    body: "Find what access you have. Prerequisites, provider setup, multi-account AWS, sync — and how to tell an empty cache from a permissions boundary.",
  },
  "target-selection": {
    title: "Target selection",
    body: "Point kubectl at the right cluster, and prove it is the right one first. Aliases are not unique; the scope is the authority.",
  },
  "access-triage": {
    title: "Access triage",
    body: "Why access is not working. Separates a missing prerequisite, an expired identity, a stale cache, and a cluster that is genuinely gone.",
  },
};

export const skills = (plugin.skills as string[]).map((path) => {
  const slug = path.replace(/^\.\/skills\//, "").replace(/\/$/, "");
  const blurb = blurbs[slug];
  if (!blurb) throw new Error(`site-data: no blurb for skill "${slug}" — add one`);
  return { slug, ...blurb, href: `${site.repo}/blob/main/skills/${slug}/SKILL.md` };
});

/**
 * Derived from scripts/ rather than listed by hand — the first version of this file
 * hard-coded six entries and silently went stale the moment a seventh guard landed,
 * which is the exact failure the guards themselves exist to prevent.
 */
const guardCatches: Record<string, string> = {
  "verify-commands.sh": "a renamed or removed CLI command, or a flag that no longer exists",
  "verify-mcp-tools.py": "a new or removed MCP tool, or a doc claiming a write tool is read-only-safe",
  "verify-links.py": "a cross-link broken by a rename, or written the non-canonical way",
  "verify-frontmatter.py": "a missing required field, or a name that drifted from its directory",
  "verify-manifests.py": "a skill no manifest lists, a dead path, or a shipped server missing --read-only",
  "verify-neutrality.py": "an assistant or vendor name leaking into a skill or pattern",
  "verify-copies.py": "a per-skill pattern copy that has drifted from its canon in patterns/",
};

export const guards: readonly (readonly [string, string])[] = readdirSync(
  fileURLToPath(new URL("scripts", repoRoot)),
)
  .filter((f) => /^verify-.+\.(py|sh)$/.test(f))
  .sort()
  .map((name) => {
    const catches = guardCatches[name];
    if (!catches) throw new Error(`site-data: no description for guard "${name}" — add one`);
    return [name, catches] as const;
  });

export const tiers: readonly (readonly [string, string, string, string])[] = [
  ["1", "read-only", "Nothing changes", "doctor · target list · target inspect · credential list · current"],
  ["2", "local cache", "Refreshes the cache; your labels, collections and visibility survive", "sync <provider>"],
  ["3", "kubeconfig", "Rewrites ~/.kube/config and moves the active context", "target use"],
  ["4", "destructive", "Confirm first, always", "target delete · target clear · credential renew"],
];
