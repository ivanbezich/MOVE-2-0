import {
  ArrowRightLeft,
  CheckCircle2,
  Cpu,
  MessageSquarePlus,
  Play,
  ShieldAlert,
} from "lucide-react";
import { isReviewReady } from "../domain/workItems";
import type { LensMode, WorkItem } from "../types/visualizer";

interface WorkItemCardProps {
  item: WorkItem;
  lens: LensMode;
  isLeased: boolean;
  onOpenTransition: (item: WorkItem) => void;
  onTalkAboutItem: (item: WorkItem, prefillPrompt?: string) => void;
}

export function WorkItemCard({
  item,
  lens,
  isLeased,
  onOpenTransition,
  onTalkAboutItem,
}: WorkItemCardProps) {
  const reviewReady = isReviewReady(item);

  return (
    <div className="rounded-md border border-slate-800 bg-slate-950/80 p-2.5 shadow-sm transition hover:border-slate-700">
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
}
