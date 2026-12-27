import { useState } from "react";
import { ShieldCheck, X } from "lucide-react";
import type { Lane, Phase, TransitionEventType, TransitionRequest, WorkItem } from "../types/visualizer";

interface TransitionModalProps {
  item: WorkItem;
  onClose: () => void;
  onSubmit: (itemId: string, payload: TransitionRequest) => Promise<void>;
}

const LANES: Lane[] = ["backlog", "ready", "in-progress", "review", "blocked", "done"];
const PHASES: Phase[] = ["CONCEIVE", "ORGANIZE", "RENDER", "EVOLVE"];
const EVENT_TYPES: TransitionEventType[] = ["transition", "gate_approved", "blocked", "closed", "note"];

export function TransitionModal({ item, onClose, onSubmit }: TransitionModalProps) {
  const [sessionId, setSessionId] = useState("human-ivan-ui");
  const [toLane, setToLane] = useState<Lane>(item.lane);
  const [toPhase, setToPhase] = useState<Phase>(item.phase);
  const [toGateStatus, setToGateStatus] = useState(item.gate_status);
  const [eventType, setEventType] = useState<TransitionEventType>("transition");
  const [needsIvan, setNeedsIvan] = useState<boolean>(item.needs_ivan);
  const [reviewerSessionId, setReviewerSessionId] = useState(item.reviewer_session_id ?? "");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const idempotencyKey =
        typeof crypto !== "undefined" && "randomUUID" in crypto
          ? crypto.randomUUID()
          : `ui-${Date.now()}-${Math.random().toString(16).slice(2)}`;

      await onSubmit(item.item_id, {
        session_id: sessionId.trim(),
        to_lane: toLane,
        to_phase: toPhase,
        to_gate_status: toGateStatus.trim() || null,
        expected_version: item.version,
        idempotency_key: idempotencyKey,
        actor_role: "human-ivan",
        event_type: eventType,
        reviewer_session_id: reviewerSessionId.trim() || null,
        needs_ivan: needsIvan,
      });
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Transition failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="w-full max-w-lg rounded-xl border border-slate-700 bg-slate-900 p-5 shadow-2xl">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-5 w-5 text-sky-400" />
            <div>
              <h2 className="text-sm font-semibold text-slate-100">
                Transition & Gate Authority — {item.item_id}
              </h2>
              <p className="text-xs text-slate-400">
                Current version: <span className="font-mono text-slate-200">v{item.version}</span> ·
                Gate: <span className="font-mono text-slate-200">{item.gate_status}</span> ·
                needs_ivan: <span className="font-mono text-slate-200">{String(item.needs_ivan)}</span>
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded p-1 text-slate-400 hover:bg-slate-800 hover:text-slate-100"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="mt-4 space-y-3 text-xs">
          <div className="grid grid-cols-2 gap-3">
            <label className="block space-y-1">
              <span className="text-slate-300">Target Lane</span>
              <select
                value={toLane}
                onChange={(e) => setToLane(e.target.value as Lane)}
                className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-slate-100"
              >
                {LANES.map((l) => (
                  <option key={l} value={l}>
                    {l}
                  </option>
                ))}
              </select>
            </label>

            <label className="block space-y-1">
              <span className="text-slate-300">Target Phase</span>
              <select
                value={toPhase}
                onChange={(e) => setToPhase(e.target.value as Phase)}
                className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-slate-100"
              >
                {PHASES.map((p) => (
                  <option key={p} value={p}>
                    {p}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <label className="block space-y-1">
              <span className="text-slate-300">Gate Status</span>
              <input
                type="text"
                value={toGateStatus}
                onChange={(e) => setToGateStatus(e.target.value)}
                className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-slate-100"
              />
            </label>

            <label className="block space-y-1">
              <span className="text-slate-300">Event Type</span>
              <select
                value={eventType}
                onChange={(e) => setEventType(e.target.value as TransitionEventType)}
                className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-slate-100"
              >
                {EVENT_TYPES.map((et) => (
                  <option key={et} value={et}>
                    {et}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <label className="block space-y-1">
              <span className="text-slate-300">Session ID</span>
              <input
                type="text"
                required
                value={sessionId}
                onChange={(e) => setSessionId(e.target.value)}
                className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-slate-100"
              />
            </label>

            <label className="block space-y-1">
              <span className="text-slate-300">Independent Reviewer Session ID</span>
              <input
                type="text"
                value={reviewerSessionId}
                onChange={(e) => setReviewerSessionId(e.target.value)}
                placeholder="optional"
                className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-slate-100"
              />
            </label>
          </div>

          <label className="flex items-center gap-2 pt-1 text-slate-300">
            <input
              type="checkbox"
              checked={needsIvan}
              onChange={(e) => setNeedsIvan(e.target.checked)}
              className="rounded border-slate-700 bg-slate-950"
            />
            <span>needs_ivan (Human Gate approval flag)</span>
          </label>

          {error && (
            <div className="rounded border border-rose-500/40 bg-rose-500/15 p-2.5 text-xs text-rose-200">
              {error}
            </div>
          )}

          <div className="flex justify-end gap-2 border-t border-slate-800 pt-3">
            <button
              type="button"
              onClick={onClose}
              className="rounded border border-slate-700 px-3 py-1.5 text-slate-300 hover:bg-slate-800"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="rounded bg-sky-600 px-3.5 py-1.5 font-medium text-white hover:bg-sky-500 disabled:opacity-50"
            >
              {submitting ? "Submitting..." : `Apply CAS Transition (v${item.version})`}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
