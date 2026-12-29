import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ArrowUpRight,
  BookOpen,
  Boxes,
  Check,
  Copy,
  Database,
  FileCode2,
  FolderGit2,
  Radio,
  RefreshCw,
  ShieldCheck,
  Terminal,
} from "lucide-react";
import { api } from "../api/client";
import type { ResourcesHubEnvCheck, ResourcesHubResponse } from "../types/mvp";

interface ResourcesHubPanelProps {
  refreshNonce: number;
  searchQuery: string;
  onOpenArtifact: (path: string) => void;
}

type HubSection =
  | "all"
  | "resources"
  | "capabilities"
  | "descriptors"
  | "manifests"
  | "docs"
  | "galileo"
  | "bridges";

async function copyText(text: string): Promise<boolean> {
  if (navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // Fallback below
    }
  }
  const ta = document.createElement("textarea");
  ta.value = text;
  ta.readOnly = true;
  ta.style.position = "fixed";
  ta.style.opacity = "0";
  document.body.appendChild(ta);
  try {
    ta.select();
    return document.execCommand("copy");
  } catch {
    return false;
  } finally {
    document.body.removeChild(ta);
  }
}

function EnvBadges({ checks }: { checks: ResourcesHubEnvCheck[] }) {
  return (
    <div className="flex flex-wrap gap-1.5">
      {checks.map((check) => (
        <span
          key={check.name}
          className={`inline-flex items-center gap-1 px-2 py-0.5 rounded border text-[10px] font-mono ${
            check.env_present
              ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-300"
              : "border-st-border bg-st-surface text-st-muted-fg"
          }`}
        >
          <span>{check.env_present ? "●" : "○"}</span>
          <span>{check.name}</span>
        </span>
      ))}
    </div>
  );
}

export function ResourcesHubPanel({
  refreshNonce,
  searchQuery,
  onOpenArtifact,
}: ResourcesHubPanelProps) {
  const [data, setData] = useState<ResourcesHubResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [probing, setProbing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [section, setSection] = useState<HubSection>("all");
  const [copiedKey, setCopiedKey] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.getResourcesHub(false);
      setData(res);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }, []);

  const runLiveProbes = useCallback(async () => {
    setProbing(true);
    try {
      const probeRes = await api.getResourcesHubProbes();
      setData((prev) =>
        prev
          ? {
              ...prev,
              checked_at: probeRes.checked_at,
              probes_included: true,
              bridges: probeRes.bridges,
            }
          : prev
      );
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setProbing(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load, refreshNonce]);

  const handleCopy = async (key: string, value: string) => {
    const ok = await copyText(value);
    if (!ok) return;
    setCopiedKey(key);
    window.setTimeout(() => {
      setCopiedKey((prev) => (prev === key ? null : prev));
    }, 1500);
  };

  const q = searchQuery.trim().toLowerCase();
  const matches = useCallback(
    (...values: Array<string | string[] | undefined>) => {
      if (!q) return true;
      return values.some((v) =>
        Array.isArray(v)
          ? v.some((item) => item.toLowerCase().includes(q))
          : (v || "").toLowerCase().includes(q)
      );
    },
    [q]
  );

  const filtered = useMemo(() => {
    if (!data) return null;
    const { registries } = data;
    return {
      resources: registries.resource_catalog.entries.filter((e) =>
        matches(e.id, e.name, e.category, e.status, e.cost_tier)
      ),
      capabilities: registries.capabilities.entries.filter((e) =>
        matches(e.id, e.name, e.status, e.path)
      ),
      descriptors: registries.descriptors.entries.filter((e) =>
        matches(e.workspace_id, e.display_name, e.workspace_type, e.privacy_tier)
      ),
      manifests: registries.manifests.entries.filter((e) =>
        matches(e.id, e.name, e.routing_owner)
      ),
      docs: registries.docs_catalog.entries.filter((e) =>
        matches(e.id, e.name, e.owner, e.watched_paths)
      ),
      galileo: registries.galileo_index.entries.filter((e) =>
        matches(e.entry_id, e.title, e.source_type, e.tags)
      ),
    };
  }, [data, matches]);

  const showSection = (id: HubSection) => section === "all" || section === id;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-st-fg flex items-center gap-2">
            <Database className="w-5 h-5 text-st-mission" />
            Resources &amp; Bridges Hub
          </h2>
          <p className="text-xs font-mono text-st-muted-fg mt-0.5">
            Read-only registries, catalogs, and non-secret bridge configuration checks scoped to{" "}
            <span className="text-st-fg">{data?.workspace_id || "active workspace"}</span>.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={runLiveProbes}
            disabled={probing || !data}
            className="inline-flex items-center gap-1.5 text-xs font-mono px-2.5 py-1.5 rounded-md border border-st-copper/60 bg-st-copper/15 hover:bg-st-copper/25 text-st-copper-soft disabled:opacity-50"
          >
            <Radio className={`w-3.5 h-3.5 ${probing ? "animate-pulse" : ""}`} />
            {probing ? "Checking…" : "Check Live Status"}
          </button>
          <button
            type="button"
            onClick={load}
            disabled={loading}
            className="inline-flex items-center gap-1.5 text-xs font-mono px-2.5 py-1.5 rounded-md border border-st-border bg-st-card hover:border-st-mission text-st-stone disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
            Reload
          </button>
        </div>
      </div>

      <div className="flex flex-wrap gap-1.5">
        {(
          [
            ["all", "All"],
            ["bridges", "Bridges & Channels"],
            ["resources", "Resource Catalog"],
            ["capabilities", "Capabilities"],
            ["descriptors", "Workspaces"],
            ["manifests", "Harnesses"],
            ["docs", "Docs Catalog"],
            ["galileo", "Knowledge Index"],
          ] as [HubSection, string][]
        ).map(([id, label]) => (
          <button
            key={id}
            type="button"
            onClick={() => setSection(id)}
            className={`px-2.5 py-1 rounded-md border text-xs font-mono transition-colors ${
              section === id
                ? "border-st-mission bg-st-mission/15 text-st-fg"
                : "border-st-border bg-st-card text-st-muted-fg hover:text-st-fg"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {error && (
        <div className="rounded-lg border border-st-danger/50 bg-st-danger/10 p-3 text-xs font-mono text-st-danger">
          {error}
        </div>
      )}

      {!data || !filtered ? (
        <div className="py-12 text-center text-xs font-mono text-st-muted-fg">
          Loading registries &amp; bridges…
        </div>
      ) : (
        <div className="space-y-4">
          {showSection("bridges") && (
            <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-st-fg flex items-center gap-2">
                  <Radio className="w-4 h-4 text-st-mission" />
                  Bridges &amp; Channels
                </h3>
                <span className="text-[11px] font-mono text-st-muted-fg">
                  Environment presence only — secret values are never exposed
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                <div className="rounded-lg border border-st-border bg-st-surface p-3 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-st-fg">MOVE Async AI Bus</span>
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded border border-st-border text-st-stone">
                      {data.bridges.ai_bus.status}
                    </span>
                  </div>
                  <div className="text-[11px] font-mono text-st-muted-fg">
                    Pending remote: {data.bridges.ai_bus.pending_remote} · Staged:{" "}
                    {data.bridges.ai_bus.staged_count}
                  </div>
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    <button
                      type="button"
                      onClick={() => onOpenArtifact(data.bridges.ai_bus.artifact_path)}
                      className="inline-flex items-center gap-1 text-[10px] font-mono px-2 py-1 rounded border border-st-border bg-st-card hover:border-st-mission text-st-stone"
                    >
                      Inspect <ArrowUpRight className="w-3 h-3" />
                    </button>
                    <button
                      type="button"
                      onClick={() => handleCopy("ai_bus", data.bridges.ai_bus.cli_hint)}
                      className="inline-flex items-center gap-1 text-[10px] font-mono px-2 py-1 rounded border border-st-border bg-st-card hover:border-st-mission text-st-stone"
                    >
                      {copiedKey === "ai_bus" ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                      {copiedKey === "ai_bus" ? "Copied" : "Copy CLI"}
                    </button>
                  </div>
                </div>

                <div className="rounded-lg border border-st-border bg-st-surface p-3 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-st-fg">WhatsApp Bridge</span>
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded border border-st-border text-st-stone">
                      {data.bridges.whatsapp_bridge.status}
                    </span>
                  </div>
                  <EnvBadges checks={data.bridges.whatsapp_bridge.env_checks} />
                  <button
                    type="button"
                    onClick={() => handleCopy("wa", data.bridges.whatsapp_bridge.cli_hint)}
                    className="inline-flex items-center gap-1 text-[10px] font-mono px-2 py-1 rounded border border-st-border bg-st-card hover:border-st-mission text-st-stone"
                  >
                    {copiedKey === "wa" ? <Check className="w-3 h-3 text-emerald-400" /> : <Terminal className="w-3 h-3" />}
                    {copiedKey === "wa" ? "Copied" : "Copy Test CLI"}
                  </button>
                </div>

                <div className="rounded-lg border border-st-border bg-st-surface p-3 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-st-fg">Email Bridge</span>
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded border border-st-border text-st-stone">
                      {data.bridges.email_bridge.status}
                    </span>
                  </div>
                  <EnvBadges checks={data.bridges.email_bridge.env_checks} />
                  <button
                    type="button"
                    onClick={() => handleCopy("email", data.bridges.email_bridge.cli_hint)}
                    className="inline-flex items-center gap-1 text-[10px] font-mono px-2 py-1 rounded border border-st-border bg-st-card hover:border-st-mission text-st-stone"
                  >
                    {copiedKey === "email" ? <Check className="w-3 h-3 text-emerald-400" /> : <Terminal className="w-3 h-3" />}
                    {copiedKey === "email" ? "Copied" : "Copy Test CLI"}
                  </button>
                </div>
              </div>
              {data.bridges.ollama_nodes && data.bridges.ollama_nodes.length > 0 && (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
                  {data.bridges.ollama_nodes.map((node) => (
                    <div
                      key={node.node_id}
                      className="rounded-lg border border-st-border bg-st-surface p-3 space-y-2"
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-mono font-semibold text-st-fg">
                          {node.node_id}
                        </span>
                        <span className="text-[10px] font-mono px-1.5 py-0.5 rounded border border-st-border text-st-stone">
                          {node.status}
                          {node.model_count !== null ? ` · ${node.model_count} models` : ""}
                        </span>
                      </div>
                      <EnvBadges checks={node.env_checks} />
                    </div>
                  ))}
                </div>
              )}
            </section>
          )}

          {showSection("resources") && (
            <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-2">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-st-fg flex items-center gap-2">
                  <Boxes className="w-4 h-4 text-st-mission" />
                  Resource Catalog ({data.registries.resource_catalog.count})
                </h3>
                <span className="text-[11px] font-mono text-st-muted-fg">
                  {data.registries.resource_catalog.path_label}
                </span>
              </div>
              {!data.registries.resource_catalog.present ? (
                <p className="text-xs font-mono text-st-muted-fg">
                  No workspace-local <code>resources.json</code> is present for{" "}
                  <span className="text-st-fg">{data.workspace_id}</span>. Personal resources are
                  never cross-read into public workspaces.
                </p>
              ) : filtered.resources.length === 0 ? (
                <p className="text-xs font-mono text-st-muted-fg">No matching resources.</p>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs font-mono">
                    <thead className="text-st-muted-fg border-b border-st-border">
                      <tr>
                        <th className="py-1.5 pr-3">ID</th>
                        <th className="py-1.5 pr-3">Name</th>
                        <th className="py-1.5 pr-3">Category</th>
                        <th className="py-1.5 pr-3">Cost Tier</th>
                        <th className="py-1.5">Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filtered.resources.map((r) => (
                        <tr key={r.id || r.name} className="border-b border-st-border/40">
                          <td className="py-1.5 pr-3 text-st-fg">{r.id}</td>
                          <td className="py-1.5 pr-3 text-st-stone">{r.name}</td>
                          <td className="py-1.5 pr-3 text-st-muted-fg">{r.category}</td>
                          <td className="py-1.5 pr-3 text-st-muted-fg">{r.cost_tier || "—"}</td>
                          <td className="py-1.5 text-st-stone">{r.status}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          )}

          {showSection("capabilities") && (
            <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-2">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-st-fg flex items-center gap-2">
                  <ShieldCheck className="w-4 h-4 text-st-mission" />
                  Capabilities Registry ({filtered.capabilities.length}/{data.registries.capabilities.count})
                </h3>
                <button
                  type="button"
                  onClick={() => onOpenArtifact(data.registries.capabilities.artifact_path)}
                  className="inline-flex items-center gap-1 text-[11px] font-mono text-st-muted-fg hover:text-st-mission"
                >
                  {data.registries.capabilities.artifact_path} <ArrowUpRight className="w-3 h-3" />
                </button>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
                {filtered.capabilities.map((cap) => (
                  <button
                    key={cap.id}
                    type="button"
                    onClick={() => cap.path && onOpenArtifact(cap.path)}
                    className="text-left rounded-lg border border-st-border bg-st-surface p-2.5 hover:border-st-mission transition-colors"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-mono font-semibold text-st-fg truncate">
                        {cap.id}
                      </span>
                      <span className="text-[10px] font-mono text-st-muted-fg">{cap.status}</span>
                    </div>
                    <div className="text-[11px] font-mono text-st-muted-fg truncate mt-0.5">
                      {cap.name} · {cap.privacy_tier || "—"}
                    </div>
                  </button>
                ))}
              </div>
            </section>
          )}

          {showSection("descriptors") && (
            <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-2">
              <h3 className="text-sm font-semibold text-st-fg flex items-center gap-2">
                <FolderGit2 className="w-4 h-4 text-st-mission" />
                Workspace Descriptors ({filtered.descriptors.length})
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                {filtered.descriptors.map((desc) => (
                  <button
                    key={desc.workspace_id}
                    type="button"
                    onClick={() => onOpenArtifact(desc.artifact_path)}
                    className="text-left rounded-lg border border-st-border bg-st-surface p-2.5 hover:border-st-mission transition-colors"
                  >
                    <div className="text-xs font-mono font-semibold text-st-fg">
                      {desc.display_name}
                    </div>
                    <div className="text-[11px] font-mono text-st-muted-fg mt-0.5">
                      {desc.workspace_type} · {desc.privacy_tier}
                    </div>
                  </button>
                ))}
              </div>
            </section>
          )}

          {showSection("manifests") && (
            <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-2">
              <h3 className="text-sm font-semibold text-st-fg flex items-center gap-2">
                <FileCode2 className="w-4 h-4 text-st-mission" />
                Harness Manifests ({filtered.manifests.length})
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                {filtered.manifests.map((m) => (
                  <button
                    key={m.id}
                    type="button"
                    onClick={() => onOpenArtifact(m.artifact_path)}
                    className="text-left rounded-lg border border-st-border bg-st-surface p-2.5 hover:border-st-mission transition-colors"
                  >
                    <div className="text-xs font-mono font-semibold text-st-fg">{m.name}</div>
                    <div className="text-[11px] font-mono text-st-muted-fg mt-0.5">
                      {m.tool_count} tools · owner: {m.routing_owner}
                    </div>
                  </button>
                ))}
              </div>
            </section>
          )}

          {showSection("docs") && (
            <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-2">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-st-fg flex items-center gap-2">
                  <BookOpen className="w-4 h-4 text-st-mission" />
                  Docs Catalog ({filtered.docs.length})
                </h3>
                <button
                  type="button"
                  onClick={() => onOpenArtifact(data.registries.docs_catalog.artifact_path)}
                  className="inline-flex items-center gap-1 text-[11px] font-mono text-st-muted-fg hover:text-st-mission"
                >
                  {data.registries.docs_catalog.artifact_path} <ArrowUpRight className="w-3 h-3" />
                </button>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs font-mono">
                  <thead className="text-st-muted-fg border-b border-st-border">
                    <tr>
                      <th className="py-1.5 pr-3">ID</th>
                      <th className="py-1.5 pr-3">Name</th>
                      <th className="py-1.5 pr-3">Owner</th>
                      <th className="py-1.5">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filtered.docs.map((doc) => (
                      <tr key={doc.id} className="border-b border-st-border/40">
                        <td className="py-1.5 pr-3 text-st-fg">{doc.id}</td>
                        <td className="py-1.5 pr-3 text-st-stone">{doc.name}</td>
                        <td className="py-1.5 pr-3 text-st-muted-fg">{doc.owner}</td>
                        <td className="py-1.5 text-st-stone">{doc.status}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          )}

          {showSection("galileo") && (
            <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-2">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-st-fg flex items-center gap-2">
                  <Database className="w-4 h-4 text-st-mission" />
                  GALILEO Knowledge Index ({filtered.galileo.length}/{data.registries.galileo_index.count})
                </h3>
                <button
                  type="button"
                  onClick={() => onOpenArtifact(data.registries.galileo_index.artifact_path)}
                  className="inline-flex items-center gap-1 text-[11px] font-mono text-st-muted-fg hover:text-st-mission"
                >
                  {data.registries.galileo_index.artifact_path} <ArrowUpRight className="w-3 h-3" />
                </button>
              </div>
              <div className="space-y-1.5 max-h-80 overflow-y-auto pr-1">
                {filtered.galileo.map((entry) => (
                  <div
                    key={entry.entry_id}
                    className="rounded-lg border border-st-border bg-st-surface px-3 py-2 flex flex-wrap items-center justify-between gap-2"
                  >
                    <div className="min-w-0">
                      <div className="text-xs font-mono text-st-fg truncate">{entry.title}</div>
                      <div className="text-[10px] font-mono text-st-muted-fg">
                        {entry.entry_id} · {entry.source_type} · {entry.accessed_date || "—"}
                      </div>
                    </div>
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded border border-st-border text-st-stone">
                      {entry.status}
                    </span>
                  </div>
                ))}
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
}
