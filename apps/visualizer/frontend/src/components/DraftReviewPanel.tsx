import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import { FileCode2, FileText, GitCompare } from "lucide-react";
import { apiClient } from "../api/client";
import type { DraftEntry } from "../types/visualizer";

const ALLOWED_ROOTS = ["", "workbench", "docs/blueprints", "continuity/receipts"] as const;

export function DraftReviewPanel() {
  const [rootFilter, setRootFilter] = useState<string>("");
  const [drafts, setDrafts] = useState<DraftEntry[]>([]);
  const [selectedPath, setSelectedPath] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<"markdown" | "diff">("markdown");
  const [content, setContent] = useState<string>("");
  const [diffText, setDiffText] = useState<string>("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    apiClient
      .listDrafts(rootFilter || undefined)
      .then((res) => {
        if (!active) return;
        setDrafts(res.drafts);
        setSelectedPath((prev) => {
          if (prev && res.drafts.some((d) => d.path === prev)) {
            return prev;
          }
          if (res.drafts.length > 0) {
            return res.drafts[0].path;
          }
          setContent("");
          setDiffText("");
          return null;
        });
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to list drafts");
      });
    return () => {
      active = false;
    };
  }, [rootFilter]);

  useEffect(() => {
    if (!selectedPath) return;
    let active = true;
    setLoading(true);
    setError(null);
    Promise.all([apiClient.readDraft(selectedPath), apiClient.diffDraft(selectedPath)])
      .then(([doc, diff]) => {
        if (!active) return;
        setContent(doc.content);
        setDiffText(diff.diff);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to load draft");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [selectedPath]);

  return (
    <section className="grid grid-cols-1 gap-4 lg:grid-cols-12">
      <div className="rounded-lg border border-slate-800 bg-slate-900/70 p-3 lg:col-span-4">
        <div className="mb-3 flex items-center justify-between gap-2">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-300">
            Sandboxed Drafts (Read-Only)
          </h2>
          <select
            value={rootFilter}
            onChange={(e) => setRootFilter(e.target.value)}
            className="rounded border border-slate-700 bg-slate-950 px-2 py-1 text-xs text-slate-200"
          >
            {ALLOWED_ROOTS.map((r) => (
              <option key={r || "all"} value={r}>
                {r || "All Allowed Roots"}
              </option>
            ))}
          </select>
        </div>

        <div className="max-h-[540px] space-y-1 overflow-y-auto">
          {drafts.length === 0 ? (
            <p className="py-6 text-center text-xs text-slate-500">No drafts found in sandboxed roots.</p>
          ) : (
            drafts.map((d) => (
              <button
                key={d.path}
                type="button"
                onClick={() => setSelectedPath(d.path)}
                className={`flex w-full items-start gap-2 rounded-md px-2.5 py-2 text-left text-xs transition ${
                  selectedPath === d.path
                    ? "bg-sky-500/20 text-sky-200 ring-1 ring-sky-500/40"
                    : "text-slate-300 hover:bg-slate-800/70"
                }`}
              >
                <FileText className="mt-0.5 h-3.5 w-3.5 shrink-0 text-slate-400" />
                <div className="min-w-0 flex-1">
                  <p className="truncate font-medium">{d.name}</p>
                  <p className="truncate font-mono text-[10px] text-slate-400">{d.path}</p>
                </div>
              </button>
            ))
          )}
        </div>
      </div>

      <div className="flex min-h-[540px] flex-col rounded-lg border border-slate-800 bg-slate-900/70 p-4 lg:col-span-8">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-2.5">
          <span className="truncate font-mono text-xs text-slate-300">
            {selectedPath ?? "Select a file to inspect"}
          </span>
          <div className="flex items-center gap-1">
            <button
              type="button"
              onClick={() => setViewMode("markdown")}
              className={`inline-flex items-center gap-1 rounded px-2.5 py-1 text-xs font-medium ${
                viewMode === "markdown"
                  ? "bg-slate-700 text-white"
                  : "text-slate-400 hover:bg-slate-800"
              }`}
            >
              <FileCode2 className="h-3.5 w-3.5" />
              Markdown
            </button>
            <button
              type="button"
              onClick={() => setViewMode("diff")}
              className={`inline-flex items-center gap-1 rounded px-2.5 py-1 text-xs font-medium ${
                viewMode === "diff"
                  ? "bg-slate-700 text-white"
                  : "text-slate-400 hover:bg-slate-800"
              }`}
            >
              <GitCompare className="h-3.5 w-3.5" />
              Git Diff
            </button>
          </div>
        </div>

        {error && (
          <div className="mb-3 rounded border border-rose-500/40 bg-rose-500/15 p-2.5 text-xs text-rose-200">
            {error}
          </div>
        )}

        {loading ? (
          <p className="py-10 text-center text-xs text-slate-400">Loading...</p>
        ) : viewMode === "markdown" ? (
          <div className="prose prose-invert prose-sm max-w-none flex-1 overflow-y-auto text-slate-200">
            <ReactMarkdown>{content}</ReactMarkdown>
          </div>
        ) : (
          <pre className="flex-1 overflow-auto rounded bg-slate-950 p-3 font-mono text-xs text-slate-200">
            {diffText.trim() ? diffText : "No uncommitted git diff against HEAD for this file."}
          </pre>
        )}
      </div>
    </section>
  );
}
