import {
  AlertTriangle,
  ArrowRightLeft,
  CheckCircle2,
  Cpu,
  Layers,
  MessageSquarePlus,
  Play,
  ShieldAlert,
} from "lucide-react";
import type {
  GroupingMode,
  Lane,
  LensMode,
  MissionControlSnapshot,
  SprintSummary,
  WorkItem,
} from "../types/visualizer";

const OPS_LANES: { id: Lane; label: string }[] = [
  { id: "backlog", label: "Backlog" },
  { id: "ready", label: "Ready" },
  { id: "in-progress", label: "In Progress" },
  { id: "review", label: "Review (HITL)" },
  { id: "blocked", label: "Blocked" },
  { id: "done", label: "Done" },
];

const COMMAND_LANES: { id: Lane; label: string }[] = [
  { id: "backlog", label: "Sprint / Backlog" },
  { id: "ready", label: "Queued (Ready)" },
  { id: "in-progress", label: "Running" },
  { id: "review", label: "Tech & HITL Gate" },
  { id: "blocked", label: "Halted / Blocked" },
  { id: "done", label: "Committed (Done)" },
];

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
                  laneItems.map((item) => {
                    const isLeased = leasedItemIds.has(item.item_id);
                    const reviewReady =
                      Boolean(item.builder_session_id) &&
                      Boolean(item.reviewer_session_id) &&
                      item.builder_session_id !== item.reviewer_session_id;
                    return (
                      <div
                        key={item.item_id}
                        className="rounded-md border border-slate-800 bg-slate-950/80 p-2.5 shadow-sm transition hover:border-slate-700"
                      >
                        <div className="flex items-start justify-between gap-2">
                          <span className="font-mono text-[11px] font-semibold text-sky-400">
                            {item.item_id}
                          </span>
                          {lens === "command" && (
                            <span className="rounded bg-slate-800 px-1.5 py-0.5 text-[10px] text-slate-300">
                              v{item.version}
                            </span>
                          )}
                        </div>
                        <p className="mt-1 text-xs font-medium text-slate-100">{item.title}</p>

                        <div className="mt-2 flex flex-wrap gap-1 text-[10px]">
                          {lens === "command" && (
                            <>
                              <span className="rounded bg-indigo-500/15 px-1.5 py-0.5 text-indigo-300">
                                {item.phase}
                              </span>
                              <span className="rounded bg-slate-800 px-1.5 py-0.5 text-slate-300">
                                {item.gate_status}
                              </span>
                            </>
                          )}
                          {isLeased && (
                            <span className="inline-flex items-center gap-1 rounded bg-sky-500/20 px-1.5 py-0.5 text-sky-300">
                              <Cpu className="h-2.5 w-2.5" />
                              Active Lease
                            </span>
                          )}
                          {item.sprint_id && lens === "command" && (
                            <span className="rounded bg-emerald-500/15 px-1.5 py-0.5 text-emerald-300">
                              {item.sprint_id}
                            </span>
                          )}
                          {item.milestone_id && (
                            <span className="rounded bg-sky-500/15 px-1.5 py-0.5 font-mono text-sky-300">
                              {item.milestone_id}
                            </span>
                          )}
                          {item.execution_mode && (
                            <span
                              className={`rounded px-1.5 py-0.5 font-medium ${
                                item.execution_mode === "fast-track"
                                  ? "bg-emerald-500/20 text-emerald-300"
                                  : "bg-indigo-500/20 text-indigo-300"
                              }`}
                            >
                              {item.execution_mode}
                            </span>
                          )}
                          {item.execution_hints?.strength && (
                            <span className="rounded bg-slate-800 px-1.5 py-0.5 font-mono text-slate-300">
                              {item.execution_hints.strength}
                            </span>
                          )}
                          {reviewReady && (
                            <span
                              title="Independent Implementation Review verified (builder_session_id != reviewer_session_id)"
                              className="inline-flex items-center gap-1 rounded bg-emerald-500/15 px-1.5 py-0.5 text-emerald-300"
                            >
                              <CheckCircle2 className="h-2.5 w-2.5" />
                              Review Verified
                            </span>
                          )}
                          {!reviewReady && lens === "command" && item.lane === "review" && (
                            <span
                              title="Awaiting fresh Independent Implementation Reviewer"
                              className="rounded bg-amber-500/15 px-1.5 py-0.5 text-amber-300"
                            >
                              Awaiting Review
                            </span>
                          )}
                          {item.needs_ivan && (
                            <span className="inline-flex items-center gap-1 rounded bg-rose-500/20 px-1.5 py-0.5 text-rose-300">
                              <ShieldAlert className="h-3 w-3" />
                              Needs Ivan
                            </span>
                          )}
                        </div>

                        <div className="mt-2.5 flex items-center justify-between border-t border-slate-800/80 pt-2">
                          <span className="text-[10px] text-slate-400">{item.accountable_role}</span>
                          <div className="flex items-center gap-1">
                            {item.lane === "ready" && (
                              <button
                                type="button"
                                onClick={() =>
                                  onTalkAboutItem(
                                    item,
                                    `Execute ${item.item_id} ("${item.title}") autonomously end-to-end (research -> build -> deterministic tests -> fresh Independent Review) and return one HITL review package. Stop only at the 5 Red Lines.`
                                  )
                                }
                                title="One-click autonomous dispatch"
                                className="inline-flex items-center gap-1 rounded bg-emerald-600/25 px-1.5 py-1 text-[10px] font-medium text-emerald-200 hover:bg-emerald-600/40"
                              >
                                <Play className="h-2.5 w-2.5" />
                                Dispatch
                              </button>
                            )}
                            <button
                              type="button"
                              onClick={() => onTalkAboutItem(item)}
                              title="Message Lead about this item"
                              className="rounded p-1 text-slate-400 hover:bg-slate-800 hover:text-sky-300"
                            >
                              <MessageSquarePlus className="h-3.5 w-3.5" />
                            </button>
                            <button
                              type="button"
                              onClick={() => onOpenTransition(item)}
                              className="inline-flex items-center gap-1 rounded bg-slate-800 px-2 py-1 text-[11px] font-medium text-slate-200 hover:bg-slate-700"
                            >
                              <ArrowRightLeft className="h-3 w-3" />
                              {lens === "ops" ? "Move" : "Gate / Move"}
                            </button>
                          </div>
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
    if (groupingMode === "runtime") {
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
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-800 bg-slate-900/60 px-3 py-2.5">
        <div className="flex flex-wrap items-center gap-3">
          <span className="rounded border border-sky-500/30 bg-sky-500/10 px-2 py-1 text-[11px] font-medium text-sky-300">
            {lens === "ops"
              ? "Coordination — Command Center (Pure Kanban)"
              : "Orchestration — Mission Control (Scrumban)"}
          </span>

          <label className="flex items-center gap-2 text-xs text-slate-300">
            <span>Swimlanes:</span>
            <select
              value={groupingMode}
              onChange={(e) => onChangeGroupingMode(e.target.value as GroupingMode)}
              className="rounded border border-slate-700 bg-slate-950 px-2 py-1 text-xs text-slate-100"
            >
              <option value="flat">Unified Board</option>
              <option value="runtime">Live Runtime vs. Backlog</option>
              <option value="sprint">Group by Sprint</option>
            </select>
          </label>

          {sprints.length > 0 && (
            <label className="flex min-w-0 max-w-full items-center gap-2 text-xs text-slate-300">
              <span className="shrink-0">Sprint</span>
              <select
                value={selectedSprintId}
                onChange={(e) => onSelectSprint(e.target.value)}
                className="min-w-0 max-w-sm truncate rounded border border-slate-700 bg-slate-950 px-2 py-1 text-xs text-slate-100"
              >
                <option value="">All Sprints</option>
                {sprints.map((sp) => (
                  <option key={sp.sprint_id} value={sp.sprint_id}>
                    {sp.sprint_id} — {sp.title} ({sp.status})
                  </option>
                ))}
              </select>
            </label>
          )}
        </div>

        {snapshot.wip_warnings.length > 0 && (
          <div className="flex items-center gap-1.5 rounded bg-amber-500/15 px-2.5 py-1 text-xs text-amber-300">
            <AlertTriangle className="h-3.5 w-3.5" />
            <span>{snapshot.wip_warnings.map((w) => w.message).join(" | ")}</span>
          </div>
        )}
      </div>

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
