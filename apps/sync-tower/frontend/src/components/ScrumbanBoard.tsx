import { Layers } from "lucide-react";
import { COMMAND_LANES, OPS_LANES } from "../domain/workItems";
import type {
  GroupingMode,
  LensMode,
  MissionControlSnapshot,
  SprintSummary,
  WorkItem,
} from "../types/visualizer";
import { BoardToolbar } from "./BoardToolbar";
import { WorkItemCard } from "./WorkItemCard";

interface ScrumbanBoardProps {
  snapshot: MissionControlSnapshot;
  sprints: SprintSummary[];
  lens: LensMode;
  groupingMode: GroupingMode;
  selectedSprintId: string;
  onSelectSprint: (sprintId: string) => void;
  onChangeGroupingMode: (mode: GroupingMode) => void;
  onOpenTransition: (item: WorkItem) => void;
  onTalkAboutItem: (item: WorkItem, prefillPrompt?: string) => void;
}

export function ScrumbanBoard({
  snapshot,
  sprints,
  lens,
  groupingMode,
  selectedSprintId,
  onSelectSprint,
  onChangeGroupingMode,
  onOpenTransition,
  onTalkAboutItem,
}: ScrumbanBoardProps) {
  const lanes = lens === "ops" ? OPS_LANES : COMMAND_LANES;
  const leasedItemIds = new Set(
    snapshot.active_leases
      .map((l) => (typeof l.item_id === "string" ? l.item_id : null))
      .filter((id): id is string => Boolean(id))
  );

  const renderLaneGrid = (items: WorkItem[], heading?: string) => (
    <div className="space-y-2">
      {heading && (
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-indigo-300">
          <Layers className="h-3.5 w-3.5" />
          <span>{heading}</span>
        </div>
      )}
      <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-6">
        {lanes.map((lane) => {
          const laneItems = items.filter((item) => item.lane === lane.id);
          const wip = snapshot.wip_summary[lane.id] ?? 0;
          const limit = snapshot.wip_limits[lane.id];
          const overCap = limit !== undefined && wip > limit;

          return (
            <div
              key={lane.id}
              className="flex min-h-[260px] flex-col rounded-lg border border-slate-800 bg-slate-900/70 p-2.5"
            >
              <div className="mb-2.5 flex items-center justify-between border-b border-slate-800 pb-2">
                <span className="text-xs font-semibold uppercase tracking-wide text-slate-200">
                  {lane.label}
                </span>
                <span
                  className={`rounded px-1.5 py-0.5 text-[11px] font-medium ${
                    overCap
                      ? "bg-amber-500/20 text-amber-300 ring-1 ring-amber-500/40"
                      : "bg-slate-800 text-slate-300"
                  }`}
                >
                  {laneItems.length}
                  {limit !== undefined ? ` · WIP ${wip}/${limit}` : ""}
                </span>
              </div>

              <div className="flex flex-1 flex-col gap-2">
                {laneItems.length === 0 ? (
                  <p className="py-6 text-center text-xs italic text-slate-600">Empty</p>
                ) : (
                  laneItems.map((item) => (
                    <WorkItemCard
                      key={item.item_id}
                      item={item}
                      lens={lens}
                      isLeased={leasedItemIds.has(item.item_id)}
                      onOpenTransition={onOpenTransition}
                      onTalkAboutItem={onTalkAboutItem}
                    />
                  ))
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );

  const groupedSections: [string, WorkItem[]][] | null = (() => {
    if (groupingMode === "sprint") {
      const groups = new Map<string, WorkItem[]>();
      for (const item of snapshot.items) {
        const key = item.sprint_id || "Unassigned Sprint";
        const arr = groups.get(key) ?? [];
        arr.push(item);
        groups.set(key, arr);
      }
      return Array.from(groups.entries());
    }
    if (lens === "command" && groupingMode === "runtime") {
      const liveRuntime: WorkItem[] = [];
      const backlogAndDone: WorkItem[] = [];
      for (const item of snapshot.items) {
        if (
          leasedItemIds.has(item.item_id) ||
          item.lane === "ready" ||
          item.lane === "in-progress" ||
          item.lane === "review" ||
          item.lane === "blocked"
        ) {
          liveRuntime.push(item);
        } else {
          backlogAndDone.push(item);
        }
      }
      return [
        [`Swimlane 1 — Live Runtime (${liveRuntime.length})`, liveRuntime],
        [`Swimlane 2 — Backlog & Committed Archive (${backlogAndDone.length})`, backlogAndDone],
      ];
    }
    return null;
  })();

  return (
    <section className="space-y-4">
      <BoardToolbar
        lens={lens}
        groupingMode={groupingMode}
        sprints={sprints}
        selectedSprintId={selectedSprintId}
        wipWarnings={snapshot.wip_warnings}
        onSelectSprint={onSelectSprint}
        onChangeGroupingMode={onChangeGroupingMode}
      />

      {groupedSections ? (
        <div className="space-y-6">
          {groupedSections.map(([heading, items]) => (
            <div key={heading}>{renderLaneGrid(items, heading)}</div>
          ))}
        </div>
      ) : (
        renderLaneGrid(snapshot.items)
      )}
    </section>
  );
}
