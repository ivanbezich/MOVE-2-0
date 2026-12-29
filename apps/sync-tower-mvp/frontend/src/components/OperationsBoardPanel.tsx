import { useMemo, useState } from "react";
import { Activity, CheckCircle2, ChevronDown, ChevronUp, Layers, ShieldAlert } from "lucide-react";
import { CopyBootButton } from "./CopyBootButton";
import { CANONICAL_LANES, type OperationsGlidepath, type WorkItem } from "../types/mvp";

interface Props {
  items: WorkItem[];
  operationsGlidepath?: OperationsGlidepath;
  searchQuery: string;
  onSelectItem: (item: WorkItem) => void;
}

function shortPriority(prio?: string | null): string | null {
  if (!prio) return null;
  const m = prio.match(/^(P[0-3])/i);
  return m ? m[1].toUpperCase() : prio;
}

function priorityTone(prio?: string | null): string {
  const code = shortPriority(prio);
  if (code === "P0") return "bg-rose-500/20 text-rose-300";
  if (code === "P1") return "bg-amber-600/20 text-st-copper-soft";
  if (code === "P2") return "bg-cyan-500/15 text-st-mission";
  return "bg-st-muted text-st-muted-fg";
}

function shortLead(lead?: string | null): string | null {
  if (!lead) return null;
  return lead.replace(/^cap-/, "");
}

export function OperationsBoardPanel({ items, operationsGlidepath, searchQuery, onSelectItem }: Props) {
  const [hideDone, setHideDone] = useState(true);
  const [glidepathExpanded, setGlidepathExpanded] = useState(true);

  const opsItems = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return items.filter((it) => {
      if (it.deck !== "ops") return false;
      if (hideDone && it.lane === "done") return false;
      if (!q) return true;
      return it.item_id.toLowerCase().includes(q) || it.title.toLowerCase().includes(q);
    });
  }, [items, hideDone, searchQuery]);

  const byLane = useMemo(() => {
    const map = new Map<string, WorkItem[]>();
    for (const lane of CANONICAL_LANES) map.set(lane.id, []);
    for (const it of opsItems) {
      (map.get(it.lane) || map.get("backlog")!).push(it);
    }
    for (const list of map.values()) {
      list.sort((a, b) => (a.rank ?? 9999) - (b.rank ?? 9999) || a.item_id.localeCompare(b.item_id));
    }
    return map;
  }, [opsItems]);

  const totalDone = items.filter((i) => i.deck === "ops" && i.lane === "done").length;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-st-border bg-st-surface px-4 py-3">
        <div>
          <div className="flex items-center gap-2">
            <Layers className="w-4 h-4 text-st-copper-soft" />
            <h1 className="st-heading text-xl text-st-fg">Operations — Command Center (Kanban)</h1>
          </div>
          <p className="text-xs text-st-muted-fg mt-0.5">
            Continuous-flow business deliverables, audits, and installed workflows (sprint-free Kanban)
          </p>
        </div>

        <label className="inline-flex items-center gap-2 text-xs text-st-muted-fg cursor-pointer select-none">
          <input
            type="checkbox"
            checked={hideDone}
            onChange={(e) => setHideDone(e.target.checked)}
            className="rounded border-st-border bg-st-card accent-amber-600"
          />
          Hide Completed ({totalDone})
        </label>
      </div>

      {operationsGlidepath && (
        <div className="rounded-xl border border-st-border bg-st-surface/80 px-4 py-2.5 space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Activity className="w-3.5 h-3.5 text-st-copper-soft" />
              <span className="font-mono text-xs font-semibold text-st-fg">
                Operations Glidepath (Layer A)
              </span>
              <span
                className={`text-[10px] font-mono uppercase px-1.5 py-0.5 rounded border ${
                  operationsGlidepath.health_status === "attention"
                    ? "border-rose-500/50 bg-rose-500/15 text-rose-300"
                    : operationsGlidepath.health_status === "watch"
                    ? "border-amber-500/50 bg-amber-500/15 text-st-copper-soft"
                    : operationsGlidepath.health_status === "healthy"
                    ? "border-st-mission/50 bg-st-mission/15 text-st-mission"
                    : "border-st-border bg-st-card text-st-muted-fg"
                }`}
              >
                {operationsGlidepath.health_status}
              </span>
            </div>
            <button
              type="button"
              onClick={() => setGlidepathExpanded((v) => !v)}
              className="inline-flex items-center gap-1 text-[11px] font-mono text-st-muted-fg hover:text-st-fg"
            >
              {glidepathExpanded ? (
                <>
                  Collapse <ChevronUp className="w-3.5 h-3.5" />
                </>
              ) : (
                <>
                  Expand <ChevronDown className="w-3.5 h-3.5" />
                </>
              )}
            </button>
          </div>

          {glidepathExpanded && (
            <div className="grid grid-cols-2 sm:grid-cols-6 gap-2 text-xs font-mono">
              <div className="rounded-lg border border-st-border bg-st-card px-2.5 py-1.5">
                <div className="text-[10px] text-st-muted-fg">Total Ops</div>
                <div className="text-st-fg font-semibold">{operationsGlidepath.total_ops}</div>
              </div>
              <div className="rounded-lg border border-st-border bg-st-card px-2.5 py-1.5">
                <div className="text-[10px] text-st-muted-fg">Active WIP</div>
                <div className="text-st-fg font-semibold">{operationsGlidepath.active_wip}</div>
              </div>
              <div className="rounded-lg border border-st-border bg-st-card px-2.5 py-1.5">
                <div className="text-[10px] text-st-muted-fg">Backlog</div>
                <div className="text-st-fg font-semibold">{operationsGlidepath.backlog_count}</div>
              </div>
              <div className="rounded-lg border border-st-border bg-st-card px-2.5 py-1.5">
                <div className="text-[10px] text-st-muted-fg">Blocked</div>
                <div className="text-st-fg font-semibold">{operationsGlidepath.blocked_count}</div>
              </div>
              <div className="rounded-lg border border-st-border bg-st-card px-2.5 py-1.5">
                <div className="text-[10px] text-st-muted-fg">Aging &gt;14d</div>
                <div className="text-st-fg font-semibold">{operationsGlidepath.aging_over_14d.length}</div>
              </div>
              <div className="rounded-lg border border-st-border bg-st-card px-2.5 py-1.5">
                <div className="text-[10px] text-st-muted-fg">Completion</div>
                <div className="text-st-fg font-semibold">
                  {Math.round((operationsGlidepath.completion_ratio || 0) * 100)}%
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-6 gap-3">
        {CANONICAL_LANES.map((lane) => {
          const laneItems = byLane.get(lane.id) || [];
          return (
            <div
              key={lane.id}
              className="rounded-xl border border-st-border bg-st-surface/90 flex flex-col min-h-[260px] max-h-[72vh]"
            >
              <div className="px-3 py-2.5 border-b border-st-border flex items-center justify-between shrink-0">
                <div className="flex items-center gap-2">
                  <span className="w-1 h-4 bg-st-copper rounded-full" />
                  <span className="text-xs font-semibold uppercase tracking-wider text-st-stone">
                    {lane.opsLabel}
                  </span>
                </div>
                <span className="font-mono text-xs px-1.5 py-0.5 rounded bg-st-muted text-st-muted-fg">
                  {laneItems.length}
                </span>
              </div>

              <div className="p-2 space-y-2 overflow-y-auto flex-1">
                {laneItems.length === 0 ? (
                  <div className="rounded-lg border border-dashed border-st-border/70 text-[11px] text-st-muted-fg text-center py-5 opacity-70">
                    None
                  </div>
                ) : (
                  laneItems.map((it) => {
                    const prio = shortPriority(it.effective_priority || it.priority);
                    const lead = shortLead(it.domain_lead);
                    return (
                      <div
                        key={it.item_id}
                        role="button"
                        tabIndex={0}
                        onClick={() => onSelectItem(it)}
                        onKeyDown={(e) => {
                          if (e.key === "Enter" || e.key === " ") {
                            e.preventDefault();
                            onSelectItem(it);
                          }
                        }}
                        className="w-full text-left rounded-lg border border-st-border bg-st-card hover:border-st-copper-soft hover:bg-st-muted/70 p-2.5 transition-colors space-y-1.5 cursor-pointer focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-copper-soft"
                      >
                        <div className="flex items-start justify-between gap-1.5">
                          <span
                            title={it.item_id}
                            className="font-mono text-[11px] font-semibold text-st-copper-soft break-all leading-tight"
                          >
                            {it.rank ? `#${it.rank} ` : ""}
                            {it.item_id}
                          </span>
                          <div className="flex items-center gap-1 shrink-0">
                            {prio && (
                              <span
                                title={`Priority: ${it.effective_priority || it.priority}`}
                                className={`text-[10px] font-mono font-semibold px-1.5 py-0.5 rounded shrink-0 ${priorityTone(
                                  it.effective_priority || it.priority
                                )}`}
                              >
                                {prio}
                              </span>
                            )}
                            <CopyBootButton itemId={it.item_id} compact />
                          </div>
                        </div>

                        <p className="text-xs font-medium text-st-fg/95 leading-snug break-words">
                          {it.title}
                        </p>

                        {it.next_action && it.lane !== "done" && (
                          <p
                            title={it.next_action}
                            className="text-[11px] text-st-muted-fg line-clamp-1 leading-snug"
                          >
                            → {it.next_action}
                          </p>
                        )}

                        <div className="flex flex-wrap items-center gap-1 pt-0.5">
                          {it.execution_mode && (
                            <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-st-surface border border-st-border text-st-stone">
                              {it.execution_mode}
                            </span>
                          )}
                          {lead && (
                            <span
                              title={`Domain Lead: ${it.domain_lead}`}
                              className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-st-surface text-st-muted-fg truncate max-w-[130px]"
                            >
                              {lead}
                            </span>
                          )}
                          {it.anchored_sha && (
                            <span
                              title={`Anchored at ${it.anchored_sha}${it.last_session_id ? ` (${it.last_session_id})` : ""}`}
                              className="text-[10px] font-mono px-1 py-0.5 rounded bg-st-surface text-st-muted-fg"
                            >
                              @{it.anchored_sha.slice(0, 7)}
                            </span>
                          )}
                          {it.dec06_ready && (
                            <span className="inline-flex items-center gap-0.5 text-[10px] font-mono px-1.5 py-0.5 rounded bg-cyan-500/15 text-st-mission">
                              <CheckCircle2 className="w-2.5 h-2.5" />
                              Reviewed
                            </span>
                          )}
                          {it.awaiting_gate && it.lane !== "done" && (
                            <span className="inline-flex items-center gap-0.5 text-[10px] font-mono px-1.5 py-0.5 rounded bg-amber-600/20 text-st-copper-soft">
                              <ShieldAlert className="w-2.5 h-2.5" />
                              Approval
                            </span>
                          )}
                        </div>
                      </div>
                    );
                  })
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
