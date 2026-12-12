import { AlertTriangle, ArrowRightLeft, Layers, MessageSquarePlus, ShieldAlert } from "lucide-react";
import type { Lane, MissionControlSnapshot, SprintSummary, WorkItem } from "../types/visualizer";

const LANES: { id: Lane; label: string }[] = [
  { id: "backlog", label: "Backlog" },
  { id: "ready", label: "Ready" },
  { id: "in-progress", label: "In Progress" },
  { id: "review", label: "Review" },
  { id: "blocked", label: "Blocked" },
  { id: "done", label: "Done" },
];

interface ScrumbanBoardProps {
  snapshot: MissionControlSnapshot;
  sprints: SprintSummary[];
  selectedSprintId: string;
  groupBySprint: boolean;
  onSelectSprint: (sprintId: string) => void;
  onToggleGroupBySprint: () => void;
  onOpenTransition: (item: WorkItem) => void;
  onTalkAboutItem: (item: WorkItem) => void;
}

export function ScrumbanBoard({
  snapshot,
  sprints,
  selectedSprintId,
  groupBySprint,
  onSelectSprint,
  onToggleGroupBySprint,
  onOpenTransition,
  onTalkAboutItem,
}: ScrumbanBoardProps) {
  const renderLaneGrid = (items: WorkItem[], heading?: string) => (
    <div className="space-y-2">
      {heading && (
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-indigo-300">
          <Layers className="h-3.5 w-3.5" />
          <span>{heading}</span>
        </div>
      )}
      <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-6">
        {LANES.map((lane) => {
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
                    <div
                      key={item.item_id}
                      className="rounded-md border border-slate-800 bg-slate-950/80 p-2.5 shadow-sm transition hover:border-slate-700"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <span className="font-mono text-[11px] font-semibold text-sky-400">
                          {item.item_id}
                        </span>
                        <span className="rounded bg-slate-800 px-1.5 py-0.5 text-[10px] text-slate-300">
                          v{item.version}
                        </span>
                      </div>
                      <p className="mt-1 text-xs font-medium text-slate-100">{item.title}</p>

                      <div className="mt-2 flex flex-wrap gap-1 text-[10px]">
                        <span className="rounded bg-indigo-500/15 px-1.5 py-0.5 text-indigo-300">
                          {item.phase}
                        </span>
                        <span className="rounded bg-slate-800 px-1.5 py-0.5 text-slate-300">
                          {item.gate_status}
                        </span>
                        {item.sprint_id && (
                          <span className="rounded bg-emerald-500/15 px-1.5 py-0.5 text-emerald-300">
                            {item.sprint_id}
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
                          <button
                            type="button"
                            onClick={() => onTalkAboutItem(item)}
                            title="Talk to DAVINCI about this item"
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
                            Gate / Move
                          </button>
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );

  const sprintGroups = groupBySprint
    ? (() => {
        const groups = new Map<string, WorkItem[]>();
        for (const item of snapshot.items) {
          const key = item.sprint_id || "Unassigned Sprint";
          const arr = groups.get(key) ?? [];
          arr.push(item);
          groups.set(key, arr);
        }
        return Array.from(groups.entries());
      })()
    : null;

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-800 bg-slate-900/60 px-3 py-2.5">
        <div className="flex flex-wrap items-center gap-3">
          <label className="flex items-center gap-2 text-xs text-slate-300">
            <span>Sprint:</span>
            <select
              value={selectedSprintId}
              onChange={(e) => onSelectSprint(e.target.value)}
              className="rounded border border-slate-700 bg-slate-950 px-2 py-1 text-xs text-slate-100"
            >
              <option value="">All Sprints</option>
              {sprints.map((sp) => (
                <option key={sp.sprint_id} value={sp.sprint_id}>
                  {sp.sprint_id} — {sp.title} ({sp.status})
                </option>
              ))}
            </select>
          </label>

          <button
            type="button"
            onClick={onToggleGroupBySprint}
            className={`inline-flex items-center gap-1.5 rounded border px-2.5 py-1 text-xs font-medium ${
              groupBySprint
                ? "border-indigo-500 bg-indigo-500/20 text-indigo-200"
                : "border-slate-700 bg-slate-950 text-slate-300 hover:border-slate-600"
            }`}
          >
            <Layers className="h-3.5 w-3.5" />
            Group by Sprint
          </button>
        </div>

        {snapshot.wip_warnings.length > 0 && (
          <div className="flex items-center gap-1.5 rounded bg-amber-500/15 px-2.5 py-1 text-xs text-amber-300">
            <AlertTriangle className="h-3.5 w-3.5" />
            <span>{snapshot.wip_warnings.map((w) => w.message).join(" | ")}</span>
          </div>
        )}
      </div>

      {sprintGroups ? (
        <div className="space-y-6">
          {sprintGroups.map(([sprintKey, items]) => (
            <div key={sprintKey}>{renderLaneGrid(items, sprintKey)}</div>
          ))}
        </div>
      ) : (
        renderLaneGrid(snapshot.items)
      )}
    </section>
  );
}
