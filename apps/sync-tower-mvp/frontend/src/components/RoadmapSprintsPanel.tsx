import { useEffect, useState } from "react";
import { CheckCircle2, Flag, Map as MapIcon, Milestone, RefreshCw } from "lucide-react";
import { api } from "../api/client";
import type { RoadmapResponse, WorkItem } from "../types/mvp";

interface Props {
  items: WorkItem[];
  refreshNonce: number;
  onSelectItem: (item: WorkItem) => void;
  onOpenArtifact: (path: string) => void;
}

export function RoadmapSprintsPanel({ items, refreshNonce, onSelectItem, onOpenArtifact }: Props) {
  const [data, setData] = useState<RoadmapResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const itemById = new Map(items.map((it) => [it.item_id, it]));

  useEffect(() => {
    let active = true;
    setLoading(true);
    api
      .getRoadmap()
      .then((res) => active && setData(res))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [refreshNonce]);

  if (loading && !data) {
    return (
      <div className="py-16 flex items-center justify-center gap-2 text-xs font-mono text-st-muted-fg">
        <RefreshCw className="w-4 h-4 animate-spin" /> Loading MOVE Roadmap & Sprints…
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-st-border bg-st-surface px-4 py-3">
        <div>
          <div className="flex items-center gap-2">
            <MapIcon className="w-4 h-4 text-st-copper-soft" />
            <h1 className="st-heading text-xl text-st-fg">Mission Control Roadmap & Sprints</h1>
          </div>
          <p className="text-xs text-st-muted-fg mt-0.5">
            Milestones (chapters of building MOVE) and Sprints (focused engineering batches). Operations runs sprint-free Kanban.
          </p>
        </div>
        <button
          type="button"
          onClick={() => onOpenArtifact("docs/ROADMAP.md")}
          className="text-xs font-mono px-3 py-1.5 rounded-md border border-st-border bg-st-card hover:border-st-copper-soft text-st-stone"
        >
          Open docs/ROADMAP.md
        </button>
      </div>

      {/* Sprints Row */}
      {data && data.sprints.length > 0 && (
        <section className="space-y-2.5">
          <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-st-muted-fg">
            <Flag className="w-3.5 h-3.5 text-st-mission" />
            Sprints ({data.sprints.length})
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3">
            {data.sprints.map((sp) => {
              const isActive = sp.status.toLowerCase() === "active";
              return (
                <div
                  key={sp.sprint_id}
                  className={`rounded-xl border p-3.5 space-y-2 ${
                    isActive
                      ? "border-st-copper bg-st-card"
                      : "border-st-border bg-st-surface"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-xs font-bold text-st-fg">{sp.sprint_id}</span>
                    <span
                      className={`font-mono text-[10px] uppercase px-1.5 py-0.5 rounded ${
                        isActive
                          ? "bg-st-copper text-st-fg"
                          : "bg-st-muted text-st-muted-fg"
                      }`}
                    >
                      {sp.status}
                    </span>
                  </div>
                  <div className="text-sm font-medium text-st-stone">{sp.title}</div>
                  {sp.goal && <p className="text-xs text-st-muted-fg line-clamp-2">{sp.goal}</p>}
                  <div className="text-[11px] font-mono text-st-mission">
                    Milestone {sp.milestone_id || "—"} · {sp.item_ids.length} items
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* Milestones Grid */}
      <section className="space-y-3">
        <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-st-muted-fg">
          <Milestone className="w-3.5 h-3.5 text-st-copper-soft" />
          Roadmap Milestones ({data?.milestones.length ?? 0})
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-3.5">
          {(data?.milestones || []).map((ms) => (
            <div
              key={ms.milestone_id}
              className={`rounded-xl border p-4 space-y-2.5 ${
                ms.status === "active"
                  ? "border-st-mission/60 bg-st-card"
                  : "border-st-border bg-st-surface"
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-xs font-bold px-2 py-0.5 rounded bg-st-muted text-st-stone">
                    {ms.milestone_id}
                  </span>
                  <h2 className="st-heading text-lg text-st-fg">{ms.title}</h2>
                </div>
                <span
                  className={`font-mono text-[10px] uppercase px-2 py-0.5 rounded shrink-0 ${
                    ms.status === "closed"
                      ? "bg-cyan-500/15 text-st-mission"
                      : ms.status === "active"
                        ? "bg-st-copper text-st-fg"
                        : "bg-st-muted text-st-muted-fg"
                  }`}
                >
                  {ms.status}
                </span>
              </div>

              {ms.goal && <p className="text-xs text-st-stone/90 leading-relaxed">{ms.goal}</p>}

              {ms.highlights.length > 0 && (
                <ul className="space-y-1 text-xs text-st-muted-fg list-disc pl-4">
                  {ms.highlights.slice(0, 3).map((h, i) => (
                    <li key={i}>{h}</li>
                  ))}
                </ul>
              )}

              {ms.linked_items.length > 0 && (
                <div className="pt-2 border-t border-st-border/70 space-y-1.5">
                  <div className="text-[11px] font-mono text-st-muted-fg flex items-center justify-between">
                    <span>Linked Work Items</span>
                    <span>
                      {ms.done_items}/{ms.total_items} done
                    </span>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {ms.linked_items.map((li) => {
                      const full = itemById.get(li.item_id);
                      return (
                        <button
                          key={li.item_id}
                          type="button"
                          onClick={() => full && onSelectItem(full)}
                          className="inline-flex items-center gap-1 font-mono text-[11px] px-2 py-0.5 rounded border border-st-border bg-st-bg hover:border-st-mission text-st-stone"
                        >
                          {li.lane === "done" && <CheckCircle2 className="w-3 h-3 text-st-mission" />}
                          {li.item_id}
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
