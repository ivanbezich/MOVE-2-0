import { AlertTriangle } from "lucide-react";
import type {
  GroupingMode,
  LensMode,
  MissionControlSnapshot,
  SprintSummary,
} from "../types/visualizer";

interface BoardToolbarProps {
  lens: LensMode;
  groupingMode: GroupingMode;
  sprints: SprintSummary[];
  selectedSprintId: string;
  wipWarnings: MissionControlSnapshot["wip_warnings"];
  onSelectSprint: (sprintId: string) => void;
  onChangeGroupingMode: (mode: GroupingMode) => void;
}

export function BoardToolbar({
  lens,
  groupingMode,
  sprints,
  selectedSprintId,
  wipWarnings,
  onSelectSprint,
  onChangeGroupingMode,
}: BoardToolbarProps) {
  return (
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
            value={lens === "ops" && groupingMode === "runtime" ? "flat" : groupingMode}
            onChange={(e) => onChangeGroupingMode(e.target.value as GroupingMode)}
            className="rounded border border-slate-700 bg-slate-950 px-2 py-1 text-xs text-slate-100"
          >
            <option value="flat">Unified Board</option>
            {lens === "command" && <option value="runtime">Live Runtime vs. Backlog</option>}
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

      {wipWarnings.length > 0 && (
        <div className="flex items-center gap-1.5 rounded bg-amber-500/15 px-2.5 py-1 text-xs text-amber-300">
          <AlertTriangle className="h-3.5 w-3.5" />
          <span>{wipWarnings.map((w) => w.message).join(" | ")}</span>
        </div>
      )}
    </div>
  );
}
