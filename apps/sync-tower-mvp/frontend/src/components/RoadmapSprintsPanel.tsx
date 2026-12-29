import { useEffect, useMemo, useState } from "react";
import {
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Eye,
  EyeOff,
  FileCode2,
  Flag,
  Map as MapIcon,
  Milestone,
  RefreshCw,
  Search,
  X,
} from "lucide-react";
import { api } from "../api/client";
import { CopyBootButton } from "./CopyBootButton";
import type { RoadmapMilestone, RoadmapResponse, SprintEntry, WorkItem } from "../types/mvp";

interface Props {
  items: WorkItem[];
  refreshNonce: number;
  onSelectItem: (item: WorkItem) => void;
  onOpenArtifact: (path: string) => void;
}

type MilestoneStatusFilter = "all" | "active" | "planned" | "closed";

const MILESTONE_STATUS_ORDER: Record<string, number> = {
  active: 0,
  planned: 1,
  closed: 2,
};

function cleanDisplayTitle(raw: string): string {
  return raw.replace(/`/g, "");
}

function getLinkedItemButtonClass(lane: string): string {
  if (lane === "done") {
    return "border-st-mission/40 bg-st-mission/10 text-st-fg hover:border-st-mission";
  }
  if (lane === "blocked") {
    return "border-st-danger/50 bg-st-danger/10 text-st-danger hover:border-st-danger";
  }
  if (lane === "in-progress" || lane === "review") {
    return "border-st-copper/60 bg-st-copper/15 text-st-fg hover:border-st-copper-soft";
  }
  return "border-st-border bg-st-bg text-st-stone hover:border-st-copper-soft";
}

export function RoadmapSprintsPanel({ items, refreshNonce, onSelectItem, onOpenArtifact }: Props) {
  const [data, setData] = useState<RoadmapResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState<MilestoneStatusFilter>("all");
  const [showCompletedSprints, setShowCompletedSprints] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [expandedHighlights, setExpandedHighlights] = useState<Record<string, boolean>>({});

  const itemById = useMemo(() => new Map(items.map((it) => [it.item_id, it])), [items]);

  useEffect(() => {
    let active = true;
    setLoading(true);
    api
      .getRoadmap()
      .then((res) => {
        if (!active) return;
        setData(res);
        setError(null);
      })
      .catch((err) => {
        if (!active) return;
        setError(err instanceof Error ? err.message : String(err));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [refreshNonce]);

  const enrichedSprints = useMemo(() => {
    const rawSprints: SprintEntry[] = data?.sprints ?? [];
    return rawSprints.map((sp) => {
      const seen = new Set<string>(sp.item_ids || []);
      const resolvedItems: WorkItem[] = [];

      for (const id of sp.item_ids || []) {
        const match = itemById.get(id);
        if (match) resolvedItems.push(match);
      }
      for (const it of items) {
        const sprintRef = (it as WorkItem & { sprint_id?: string }).sprint_id;
        if (sprintRef === sp.sprint_id && !seen.has(it.item_id)) {
          seen.add(it.item_id);
          resolvedItems.push(it);
        }
      }

      const doneCount = resolvedItems.filter((it) => it.lane === "done").length;
      const totalCount = Math.max(resolvedItems.length, sp.item_ids?.length ?? 0);
      const isCompleted = sp.status.toLowerCase() === "completed";

      return {
        ...sp,
        resolvedItems,
        doneCount,
        totalCount,
        isCompleted,
      };
    });
  }, [data, items, itemById]);

  const completedSprintCount = useMemo(
    () => enrichedSprints.filter((sp) => sp.isCompleted).length,
    [enrichedSprints]
  );

  const visibleSprints = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return enrichedSprints.filter((sp) => {
      if (!showCompletedSprints && sp.isCompleted) return false;
      if (q) {
        const haystack = [
          sp.sprint_id,
          sp.title,
          sp.goal,
          sp.milestone_id,
          ...sp.resolvedItems.map((it) => it.item_id),
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        if (!haystack.includes(q)) return false;
      }
      return true;
    });
  }, [enrichedSprints, showCompletedSprints, searchQuery]);

  const milestoneCounts = useMemo(() => {
    const all = data?.milestones ?? [];
    return {
      all: all.length,
      active: all.filter((m) => m.status === "active").length,
      planned: all.filter((m) => m.status === "planned").length,
      closed: all.filter((m) => m.status === "closed").length,
    };
  }, [data]);

  const visibleMilestones = useMemo(() => {
    const all: RoadmapMilestone[] = data?.milestones ?? [];
    const q = searchQuery.trim().toLowerCase();

    const filtered = all.filter((ms) => {
      if (statusFilter !== "all" && ms.status !== statusFilter) return false;
      if (q) {
        const haystack = [
          ms.milestone_id,
          ms.title,
          ms.goal,
          ...ms.highlights,
          ...ms.linked_items.map((li) => li.item_id),
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        if (!haystack.includes(q)) return false;
      }
      return true;
    });

    return [...filtered].sort((a, b) => {
      const sa = MILESTONE_STATUS_ORDER[a.status] ?? 3;
      const sb = MILESTONE_STATUS_ORDER[b.status] ?? 3;
      if (sa !== sb) return sa - sb;
      return a.milestone_id.localeCompare(b.milestone_id, undefined, { numeric: true });
    });
  }, [data, statusFilter, searchQuery]);

  const resetFilters = () => {
    setStatusFilter("all");
    setShowCompletedSprints(false);
    setSearchQuery("");
  };

  if (loading && !data) {
    return (
      <div className="py-16 flex items-center justify-center gap-2 text-xs font-mono text-st-muted-fg">
        <RefreshCw className="w-4 h-4 animate-spin" /> Loading MOVE Roadmap & Sprints…
      </div>
    );
  }

  if (error && !data) {
    return (
      <div className="rounded-lg border border-st-danger/50 bg-st-danger/10 p-4 text-xs font-mono text-st-danger">
        Failed to load MOVE Roadmap & Sprints: {error}
      </div>
    );
  }

  const hasActiveFilters =
    statusFilter !== "all" || showCompletedSprints || searchQuery.trim() !== "";

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-st-border bg-st-surface px-4 py-3">
        <div>
          <div className="flex items-center gap-2">
            <MapIcon className="w-4 h-4 text-st-copper-soft shrink-0" />
            <h1 className="st-heading text-xl text-st-fg">Mission Control Roadmap & Sprints</h1>
          </div>
          <p className="text-xs text-st-muted-fg mt-0.5">
            Milestones (chapters of building MOVE) and Sprints (focused engineering batches). Operations runs sprint-free Kanban.
          </p>
        </div>
        <button
          type="button"
          onClick={() => onOpenArtifact(data?.roadmap_ref || "docs/ROADMAP.md")}
          className="text-xs font-mono px-3 py-1.5 rounded-md border border-st-border bg-st-card hover:border-st-copper-soft text-st-stone focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission"
        >
          Open {data?.roadmap_ref || "docs/ROADMAP.md"}
        </button>
      </div>

      {/* Controls Bar: Milestone Status Filter + Completed Sprints Toggle + Search */}
      <div className="flex flex-wrap items-center justify-between gap-2.5">
        <div
          className="flex flex-wrap items-center gap-1 bg-st-surface border border-st-border rounded-lg p-1"
          role="group"
          aria-label="Filter milestones by status"
        >
          {(
            [
              ["all", "All", milestoneCounts.all],
              ["active", "Active", milestoneCounts.active],
              ["planned", "Planned", milestoneCounts.planned],
              ["closed", "Closed", milestoneCounts.closed],
            ] as const
          ).map(([key, label, count]) => (
            <button
              key={key}
              type="button"
              aria-pressed={statusFilter === key}
              onClick={() => setStatusFilter(key)}
              className={`px-2.5 py-1 rounded text-[11px] font-mono transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission ${
                statusFilter === key
                  ? "bg-st-copper text-st-fg font-semibold"
                  : "text-st-muted-fg hover:text-st-fg"
              }`}
            >
              {label} <span className="opacity-75">({count})</span>
            </button>
          ))}
        </div>

        <div className="flex flex-wrap items-center gap-2 flex-1 justify-end min-w-[220px]">
          <div className="relative flex-1 max-w-xs min-w-[180px]">
            <Search className="w-3.5 h-3.5 text-st-muted-fg absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
            <input
              type="search"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Filter milestones, sprints, or OI-…"
              aria-label="Filter milestones and sprints"
              className="w-full rounded-lg border border-st-border bg-st-surface pl-8 pr-8 py-1.5 text-xs font-mono text-st-fg placeholder:text-st-muted-fg focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission"
            />
            {searchQuery && (
              <button
                type="button"
                onClick={() => setSearchQuery("")}
                aria-label="Clear filter"
                className="absolute right-2.5 top-1/2 -translate-y-1/2 text-st-muted-fg hover:text-st-fg"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          {completedSprintCount > 0 && (
            <button
              type="button"
              aria-pressed={showCompletedSprints}
              onClick={() => setShowCompletedSprints((prev) => !prev)}
              className={`inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border text-[11px] font-mono transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission ${
                showCompletedSprints
                  ? "border-st-copper-soft bg-st-copper/15 text-st-fg"
                  : "border-st-border bg-st-surface text-st-muted-fg hover:text-st-fg"
              }`}
            >
              {showCompletedSprints ? (
                <Eye className="w-3.5 h-3.5" />
              ) : (
                <EyeOff className="w-3.5 h-3.5" />
              )}
              <span>Completed sprints ({completedSprintCount})</span>
            </button>
          )}
        </div>
      </div>

      {/* Sprints Row */}
      {enrichedSprints.length > 0 && (
        <section className="space-y-2.5">
          <div className="flex items-center justify-between gap-2 text-xs font-mono uppercase tracking-wider text-st-muted-fg">
            <div className="flex items-center gap-2">
              <Flag className="w-3.5 h-3.5 text-st-mission" />
              <span>
                Sprints ({visibleSprints.length}
                {!showCompletedSprints && completedSprintCount > 0
                  ? ` active · ${completedSprintCount} completed hidden`
                  : ""}
                )
              </span>
            </div>
          </div>

          {visibleSprints.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3">
              {visibleSprints.map((sp) => {
                const isActive = sp.status.toLowerCase() === "active";
                const pct =
                  sp.totalCount > 0 ? Math.round((sp.doneCount / sp.totalCount) * 100) : 0;

                return (
                  <article
                    key={sp.sprint_id}
                    className={`rounded-xl border p-3.5 flex flex-col justify-between gap-2.5 ${
                      isActive
                        ? "border-st-copper bg-st-card"
                        : "border-st-border bg-st-surface"
                    }`}
                  >
                    <div className="space-y-2">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono text-xs font-bold text-st-fg truncate">
                          {sp.sprint_id}
                        </span>
                        <span
                          className={`font-mono text-[10px] uppercase px-1.5 py-0.5 rounded shrink-0 ${
                            isActive
                              ? "bg-st-copper text-st-fg"
                              : "bg-st-muted text-st-muted-fg"
                          }`}
                        >
                          {sp.status}
                        </span>
                      </div>
                      <div className="text-sm font-medium text-st-stone leading-snug">
                        {cleanDisplayTitle(sp.title)}
                      </div>
                      {sp.goal && (
                        <p className="text-xs text-st-muted-fg line-clamp-2">{sp.goal}</p>
                      )}
                    </div>

                    <div className="space-y-2 pt-1">
                      {sp.totalCount > 0 && (
                        <div className="space-y-1">
                          <div className="h-1.5 w-full rounded-full bg-st-bg overflow-hidden">
                            <div
                              className="h-full bg-st-mission transition-all"
                              style={{ width: `${pct}%` }}
                            />
                          </div>
                        </div>
                      )}

                      <div className="flex items-center justify-between gap-2 text-[11px] font-mono">
                        <span className="text-st-mission">
                          {sp.milestone_id || "—"} · {sp.doneCount}/{sp.totalCount} done
                        </span>
                        {sp.file_path && (
                          <button
                            type="button"
                            onClick={() => onOpenArtifact(sp.file_path)}
                            className="inline-flex items-center gap-1 text-st-muted-fg hover:text-st-fg focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission rounded"
                            title={`Open ${sp.file_path}`}
                          >
                            <FileCode2 className="w-3 h-3" />
                            <span>YAML</span>
                          </button>
                        )}
                      </div>
                    </div>
                  </article>
                );
              })}
            </div>
          ) : (
            <div className="rounded-lg border border-dashed border-st-border py-4 px-4 text-xs font-mono text-st-muted-fg">
              No sprints match the current filter.
            </div>
          )}
        </section>
      )}

      {/* Milestones Grid */}
      <section className="space-y-3">
        <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-st-muted-fg">
          <Milestone className="w-3.5 h-3.5 text-st-copper-soft" />
          <span>Roadmap Milestones ({visibleMilestones.length})</span>
        </div>

        {visibleMilestones.length > 0 ? (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-3.5">
            {visibleMilestones.map((ms) => {
              const pct =
                ms.total_items > 0 ? Math.round((ms.done_items / ms.total_items) * 100) : 0;
              const isExpanded = Boolean(expandedHighlights[ms.milestone_id]);
              const shownHighlights = isExpanded
                ? ms.highlights
                : ms.highlights.slice(0, 3);

              return (
                <article
                  key={ms.milestone_id}
                  className={`rounded-xl border p-4 flex flex-col justify-between gap-3 ${
                    ms.status === "active"
                      ? "border-st-mission/60 bg-st-card"
                      : "border-st-border bg-st-surface"
                  }`}
                >
                  <div className="space-y-2.5">
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-center gap-2 min-w-0">
                        <span className="font-mono text-xs font-bold px-2 py-0.5 rounded bg-st-muted text-st-stone shrink-0">
                          {ms.milestone_id}
                        </span>
                        <h2 className="st-heading text-lg text-st-fg leading-snug">
                          {cleanDisplayTitle(ms.title)}
                        </h2>
                      </div>
                      <span
                        className={`font-mono text-[10px] uppercase px-2 py-0.5 rounded shrink-0 ${
                          ms.status === "closed"
                            ? "bg-st-mission/15 text-st-mission"
                            : ms.status === "active"
                              ? "bg-st-copper text-st-fg"
                              : "bg-st-muted text-st-muted-fg"
                        }`}
                      >
                        {ms.status}
                      </span>
                    </div>

                    {ms.goal && (
                      <p className="text-xs text-st-stone/90 leading-relaxed">{ms.goal}</p>
                    )}

                    {ms.highlights.length > 0 && (
                      <div className="space-y-1">
                        <ul className="space-y-1 text-xs text-st-muted-fg list-disc pl-4">
                          {shownHighlights.map((h, i) => (
                            <li key={i}>{cleanDisplayTitle(h)}</li>
                          ))}
                        </ul>
                        {ms.highlights.length > 3 && (
                          <button
                            type="button"
                            onClick={() =>
                              setExpandedHighlights((prev) => ({
                                ...prev,
                                [ms.milestone_id]: !prev[ms.milestone_id],
                              }))
                            }
                            className="inline-flex items-center gap-1 text-[11px] font-mono text-st-copper-soft hover:text-st-fg pl-4"
                          >
                            {isExpanded ? (
                              <>
                                <ChevronUp className="w-3 h-3" />
                                <span>Show less</span>
                              </>
                            ) : (
                              <>
                                <ChevronDown className="w-3 h-3" />
                                <span>Show all ({ms.highlights.length})</span>
                              </>
                            )}
                          </button>
                        )}
                      </div>
                    )}
                  </div>

                  {ms.linked_items.length > 0 && (
                    <div className="pt-2.5 border-t border-st-border/70 space-y-2">
                      <div className="space-y-1">
                        <div className="text-[11px] font-mono text-st-muted-fg flex items-center justify-between">
                          <span>Linked Work Items</span>
                          <span className="text-st-stone">
                            {ms.done_items}/{ms.total_items} done ({pct}%)
                          </span>
                        </div>
                        <div className="h-1.5 w-full rounded-full bg-st-bg overflow-hidden">
                          <div
                            className="h-full bg-st-mission transition-all"
                            style={{ width: `${pct}%` }}
                          />
                        </div>
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        {ms.linked_items.map((li) => {
                          const full = itemById.get(li.item_id);
                          return (
                            <span
                              key={li.item_id}
                              className={`inline-flex items-center rounded border transition-colors ${getLinkedItemButtonClass(
                                li.lane
                              )}`}
                            >
                              <button
                                type="button"
                                onClick={() => full && onSelectItem(full)}
                                disabled={!full}
                                title={full ? `${full.title} (${li.lane})` : li.lane}
                                className="inline-flex items-center gap-1 font-mono text-[11px] px-2 py-0.5 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission disabled:opacity-60"
                              >
                                {li.lane === "done" && (
                                  <CheckCircle2 className="w-3 h-3 text-st-mission" />
                                )}
                                <span>{li.item_id}</span>
                              </button>
                              {full && (
                                <CopyBootButton
                                  itemId={li.item_id}
                                  compact
                                  className="border-0 border-l border-st-border/70 rounded-none rounded-r bg-transparent py-0.5 px-1"
                                />
                              )}
                            </span>
                          );
                        })}
                      </div>
                    </div>
                  )}
                </article>
              );
            })}
          </div>
        ) : (
          <div className="rounded-lg border border-dashed border-st-border py-8 px-4 text-center space-y-2">
            <p className="text-xs font-mono text-st-muted-fg">
              No milestones match the current filters.
            </p>
            {hasActiveFilters && (
              <button
                type="button"
                onClick={resetFilters}
                className="inline-flex items-center gap-1 px-3 py-1 rounded border border-st-border bg-st-surface text-xs font-mono text-st-fg hover:border-st-copper-soft"
              >
                Reset filters
              </button>
            )}
          </div>
        )}
      </section>
    </div>
  );
}
