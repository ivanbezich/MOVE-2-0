import { useMemo, useState } from "react";
import { CheckCircle2, Compass, ShieldAlert } from "lucide-react";
import { CANONICAL_LANES, type WorkItem } from "../types/mvp";

interface Props {
  items: WorkItem[];
  wipLimits: Record<string, number>;
  searchQuery: string;
  onSelectItem: (item: WorkItem) => void;
}

type TrackFilter = "all" | "sprint" | "runtime";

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
                  <div className="text-[11px] text-st-muted-fg text-center py-6 opacity-70">Empty</div>
                ) : (
                  laneItems.map((it) => (
                    <button
                      key={it.item_id}
                      type="button"
                      onClick={() => onSelectItem(it)}
                      className="w-full text-left rounded-lg border border-st-border bg-st-card hover:border-st-mission hover:bg-st-muted/70 p-2.5 transition-colors space-y-1.5"
                    >
                      <div className="flex items-center justify-between gap-1">
                        <span className="font-mono text-[11px] font-semibold text-st-mission truncate">
                          {it.rank ? `#${it.rank} ` : ""}
                          {it.item_id}
                        </span>
                        {it.milestone_id && (
                          <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-st-muted text-st-stone shrink-0">
                            {it.milestone_id}
                          </span>
                        )}
                      </div>

                      <p className="text-xs text-st-fg/95 line-clamp-2 leading-snug">{it.title}</p>

                      <div className="flex flex-wrap items-center gap-1 pt-0.5">
                        <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-st-muted text-st-muted-fg">
                          {it.track || "sprint"}
                        </span>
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
                    </button>
                  ))
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
