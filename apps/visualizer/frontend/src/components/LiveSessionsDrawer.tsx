import { Bot, GitBranch, Radio, X } from "lucide-react";
import type { LiveSession } from "../types/visualizer";

interface LiveSessionsDrawerProps {
  open: boolean;
  sessions: LiveSession[];
  subagentsOnly: boolean;
  onToggleSubagentsOnly: () => void;
  onClose: () => void;
}

export function LiveSessionsDrawer({
  open,
  sessions,
  subagentsOnly,
  onToggleSubagentsOnly,
  onClose,
}: LiveSessionsDrawerProps) {
  if (!open) return null;

  const displayed = subagentsOnly
    ? sessions.filter((s) => s.is_subagent === true || s.parent_session_id !== null)
    : sessions;

  return (
    <aside className="fixed inset-y-0 right-0 z-40 flex w-full max-w-md flex-col border-l border-slate-800 bg-slate-900 shadow-2xl">
      <div className="flex items-center justify-between border-b border-slate-800 px-4 py-3">
        <div className="flex items-center gap-2">
          <Radio className="h-4 w-4 text-emerald-400" />
          <h2 className="text-sm font-semibold text-slate-100">Live Sessions & Collaboration</h2>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="rounded p-1 text-slate-400 hover:bg-slate-800 hover:text-slate-100"
        >
          <X className="h-4 w-4" />
        </button>
      </div>

      <div className="flex items-center justify-between border-b border-slate-800 px-4 py-2.5">
        <span className="text-xs text-slate-400">
          Showing {displayed.length} of {sessions.length} sessions
        </span>
        <button
          type="button"
          onClick={onToggleSubagentsOnly}
          className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium transition ${
            subagentsOnly
              ? "border-violet-500 bg-violet-500/20 text-violet-200"
              : "border-slate-700 bg-slate-950 text-slate-300 hover:border-slate-600"
          }`}
        >
          <Bot className="h-3.5 w-3.5" />
          Subagents Only
        </button>
      </div>

      <div className="flex-1 space-y-2.5 overflow-y-auto p-4">
        {displayed.length === 0 ? (
          <p className="py-10 text-center text-xs text-slate-500">
            {subagentsOnly ? "No active subagent sessions detected." : "No active sessions detected."}
          </p>
        ) : (
          displayed.map((sess) => (
            <div
              key={sess.session_id}
              className="rounded-lg border border-slate-800 bg-slate-950/75 p-3 text-xs"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="truncate font-mono font-semibold text-slate-100">
                  {sess.session_id}
                </span>
                <span
                  className={`rounded px-1.5 py-0.5 text-[10px] font-medium ${
                    sess.status === "active"
                      ? "bg-emerald-500/20 text-emerald-300"
                      : sess.status === "stale"
                      ? "bg-amber-500/20 text-amber-300"
                      : "bg-slate-800 text-slate-400"
                  }`}
                >
                  {sess.status}
                </span>
              </div>

              <div className="mt-1.5 flex flex-wrap gap-1.5 text-[10px]">
                <span className="rounded bg-sky-500/15 px-1.5 py-0.5 text-sky-300">{sess.harness}</span>
                <span className="rounded bg-slate-800 px-1.5 py-0.5 text-slate-300">{sess.actor_role}</span>
                <span className="rounded bg-slate-800 px-1.5 py-0.5 text-slate-400">
                  src:{sess.source}
                </span>
                {(sess.is_subagent || sess.parent_session_id !== null) && (
                  <span className="inline-flex items-center gap-1 rounded bg-violet-500/20 px-1.5 py-0.5 text-violet-300">
                    <GitBranch className="h-3 w-3" />
                    subagent
                  </span>
                )}
              </div>

              {sess.parent_session_id && (
                <p className="mt-1.5 font-mono text-[10px] text-slate-400">
                  parent: {sess.parent_session_id}
                </p>
              )}
              {sess.active_item_id && (
                <p className="mt-1 font-mono text-[10px] text-indigo-300">
                  item: {sess.active_item_id}
                </p>
              )}
              <p className="mt-1 text-[10px] text-slate-500">last_seen: {sess.last_seen_at}</p>
            </div>
          ))
        )}
      </div>
    </aside>
  );
}
