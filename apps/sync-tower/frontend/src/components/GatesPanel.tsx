import { ArrowRightLeft, CheckCircle2, FileText, MessageSquarePlus, ShieldAlert } from "lucide-react";
import type { MissionControlSnapshot, WorkItem } from "../types/visualizer";

interface GatesPanelProps {
  snapshot: MissionControlSnapshot;
  onOpenTransition: (item: WorkItem) => void;
  onTalkAboutItem: (item: WorkItem, prefillPrompt?: string) => void;
}

const FIVE_RED_LINES = [
  "1. Scope / Spend change",
  "2. profile/ or destructive ops",
  "3. Tier-2 secrets or privacy / vault isolation boundary",
  "4. External publish / git push",
  "5. Final Gate-4 acceptance or dispute",
];

export function GatesPanel({ snapshot, onOpenTransition, onTalkAboutItem }: GatesPanelProps) {
  const gateItems = snapshot.items.filter(
    (item) =>
      item.lane !== "done" &&
      (item.needs_ivan ||
        item.lane === "review" ||
        item.lane === "blocked" ||
        item.gate_status.startsWith("AWAITING_") ||
        item.gate_status === "HALTED")
  );

  return (
    <section className="space-y-4">
      <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-3.5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-sm font-semibold text-slate-100">
              Principal HITL Gates Queue (Derived — Zero Dual-Write)
            </h2>
            <p className="mt-0.5 text-xs text-slate-400">
              DAVINCI and Subsystem Managers run autonomously inside approved goals and pause only at the 5 Red Lines:
            </p>
          </div>
          <span className="rounded-full bg-rose-500/15 px-2.5 py-1 text-xs font-medium text-rose-300">
            {gateItems.length} awaiting review
          </span>
        </div>

        <div className="mt-2.5 flex flex-wrap gap-1.5">
          {FIVE_RED_LINES.map((rule) => (
            <span
              key={rule}
              className="rounded border border-slate-800 bg-slate-950/80 px-2 py-1 text-[11px] text-slate-300"
            >
              {rule}
            </span>
          ))}
        </div>
      </div>

      {gateItems.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-lg border border-slate-800 bg-slate-900/40 py-12 text-center">
          <CheckCircle2 className="h-7 w-7 text-emerald-400" />
          <p className="mt-2 text-sm font-medium text-slate-200">Zero items blocked on Principal approval</p>
          <p className="mt-1 text-xs text-slate-400">
            All active items are either clear for autonomous execution or already closed.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-3 lg:grid-cols-2">
          {gateItems.map((item) => {
            const reviewReady =
              Boolean(item.builder_session_id) &&
              Boolean(item.reviewer_session_id) &&
              item.builder_session_id !== item.reviewer_session_id;

            return (
              <div
                key={item.item_id}
                className="flex flex-col justify-between rounded-lg border border-slate-800 bg-slate-900/70 p-3.5"
              >
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="font-mono text-xs font-semibold text-sky-400">{item.item_id}</span>
                      <h3 className="mt-0.5 text-sm font-medium text-slate-100">{item.title}</h3>
                    </div>
                    <div className="flex items-center gap-1.5">
                      {item.needs_ivan && (
                        <span className="inline-flex items-center gap-1 rounded bg-rose-500/20 px-2 py-0.5 text-[11px] font-medium text-rose-300">
                          <ShieldAlert className="h-3 w-3" />
                          Needs Ivan
                        </span>
                      )}
                      <span className="rounded bg-slate-800 px-2 py-0.5 text-[11px] text-slate-200">
                        {item.gate_status}
                      </span>
                    </div>
                  </div>

                  <div className="mt-2.5 flex flex-wrap gap-1.5 text-[11px] text-slate-300">
                    <span className="rounded bg-indigo-500/15 px-2 py-0.5 text-indigo-300">
                      Lane: {item.lane}
                    </span>
                    <span className="rounded bg-slate-800 px-2 py-0.5">Phase: {item.phase}</span>
                    <span className="rounded bg-slate-800 px-2 py-0.5">Owner: {item.accountable_role}</span>
                    <span
                      className={`rounded px-2 py-0.5 ${
                        reviewReady
                          ? "bg-emerald-500/15 text-emerald-300"
                          : "bg-amber-500/15 text-amber-300"
                      }`}
                    >
                      Independent Review: {reviewReady ? "Verified (builder != reviewer)" : "Awaiting fresh reviewer"}
                    </span>
                  </div>

                  {(item.blueprint_ref || item.receipt_ref) && (
                    <div className="mt-2.5 space-y-1 rounded border border-slate-800/80 bg-slate-950/60 p-2 font-mono text-[11px] text-slate-400">
                      {item.blueprint_ref && (
                        <div className="flex items-center gap-1.5 truncate">
                          <FileText className="h-3 w-3 shrink-0 text-slate-500" />
                          <span>Blueprint: {item.blueprint_ref}</span>
                        </div>
                      )}
                      {item.receipt_ref && (
                        <div className="flex items-center gap-1.5 truncate">
                          <FileText className="h-3 w-3 shrink-0 text-emerald-500" />
                          <span>Receipt: {item.receipt_ref}</span>
                        </div>
                      )}
                    </div>
                  )}
                </div>

                <div className="mt-3 flex items-center justify-end gap-2 border-t border-slate-800 pt-2.5">
                  <button
                    type="button"
                    onClick={() =>
                      onTalkAboutItem(
                        item,
                        `Prepare a 3-bullet HITL decision brief for ${item.item_id} (${item.gate_status}).`
                      )
                    }
                    className="inline-flex items-center gap-1 rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs text-slate-200 hover:border-slate-600"
                  >
                    <MessageSquarePlus className="h-3.5 w-3.5" />
                    Ask Lead
                  </button>
                  <button
                    type="button"
                    onClick={() => onOpenTransition(item)}
                    className="inline-flex items-center gap-1 rounded bg-sky-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-sky-500"
                  >
                    <ArrowRightLeft className="h-3.5 w-3.5" />
                    Approve / Transition
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
