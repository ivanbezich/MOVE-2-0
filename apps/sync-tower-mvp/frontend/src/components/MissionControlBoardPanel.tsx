import { useMemo, useState } from "react";
import { CheckCircle2, Compass, ShieldAlert } from "lucide-react";
import { CopyBootButton } from "./CopyBootButton";
import { CANONICAL_LANES, type WorkItem } from "../types/mvp";

interface Props {
  items: WorkItem[];
  wipLimits: Record<string, number>;
  searchQuery: string;
  onSelectItem: (item: WorkItem) => void;
}

type TrackFilter = "all" | "sprint" | "runtime";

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

export function MissionControlBoardPanel({ items, wipLimits, searchQuery, onSelectItem }: Props) {
  const [trackFilter, setTrackFilter] = useState<TrackFilter>("all");
  const [hideDone, setHideDone] = useState(true);

  const mcItems = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return items.filter((it) => {
      if (it.deck === "ops") return false;
      if (trackFilter === "sprint" && it.track !== "sprint") return false;
      if (trackFilter === "runtime" && it.track !== "runtime") return false;
      if (hideDone && it.lane === "done") return false;
      if (!q) return true;
      return (
        it.item_id.toLowerCase().includes(q) ||
        it.title.toLowerCase().includes(q) ||
        (it.milestone_id || "").toLowerCase().includes(q)
      );
    });
  }, [items, trackFilter, hideDone, searchQuery]);

  const byLane = useMemo(() => {
    const map = new Map<string, WorkItem[]>();
    for (const lane of CANONICAL_LANES) map.set(lane.id, []);
    for (const it of mcItems) {
      (map.get(it.lane) || map.get("backlog")!).push(it);
    }
    for (const list of map.values()) {
      list.sort((a, b) => (a.rank ?? 9999) - (b.rank ?? 9999) || a.item_id.localeCompare(b.item_id));
    }
    return map;
  }, [mcItems]);

  const totalDone = items.filter((i) => i.deck !== "ops" && i.lane === "done").length;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-st-border bg-st-surface px-4 py-3">
        <div>
          <div className="flex items-center gap-2">
            <Compass className="w-4 h-4 text-st-mission" />
            <h1 className="st-heading text-xl text-st-fg">Mission Control — Scrumban</h1>
          </div>
          <p className="text-xs text-st-muted-fg mt-0.5">
            Engineering & system evolution (Sprint milestones + Runtime maintenance)
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <div className="flex items-center gap-1 rounded-lg bg-st-bg p-1 border border-st-border">
            {(
              [
                { id: "all", label: "All Tracks" },
                { id: "sprint", label: "Sprint" },
                { id: "runtime", label: "Runtime" },
              ] as const
            ).map((opt) => (
              <button
                key={opt.id}
                type="button"
                onClick={() => setTrackFilter(opt.id)}
                className={`px-2.5 py-1 rounded-md text-xs font-mono transition-colors ${
                  trackFilter === opt.id
                    ? "bg-st-copper text-st-fg font-semibold"
                    : "text-st-muted-fg hover:text-st-fg"
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>

          <label className="inline-flex items-center gap-2 text-xs text-st-muted-fg cursor-pointer select-none">
            <input
              type="checkbox"
              checked={hideDone}
              onChange={(e) => setHideDone(e.target.checked)}
              className="rounded border-st-border bg-st-card accent-cyan-400"
            />
            Hide Done ({totalDone})
          </label>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-6 gap-3">
        {CANONICAL_LANES.map((lane) => {
          const laneItems = byLane.get(lane.id) || [];
          const limit = wipLimits[lane.id];
          return (
            <div
              key={lane.id}
              className="rounded-xl border border-st-border bg-st-surface/90 flex flex-col min-h-[260px] max-h-[72vh]"
            >
              <div className="px-3 py-2.5 border-b border-st-border flex items-center justify-between shrink-0">
                <div className="flex items-center gap-2">
                  <span className="w-1 h-4 bg-st-mission rounded-full" />
                  <span className="text-xs font-semibold uppercase tracking-wider text-st-stone">
                    {lane.label}
                  </span>
                </div>
                <span className="font-mono text-xs px-1.5 py-0.5 rounded bg-st-muted text-st-muted-fg">
                  {laneItems.length}
                  {limit ? `/${limit}` : ""}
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
                        className="w-full text-left rounded-lg border border-st-border bg-st-card hover:border-st-mission hover:bg-st-muted/70 p-2.5 transition-colors space-y-1.5 cursor-pointer focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission"
                      >
                        <div className="flex items-start justify-between gap-1.5">
                          <span
                            title={it.item_id}
                            className="font-mono text-[11px] font-semibold text-st-mission break-all leading-tight"
                          >
                            {it.rank ? `#${it.rank} ` : ""}
                            {it.item_id}
                          </span>
                          <div className="flex items-center gap-1 shrink-0">
                            {prio && (
                              <span
                                title={`Priority: ${it.effective_priority || it.priority}`}
                                className={`text-[10px] font-mono font-semibold px-1.5 py-0.5 rounded ${priorityTone(
                                  it.effective_priority || it.priority
                                )}`}
                              >
                                {prio}
                              </span>
                            )}
                            {it.milestone_id && (
                              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-st-muted text-st-stone">
                                {it.milestone_id}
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
                          <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-st-muted text-st-muted-fg">
                            {it.track || "sprint"}
                          </span>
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
                            <span
                              title="Independent Review verified (separate builder & reviewer)"
                              className="inline-flex items-center gap-0.5 text-[10px] font-mono px-1.5 py-0.5 rounded bg-cyan-500/15 text-st-mission"
                            >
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
