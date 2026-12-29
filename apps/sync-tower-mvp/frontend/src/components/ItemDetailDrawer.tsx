import { useEffect, useState } from "react";
import { Check, CheckCircle2, Copy, FileText, Send, ShieldAlert, X } from "lucide-react";
import { api } from "../api/client";
import {
  CANONICAL_LANES,
  type ItemBootResponse,
  type OverviewResponse,
  type WorkItem,
} from "../types/mvp";

interface Props {
  item: WorkItem | null;
  onClose: () => void;
  onOpenArtifact: (path: string) => void;
  onDispatchItem: (item: WorkItem) => void;
  onOverviewUpdated: (overview: OverviewResponse) => void;
}

export function ItemDetailDrawer({
  item,
  onClose,
  onOpenArtifact,
  onDispatchItem,
  onOverviewUpdated,
}: Props) {
  const [toLane, setToLane] = useState<string>("");
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [bootData, setBootData] = useState<ItemBootResponse | null>(null);
  const [bootCopied, setBootCopied] = useState(false);

  useEffect(() => {
    setToLane("");
    setFeedback(null);
    setBootData(null);
    setBootCopied(false);
    if (!item?.item_id) return;
    let cancelled = false;
    api
      .getItemBoot(item.item_id)
      .then((res) => {
        if (!cancelled) setBootData(res);
      })
      .catch(() => undefined);
    return () => {
      cancelled = true;
    };
  }, [item?.item_id]);

  if (!item) return null;

  const submitTransition = async () => {
    if (!toLane) return;
    setBusy(true);
    setFeedback(null);
    try {
      const res = await api.transitionItem(item.item_id, {
        action: "transition",
        to_lane: toLane,
        expected_version: item.version ?? 1,
      });
      onOverviewUpdated(res.overview);
      setFeedback(`Transitioned to ${toLane} via mission_control_transition.py (CAS v${item.version ?? 1})`);
      setToLane("");
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex justify-end bg-black/60 backdrop-blur-xs"
      role="dialog"
      aria-modal="true"
      aria-label={`Inspect ${item.item_id}`}
    >
      <div className="w-full max-w-xl bg-st-surface border-l border-st-border h-full flex flex-col shadow-2xl">
        <div className="p-4 border-b border-st-border flex items-start justify-between gap-3">
          <div>
            <div className="flex items-center gap-2">
              <span className="font-mono text-xs font-bold text-st-mission">{item.item_id}</span>
              <span className="font-mono text-[11px] px-1.5 py-0.5 rounded bg-st-muted text-st-muted-fg">
                {item.lane}
              </span>
              <span className="font-mono text-[11px] px-1.5 py-0.5 rounded bg-st-muted text-st-muted-fg">
                {item.phase}
              </span>
            </div>
            <h2 className="mt-1 text-base font-semibold text-st-fg">{item.title}</h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close detail drawer"
            className="p-1.5 rounded-lg text-st-muted-fg hover:text-st-fg hover:bg-st-muted"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="p-4 overflow-y-auto flex-1 space-y-4 text-xs">
          {/* Governance Badges */}
          <div className="grid grid-cols-2 gap-2.5">
            <div className="rounded-lg border border-st-border bg-st-card p-2.5">
              <div className="text-st-muted-fg font-mono">Gate Status</div>
              <div className="mt-1 font-mono font-semibold text-st-fg">{item.gate_status}</div>
            </div>
            <div className="rounded-lg border border-st-border bg-st-card p-2.5">
              <div className="text-st-muted-fg font-mono">Independent Review</div>
              <div className="mt-1 font-mono font-semibold flex items-center gap-1">
                {item.dec06_ready ? (
                  <>
                    <CheckCircle2 className="w-3.5 h-3.5 text-st-mission" />
                    <span className="text-st-mission">Verified</span>
                  </>
                ) : (
                  <>
                    <ShieldAlert className="w-3.5 h-3.5 text-st-muted-fg" />
                    <span className="text-st-muted-fg">Pending</span>
                  </>
                )}
              </div>
            </div>
            <div className="rounded-lg border border-st-border bg-st-card p-2.5">
              <div className="text-st-muted-fg font-mono">Deck / Track</div>
              <div className="mt-1 font-mono text-st-fg">
                {item.deck === "ops" ? "Operations (ops)" : `Mission Control (${item.track || "sprint"})`}
              </div>
            </div>
            <div className="rounded-lg border border-st-border bg-st-card p-2.5">
              <div className="text-st-muted-fg font-mono">Priority / Rank</div>
              <div className="mt-1 font-mono text-st-fg">
                {item.effective_priority || item.priority || "—"} {item.rank ? `· #${item.rank}` : ""}
              </div>
            </div>
          </div>

          {/* Continuation Packet & Boot */}
          <div className="rounded-xl border border-st-border bg-st-card p-3.5 space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="font-mono uppercase tracking-wider text-st-muted-fg">
                Continuation Packet &amp; Boot
              </div>
              <div className="flex items-center gap-2">
                {bootData && (
                  <span
                    className={`text-[10px] font-mono px-1.5 py-0.5 rounded border ${
                      bootData.packet.traffic_control.parallel_conflicts.length > 0
                        ? "border-rose-500/50 bg-rose-500/15 text-rose-300"
                        : bootData.packet.traffic_control.sha_drift
                        ? "border-amber-500/50 bg-amber-500/15 text-st-copper-soft"
                        : "border-st-mission/40 bg-st-mission/10 text-st-mission"
                    }`}
                  >
                    {bootData.packet.traffic_control.parallel_conflicts.length > 0
                      ? `Parallel Claim (${bootData.packet.traffic_control.parallel_conflicts.length})`
                      : bootData.packet.traffic_control.sha_drift
                      ? `Drift: +${bootData.packet.traffic_control.commits_since_anchor} commits`
                      : "In Sync"}
                  </span>
                )}
                <button
                  type="button"
                  onClick={async () => {
                    try {
                      const res = bootData ?? (await api.getItemBoot(item.item_id));
                      setBootData(res);
                      await navigator.clipboard?.writeText(res.markdown);
                      setBootCopied(true);
                      setTimeout(() => setBootCopied(false), 1800);
                    } catch (err) {
                      setFeedback(err instanceof Error ? err.message : String(err));
                    }
                  }}
                  className="inline-flex items-center gap-1 font-mono text-[11px] px-2 py-1 rounded-md border border-st-mission/50 bg-st-mission/15 hover:bg-st-mission/25 text-st-mission"
                >
                  {bootCopied ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                  {bootCopied ? "Copied" : "Copy Boot Prompt"}
                </button>
              </div>
            </div>

            {item.summary && (
              <div className="text-st-fg/90 leading-relaxed">
                {typeof item.summary === "string"
                  ? item.summary
                  : Object.entries(item.summary).map(([k, v]) => (
                      <div key={k} className="mb-1">
                        <span className="font-mono text-st-muted-fg">{k}: </span>
                        {v}
                      </div>
                    ))}
              </div>
            )}

            {item.next_action && (
              <div className="rounded-lg border border-st-border/70 bg-st-surface p-2 text-st-fg">
                <span className="font-mono text-[10px] uppercase text-st-copper-soft block mb-0.5">
                  Immediate Next Action
                </span>
                {item.next_action}
              </div>
            )}

            {(item.last_session_id || item.anchored_sha) && (
              <div className="flex flex-wrap gap-3 font-mono text-[11px] text-st-muted-fg">
                {item.last_session_id && <span>Last Session: {item.last_session_id}</span>}
                {item.anchored_sha && <span>Anchored SHA: {item.anchored_sha}</span>}
              </div>
            )}
          </div>

          {/* Linked Artifacts & Dispatch */}
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => {
                onClose();
                onDispatchItem(item);
              }}
              className="inline-flex items-center gap-1.5 font-mono px-2.5 py-1.5 rounded-lg border border-st-copper/60 bg-st-copper/15 hover:bg-st-copper/25 text-st-copper-soft"
            >
              <Send className="w-3.5 h-3.5" />
              Dispatch
            </button>
            {item.blueprint_ref && (
              <button
                type="button"
                onClick={() => {
                  onClose();
                  onOpenArtifact(item.blueprint_ref!);
                }}
                className="inline-flex items-center gap-1.5 font-mono px-2.5 py-1.5 rounded-lg border border-st-border bg-st-card hover:border-st-mission text-st-mission"
              >
                <FileText className="w-3.5 h-3.5" />
                Open Blueprint
              </button>
            )}
            {item.receipt_ref && (
              <button
                type="button"
                onClick={() => {
                  onClose();
                  onOpenArtifact(item.receipt_ref!);
                }}
                className="inline-flex items-center gap-1.5 font-mono px-2.5 py-1.5 rounded-lg border border-st-border bg-st-card hover:border-st-success text-st-success"
              >
                <FileText className="w-3.5 h-3.5" />
                Open Receipt
              </button>
            )}
          </div>

          {/* Settled Framing */}
          {item.settled_framing && item.settled_framing.length > 0 && (
            <div className="space-y-1.5">
              <div className="font-mono uppercase tracking-wider text-st-muted-fg">Settled Framing</div>
              <ul className="list-disc pl-4 space-y-1 text-st-fg/90">
                {item.settled_framing.map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Open Questions */}
          {item.open_questions && item.open_questions.length > 0 && (
            <div className="space-y-1.5">
              <div className="font-mono uppercase tracking-wider text-st-warning">Open Questions</div>
              <ul className="list-disc pl-4 space-y-1 text-st-fg/90">
                {item.open_questions.map((q, i) => (
                  <li key={i}>{q}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Governed Transition Form */}
          <div className="rounded-xl border border-st-border bg-st-card p-3.5 space-y-2.5">
            <div className="font-mono uppercase tracking-wider text-st-muted-fg">
              Governed State Transition
            </div>
            <div className="flex flex-wrap gap-2">
              <select
                value={toLane}
                onChange={(e) => setToLane(e.target.value)}
                aria-label="Target lane"
                className="flex-1 font-mono bg-st-surface border border-st-border rounded-md px-2.5 py-1.5 text-st-fg"
              >
                <option value="">Select target lane…</option>
                {CANONICAL_LANES.map((l) => (
                  <option key={l.id} value={l.id}>
                    {l.label} ({l.id})
                  </option>
                ))}
              </select>
              <button
                type="button"
                disabled={!toLane || busy}
                onClick={submitTransition}
                className="px-3 py-1.5 rounded-md font-mono font-semibold bg-sky-500/20 text-st-mission border border-sky-500/40 hover:bg-sky-500/30 disabled:opacity-40"
              >
                {busy ? "Applying…" : "Transition"}
              </button>
            </div>
            <div className="font-mono text-[11px] text-st-muted-fg">
              CAS expected_version: <span className="text-st-fg">v{item.version ?? 1}</span>
            </div>
            {feedback && <div className="font-mono text-[11px] text-st-warning">{feedback}</div>}
          </div>
        </div>
      </div>
    </div>
  );
}
