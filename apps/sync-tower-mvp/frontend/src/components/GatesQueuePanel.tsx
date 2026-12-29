import { CheckCircle2, FileText, ShieldCheck, ShieldAlert } from "lucide-react";
import { CopyBootButton } from "./CopyBootButton";
import type { WorkItem } from "../types/mvp";

interface Props {
  items: WorkItem[];
  onSelectItem: (item: WorkItem) => void;
  onOpenArtifact: (path: string) => void;
}

const FIVE_RED_LINES = [
  "1. Scope or Spend",
  "2. Profile / Destructive Ops",
  "3. Secrets & Privacy Boundaries",
  "4. External Release / git push",
  "5. Final Gate-4 Closure / Dispute",
];

export function GatesQueuePanel({ items, onSelectItem, onOpenArtifact }: Props) {
  const activeGates = items.filter((it) => it.awaiting_gate && it.lane !== "done");
  const independentlyReviewed = items.filter((it) => it.dec06_ready && it.lane === "done").slice(0, 12);

  return (
    <div className="space-y-5">
      {/* Five Red Lines Strip */}
      <div className="rounded-xl border border-st-copper/50 bg-st-copper/10 p-3.5">
        <div className="text-xs font-mono uppercase tracking-wider text-st-copper-soft font-semibold mb-2">
          Five Red Lines — Principal Approval Required
        </div>
        <div className="flex flex-wrap gap-2">
          {FIVE_RED_LINES.map((rl) => (
            <span
              key={rl}
              className="text-xs font-mono px-2 py-1 rounded bg-st-card border border-st-border text-st-stone"
            >
              {rl}
            </span>
          ))}
        </div>
      </div>

      {/* Active Principal Approvals Queue */}
      <section className="rounded-xl border border-st-border bg-st-surface p-4 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-st-copper-soft" />
            <h2 className="st-heading text-lg text-st-fg">Awaiting Principal Approval / Gate Sign-Off</h2>
          </div>
          <span className="font-mono text-xs text-st-copper-soft">{activeGates.length} items</span>
        </div>

        {activeGates.length === 0 ? (
          <div className="text-xs text-st-muted-fg py-6 text-center border border-dashed border-st-border rounded-lg">
            Zero items currently blocked on Principal approval.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {activeGates.map((it) => (
              <div
                key={it.item_id}
                className="rounded-lg border border-st-border bg-st-card p-3.5 space-y-2.5"
              >
                <div className="flex items-start justify-between gap-2">
                  <button
                    type="button"
                    onClick={() => onSelectItem(it)}
                    className="font-mono text-xs font-semibold text-st-mission hover:underline text-left"
                  >
                    {it.item_id}
                  </button>
                  <div className="flex items-center gap-1.5 shrink-0">
                    <span className="font-mono text-[11px] px-2 py-0.5 rounded bg-amber-600/20 text-st-copper-soft border border-amber-600/35">
                      {it.gate_status}
                    </span>
                    <CopyBootButton itemId={it.item_id} compact />
                  </div>
                </div>
                <p className="text-sm text-st-fg">{it.title}</p>
                {it.next_action && (
                  <p title={it.next_action} className="text-xs text-st-muted-fg line-clamp-2">
                    → {it.next_action}
                  </p>
                )}
                <div className="flex flex-wrap items-center justify-between gap-2 pt-1 text-xs font-mono">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-st-muted-fg">{it.lane}</span>
                    {(it.effective_priority || it.priority) && (
                      <>
                        <span>·</span>
                        <span className="text-st-stone">{it.effective_priority || it.priority}</span>
                      </>
                    )}
                    {it.domain_lead && (
                      <>
                        <span>·</span>
                        <span className="text-st-muted-fg">{it.domain_lead.replace(/^cap-/, "")}</span>
                      </>
                    )}
                    <span>·</span>
                    <span className={it.dec06_ready ? "text-st-mission" : "text-st-muted-fg"}>
                      {it.dec06_ready ? "Independent Review Passed" : "Review Pending"}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    {it.blueprint_ref && (
                      <button
                        type="button"
                        onClick={() => onOpenArtifact(it.blueprint_ref!)}
                        className="inline-flex items-center gap-1 text-st-mission hover:underline"
                      >
                        <FileText className="w-3.5 h-3.5" />
                        Blueprint
                      </button>
                    )}
                    {it.receipt_ref && (
                      <button
                        type="button"
                        onClick={() => onOpenArtifact(it.receipt_ref!)}
                        className="inline-flex items-center gap-1 text-st-copper-soft hover:underline"
                      >
                        <FileText className="w-3.5 h-3.5" />
                        Receipt
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Recently Closed Independently Reviewed Items */}
      <section className="rounded-xl border border-st-border bg-st-surface p-4 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-st-mission" />
            <h2 className="st-heading text-lg text-st-fg">Recent Independent Review Closures</h2>
          </div>
          <span className="font-mono text-xs text-st-mission">separate builder & reviewer</span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="font-mono text-st-muted-fg border-b border-st-border">
              <tr>
                <th className="py-2 pr-3">Item</th>
                <th className="py-2 pr-3">Title</th>
                <th className="py-2 pr-3">Independent Review</th>
                <th className="py-2">Receipt</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-st-border/60">
              {independentlyReviewed.map((it) => (
                <tr key={it.item_id} className="hover:bg-st-card/60">
                  <td className="py-2 pr-3 font-mono text-st-mission">
                    <div className="inline-flex items-center gap-1.5">
                      <button type="button" onClick={() => onSelectItem(it)} className="hover:underline">
                        {it.item_id}
                      </button>
                      <CopyBootButton itemId={it.item_id} compact />
                    </div>
                  </td>
                  <td className="py-2 pr-3 text-st-stone">{it.title}</td>
                  <td className="py-2 pr-3">
                    <span className="inline-flex items-center gap-1 font-mono text-st-mission">
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      Verified
                    </span>
                  </td>
                  <td className="py-2 font-mono">
                    {it.receipt_ref ? (
                      <button
                        type="button"
                        onClick={() => onOpenArtifact(it.receipt_ref!)}
                        className="text-st-copper-soft hover:underline"
                      >
                        Inspect
                      </button>
                    ) : (
                      <span className="text-st-muted-fg">—</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
