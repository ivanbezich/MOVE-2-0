import { useEffect, useMemo, useState } from "react";
import ReactMarkdown from "react-markdown";
import { Check, Copy, FileCode2, FileText, Search } from "lucide-react";
import { api } from "../api/client";
import type { ArtifactDocument, ArtifactEntry } from "../types/mvp";

interface Props {
  initialPath: string | null;
  initialRoot?: string | null;
  onPathChange: (path: string) => void;
}

const ROOTS = [
  { id: "", label: "All Allowed Roots" },
  { id: "apps/sync-tower-mvp", label: "apps/sync-tower-mvp" },
  { id: "docs/blueprints", label: "docs/blueprints" },
  { id: "docs/architecture", label: "docs/architecture" },
  { id: "docs/reference", label: "docs/reference" },
  { id: "docs/knowledge", label: "docs/knowledge" },
  { id: "docs/operational", label: "docs/operational" },
  { id: "docs/ROADMAP.md", label: "docs/ROADMAP.md" },
  { id: "continuity/receipts", label: "continuity/receipts" },
  { id: "workbench", label: "workbench (all)" },
  { id: "workbench/inbox", label: "workbench/inbox" },
  { id: "workbench/active", label: "workbench/active" },
  { id: "workbench/outputs", label: "workbench/outputs" },
  { id: "workbench/memory", label: "workbench/memory" },
];

export function ArtifactInspectorPanel({ initialPath, initialRoot, onPathChange }: Props) {
  const [artifacts, setArtifacts] = useState<ArtifactEntry[]>([]);
  const [totalAvailable, setTotalAvailable] = useState<number | null>(null);
  const [rootFilter, setRootFilter] = useState(initialRoot ?? "");
  const [query, setQuery] = useState("");
  const [selectedPath, setSelectedPath] = useState<string | null>(initialPath);
  const [doc, setDoc] = useState<ArtifactDocument | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (initialPath) setSelectedPath(initialPath);
  }, [initialPath]);

  useEffect(() => {
    if (initialRoot !== undefined && initialRoot !== null) {
      setRootFilter(initialRoot);
    }
  }, [initialRoot]);

  useEffect(() => {
    api
      .listArtifacts(rootFilter || undefined)
      .then((res) => {
        setArtifacts(res.artifacts);
        setTotalAvailable(
          typeof res.total_available === "number" ? res.total_available : res.artifacts.length
        );
      })
      .catch((err) => setError(String(err)));
  }, [rootFilter]);

  useEffect(() => {
    if (!selectedPath) return;
    setError(null);
    api
      .readArtifact(selectedPath)
      .then((res) => {
        setDoc(res);
        onPathChange(res.path);
      })
      .catch((err) => {
        setDoc(null);
        setError(err instanceof Error ? err.message : String(err));
      });
  }, [selectedPath, onPathChange]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return artifacts;
    return artifacts.filter((a) => a.path.toLowerCase().includes(q));
  }, [artifacts, query]);

  const copyPath = () => {
    if (!doc) return;
    navigator.clipboard?.writeText(doc.path);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 min-h-[70vh]">
      {/* File List */}
      <aside className="lg:col-span-4 rounded-xl border border-st-border bg-st-surface p-3 flex flex-col max-h-[76vh]">
        <div className="space-y-2 pb-3 border-b border-st-border">
          <select
            value={rootFilter}
            onChange={(e) => setRootFilter(e.target.value)}
            aria-label="Filter artifact root"
            className="w-full text-xs font-mono bg-st-card border border-st-border rounded-md px-2.5 py-1.5 text-st-fg"
          >
            {ROOTS.map((r) => (
              <option key={r.id} value={r.id}>
                {r.label}
              </option>
            ))}
          </select>
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-st-muted-fg absolute left-2.5 top-2" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Filter files…"
              aria-label="Filter artifact files"
              className="w-full text-xs font-mono bg-st-card border border-st-border rounded-md pl-8 pr-2.5 py-1.5 text-st-fg placeholder:text-st-muted-fg"
            />
          </div>
          {totalAvailable !== null && (
            <div
              className={`text-[10px] font-mono px-1 ${
                totalAvailable > artifacts.length ? "text-st-copper-soft" : "text-st-muted-fg"
              }`}
            >
              {query.trim()
                ? `Showing ${filtered.length} matching of ${totalAvailable}`
                : totalAvailable > artifacts.length
                  ? `Showing ${artifacts.length} most recent of ${totalAvailable}`
                  : `Showing ${artifacts.length} of ${totalAvailable}`}
            </div>
          )}
        </div>

        <div className="mt-2 space-y-1 overflow-y-auto flex-1">
          {filtered.map((entry) => (
            <button
              key={entry.path}
              type="button"
              onClick={() => setSelectedPath(entry.path)}
              className={`w-full text-left px-2.5 py-2 rounded-lg text-xs transition-colors flex items-start gap-2 ${
                selectedPath === entry.path
                  ? "bg-sky-500/15 text-st-mission border border-sky-500/30"
                  : "text-st-fg/85 hover:bg-st-card"
              }`}
            >
              {entry.suffix === ".md" ? (
                <FileText className="w-3.5 h-3.5 mt-0.5 shrink-0 text-st-mission" />
              ) : (
                <FileCode2 className="w-3.5 h-3.5 mt-0.5 shrink-0 text-st-ops" />
              )}
              <div className="min-w-0">
                <div className="font-mono truncate">{entry.name}</div>
                <div className="text-[10px] font-mono text-st-muted-fg truncate">{entry.path}</div>
              </div>
            </button>
          ))}
        </div>
      </aside>

      {/* Document Viewer */}
      <section className="lg:col-span-8 rounded-xl border border-st-border bg-st-surface p-4 flex flex-col max-h-[76vh]">
        {error && (
          <div className="rounded-lg border border-rose-500/40 bg-rose-500/10 p-3 text-xs font-mono text-st-danger">
            {error}
          </div>
        )}
        {!doc && !error && (
          <div className="flex-1 flex items-center justify-center text-xs text-st-muted-fg">
            Select any allowlisted Markdown, YAML, or JSON artifact to preview (read-only).
          </div>
        )}
        {doc && (
          <>
            <div className="pb-3 mb-3 border-b border-st-border flex flex-wrap items-center justify-between gap-2">
              <div className="font-mono text-xs text-st-fg truncate">{doc.path}</div>
              <div className="flex items-center gap-2">
                <span className="font-mono text-[11px] text-st-muted-fg">
                  {(doc.size_bytes / 1024).toFixed(1)} KB
                </span>
                <button
                  type="button"
                  onClick={copyPath}
                  className="inline-flex items-center gap-1 text-xs font-mono px-2 py-1 rounded border border-st-border bg-st-card hover:border-st-mission"
                >
                  {copied ? <Check className="w-3.5 h-3.5 text-st-success" /> : <Copy className="w-3.5 h-3.5" />}
                  {copied ? "Copied" : "Copy path"}
                </button>
              </div>
            </div>
            <div className="overflow-y-auto flex-1 pr-2">
              {doc.suffix === ".md" ? (
                <article className="st-markdown text-sm text-st-fg/90 leading-relaxed">
                  <ReactMarkdown>{doc.content}</ReactMarkdown>
                </article>
              ) : (
                <pre className="font-mono text-xs text-st-fg/90 bg-st-card border border-st-border rounded-lg p-3 overflow-x-auto whitespace-pre-wrap">
                  {doc.content}
                </pre>
              )}
            </div>
          </>
        )}
      </section>
    </div>
  );
}
