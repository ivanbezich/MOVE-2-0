import { useMemo, useState } from "react";
import { CheckCircle2, Layers, ShieldAlert } from "lucide-react";
import { CANONICAL_LANES, type WorkItem } from "../types/mvp";

interface Props {
  items: WorkItem[];
  searchQuery: string;
  onSelectItem: (item: WorkItem) => void;
}

export function OperationsBoardPanel({ items, searchQuery, onSelectItem }: Props) {
  const [hideDone, setHideDone] = useState(false);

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
                  <div className="text-[11px] text-st-muted-fg text-center py-6 opacity-70">Empty</div>
                ) : (
                  laneItems.map((it) => (
                    <button
                      key={it.item_id}
                      type="button"
                      onClick={() => onSelectItem(it)}
                      className="w-full text-left rounded-lg border border-st-border bg-st-card hover:border-st-copper-soft hover:bg-st-muted/70 p-2.5 transition-colors space-y-1.5"
                    >
                      <div className="flex items-center justify-between gap-1">
                        <span className="font-mono text-[11px] font-semibold text-st-copper-soft truncate">
                          {it.rank ? `#${it.rank} ` : ""}
                          {it.item_id}
                        </span>
                        <span className="text-[10px] font-mono text-st-muted-fg shrink-0">
                          {it.effective_priority || it.priority || ""}
                        </span>
                      </div>

                      <p className="text-xs text-st-fg/95 line-clamp-2 leading-snug">{it.title}</p>

                      <div className="flex flex-wrap items-center gap-1 pt-0.5">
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
