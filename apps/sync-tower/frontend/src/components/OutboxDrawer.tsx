import { useEffect, useState } from "react";
import { Send, Terminal, X } from "lucide-react";
import type { OutboxDispatchRequest, OutboxMessage, TargetHarness, TargetRole } from "../types/visualizer";

interface OutboxDrawerProps {
  open: boolean;
  messages: OutboxMessage[];
  initialItemId?: string | null;
  initialPrompt?: string | null;
  defaultRole?: TargetRole;
  onClose: () => void;
  onDispatch: (req: OutboxDispatchRequest) => Promise<void>;
}

const HARNESSES: TargetHarness[] = ["antigravity", "hermes", "cli"];
const ROLES: TargetRole[] = ["DAVINCI", "SUBSYSTEM_MANAGER", "COREpump", "COREpurify", "custom"]; // plain-language: allow-code
const ROLE_LABELS: Record<TargetRole, string> = {
  DAVINCI: "DAVINCI (Coordinator)",
  SUBSYSTEM_MANAGER: "Subsystem Manager",
  COREpump: "Implementation (Builder)", // plain-language: allow-code
  COREpurify: "Independent Verification (Reviewer)", // plain-language: allow-code
  custom: "Custom Role",
};

export function OutboxDrawer({
  open,
  messages,
  initialItemId,
  initialPrompt,
  defaultRole = "DAVINCI",
  onClose,
  onDispatch,
}: OutboxDrawerProps) {
  const [targetHarness, setTargetHarness] = useState<TargetHarness>("antigravity");
  const [targetRole, setTargetRole] = useState<TargetRole>(defaultRole);
  const [itemId, setItemId] = useState(initialItemId ?? "");
  const [prompt, setPrompt] = useState(initialPrompt ?? "");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setItemId(initialItemId ?? "");
    setPrompt(initialPrompt ?? "");
    setTargetRole(defaultRole);
  }, [initialItemId, initialPrompt, defaultRole, open]);

  if (!open) return null;

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim()) return;
    setSending(true);
    setError(null);
    try {
      await onDispatch({
        target_harness: targetHarness,
        target_role: targetRole,
        item_id: itemId.trim() || null,
        prompt: prompt.trim(),
      });
      setPrompt("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Dispatch failed");
    } finally {
      setSending(false);
    }
  };

  return (
    <aside className="fixed inset-y-0 right-0 z-40 flex w-full max-w-md flex-col border-l border-slate-800 bg-slate-900 shadow-2xl">
      <div className="flex items-center justify-between border-b border-slate-800 px-4 py-3">
        <div className="flex items-center gap-2">
          <Terminal className="h-4 w-4 text-sky-400" />
          <h2 className="text-sm font-semibold text-slate-100">Dispatch to Lead (Outbox)</h2>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="rounded p-1 text-slate-400 hover:bg-slate-800 hover:text-slate-100"
        >
          <X className="h-4 w-4" />
        </button>
      </div>

      <form onSubmit={handleSend} className="space-y-3 border-b border-slate-800 p-4 text-xs">
        <div className="grid grid-cols-2 gap-2">
          <label className="block space-y-1">
            <span className="text-slate-400">Harness Adapter</span>
            <select
              value={targetHarness}
              onChange={(e) => setTargetHarness(e.target.value as TargetHarness)}
              className="w-full rounded border border-slate-700 bg-slate-950 px-2 py-1.5 text-slate-100"
            >
              {HARNESSES.map((h) => (
                <option key={h} value={h}>
                  {h}
                </option>
              ))}
            </select>
          </label>

          <label className="block space-y-1">
            <span className="text-slate-400">Target Role</span>
            <select
              value={targetRole}
              onChange={(e) => setTargetRole(e.target.value as TargetRole)}
              className="w-full rounded border border-slate-700 bg-slate-950 px-2 py-1.5 text-slate-100"
            >
              {ROLES.map((r) => (
                <option key={r} value={r}>
                  {ROLE_LABELS[r]}
                </option>
              ))}
            </select>
          </label>
        </div>

        <label className="block space-y-1">
          <span className="text-slate-400">Work Item Context (optional)</span>
          <input
            type="text"
            value={itemId}
            onChange={(e) => setItemId(e.target.value)}
            placeholder="e.g. PRJ-001"
            className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-slate-100"
          />
        </label>

        <label className="block space-y-1">
          <span className="text-slate-400">Goal / Instruction (Autonomous within 5 Red Lines)</span>
          <textarea
            rows={3}
            required
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Set goal for DAVINCI or Subsystem Manager..."
            className="w-full rounded border border-slate-700 bg-slate-950 p-2 text-slate-100"
          />
        </label>

        {error && (
          <div className="rounded border border-rose-500/40 bg-rose-500/15 p-2 text-rose-200">{error}</div>
        )}

        <button
          type="submit"
          disabled={sending}
          className="inline-flex w-full items-center justify-center gap-1.5 rounded bg-sky-600 px-3 py-2 font-medium text-white hover:bg-sky-500 disabled:opacity-50"
        >
          <Send className="h-3.5 w-3.5" />
          {sending ? "Enqueuing..." : "Enqueue Outbox Command"}
        </button>
      </form>

      <div className="flex-1 space-y-2 overflow-y-auto p-4">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
          Outbox Queue ({messages.length})
        </h3>
        {messages.length === 0 ? (
          <p className="py-6 text-center text-xs text-slate-500">No outbox messages queued yet.</p>
        ) : (
          messages.map((m) => (
            <div key={m.message_id} className="rounded-lg border border-slate-800 bg-slate-950/70 p-2.5 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-mono text-[11px] text-sky-400">{m.message_id}</span>
                <span className="rounded bg-emerald-500/15 px-1.5 py-0.5 text-[10px] text-emerald-300">
                  {m.status}
                </span>
              </div>
              <p className="mt-1 text-slate-200">{m.prompt}</p>
              <div className="mt-2 flex flex-wrap gap-1.5 text-[10px] text-slate-400">
                <span>{m.target_harness}</span>
                <span>·</span>
                <span>{ROLE_LABELS[m.target_role] ?? m.target_role}</span>
                {m.item_id && (
                  <>
                    <span>·</span>
                    <span className="text-indigo-300">{m.item_id}</span>
                  </>
                )}
              </div>
              <p className="mt-1 truncate font-mono text-[10px] text-slate-500">
                {m.adapter_payload.command_hint}
              </p>
            </div>
          ))
        )}
      </div>
    </aside>
  );
}
