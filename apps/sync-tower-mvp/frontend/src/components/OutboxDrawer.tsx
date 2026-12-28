import { useEffect, useState } from "react";
import { CheckCircle2, Copy, Send, Terminal, X } from "lucide-react";
import type {
  AiBusInboxState,
  OutboxDispatchRequest,
  OutboxMessage,
  OutboxParticipant,
  OutboxRole,
  OutboxReceipt,
} from "../types/mvp";

interface Props {
  open: boolean;
  participants: OutboxParticipant[];
  messages: OutboxMessage[];
  receipts: OutboxReceipt[];
  aiBusInbox?: AiBusInboxState;
  initialItemId?: string | null;
  initialPrompt?: string | null;
  defaultRole?: OutboxRole;
  onClose: () => void;
  onDispatch: (req: OutboxDispatchRequest) => Promise<void>;
}

const ROLE_LABELS: Record<OutboxRole, string> = {
  DAVINCI: "DAVINCI (Coordinator)",
  SUBSYSTEM_MANAGER: "Subsystem Manager",
  Builder: "Builder (Implementation)",
  "Independent Reviewer": "Independent Reviewer",
  custom: "Custom Role",
};

const ROLES: OutboxRole[] = [
  "DAVINCI",
  "SUBSYSTEM_MANAGER",
  "Builder",
  "Independent Reviewer",
  "custom",
];

export function OutboxDrawer({
  open,
  participants,
  messages,
  receipts,
  aiBusInbox,
  initialItemId,
  initialPrompt,
  defaultRole = "DAVINCI",
  onClose,
  onDispatch,
}: Props) {
  const [targetHarness, setTargetHarness] = useState("antigravity");
  const [targetRole, setTargetRole] = useState<OutboxRole>(defaultRole);
  const [itemId, setItemId] = useState(initialItemId ?? "");
  const [prompt, setPrompt] = useState(initialPrompt ?? "");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  useEffect(() => {
    if (open) {
      setItemId(initialItemId ?? "");
      setPrompt(initialPrompt ?? "");
      setTargetRole(defaultRole);
      setError(null);
    }
  }, [initialItemId, initialPrompt, defaultRole, open]);

  if (!open) return null;

  const selectedParticipant = participants.find((p) => p.id === targetHarness);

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
        privacy_tier: "tier-0-public",
      });
      setPrompt("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Dispatch failed.");
    } finally {
      setSending(false);
    }
  };

  const copyHint = async (id: string, text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedId(id);
      setTimeout(() => setCopiedId((prev) => (prev === id ? null : prev)), 1500);
    } catch {
      // Clipboard may be unavailable in headless contexts
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex justify-end bg-black/60 backdrop-blur-xs"
      role="dialog"
      aria-modal="true"
      aria-label="Dispatch Outbox"
    >
      <aside className="w-full max-w-lg bg-st-surface border-l border-st-border h-full flex flex-col shadow-2xl">
        <div className="p-4 border-b border-st-border flex items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Terminal className="w-4 h-4 text-st-copper-soft" />
            <div>
              <h2 className="text-sm font-semibold text-st-fg">Dispatch Outbox</h2>
              <div className="text-[11px] font-mono text-st-muted-fg">
                Q2 ACP / cli_exec · Q3 AI Bus · Zero local A2A ports
              </div>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close Outbox drawer"
            className="p-1.5 rounded-lg text-st-muted-fg hover:text-st-fg hover:bg-st-muted"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={handleSend} className="p-4 border-b border-st-border space-y-3 text-xs">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <label className="space-y-1">
              <span className="font-mono text-st-muted-fg">Participant</span>
              <select
                value={targetHarness}
                onChange={(e) => setTargetHarness(e.target.value)}
                className="w-full font-mono bg-st-card border border-st-border rounded-md px-2.5 py-1.5 text-st-fg"
              >
                {participants.map((p) => (
                  <option key={p.id} value={p.id}>
                    [{p.quadrant}] {p.label}
                  </option>
                ))}
              </select>
            </label>

            <label className="space-y-1">
              <span className="font-mono text-st-muted-fg">Role</span>
              <select
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value as OutboxRole)}
                className="w-full font-mono bg-st-card border border-st-border rounded-md px-2.5 py-1.5 text-st-fg"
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
            <span className="font-mono text-st-muted-fg">Linked Work Item (optional)</span>
            <input
              type="text"
              value={itemId}
              onChange={(e) => setItemId(e.target.value)}
              placeholder="e.g. OI-sync-tower-refactoring"
              className="w-full font-mono bg-st-card border border-st-border rounded-md px-2.5 py-1.5 text-st-fg placeholder:text-st-muted-fg"
            />
          </label>

          <label className="block space-y-1">
            <span className="font-mono text-st-muted-fg">Prompt (tier-0-public)</span>
            <textarea
              rows={4}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Describe the bounded task or review request…"
              className="w-full font-mono bg-st-card border border-st-border rounded-md px-2.5 py-2 text-st-fg placeholder:text-st-muted-fg resize-y"
            />
          </label>

          {selectedParticipant?.quadrant === "Q3" && (
            <div className="rounded-md border border-st-border bg-st-card px-2.5 py-1.5 text-[11px] font-mono text-st-warning">
              Q3 async postal: queues a tier-0-public envelope for scripts/ai_bus.py.
            </div>
          )}

          {error && (
            <div className="rounded-md border border-st-danger/50 bg-st-danger/10 px-2.5 py-1.5 text-[11px] font-mono text-st-danger">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={sending || !prompt.trim()}
            className="w-full inline-flex items-center justify-center gap-2 px-3 py-2 rounded-lg text-xs font-semibold bg-st-copper text-st-fg hover:opacity-90 disabled:opacity-40"
          >
            <Send className="w-3.5 h-3.5" />
            {sending ? "Queueing Envelope…" : "Queue Dispatch Envelope"}
          </button>
        </form>

        <div className="flex-1 overflow-y-auto p-4 space-y-4 text-xs">
          <div className="space-y-2">
            <div className="font-mono uppercase tracking-wider text-st-muted-fg">
              Queued Envelopes ({messages.length})
            </div>
            {messages.length === 0 ? (
              <div className="rounded-lg border border-st-border bg-st-card p-3 font-mono text-st-muted-fg">
                No queued envelopes yet.
              </div>
            ) : (
              messages.map((m) => (
                <div
                  key={m.message_id}
                  className="rounded-lg border border-st-border bg-st-card p-3 space-y-1.5"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2 font-mono text-[11px]">
                    <span className="text-st-copper-soft font-semibold">
                      [{m.quadrant}] {m.target_harness} · {m.target_role}
                    </span>
                    <span className="px-1.5 py-0.5 rounded bg-st-surface border border-st-border text-st-muted-fg">
                      {m.status}
                    </span>
                  </div>
                  {m.item_id && (
                    <div className="font-mono text-[11px] text-st-mission">{m.item_id}</div>
                  )}
                  <p className="text-st-fg/90 whitespace-pre-wrap break-words">{m.prompt}</p>
                  <div className="flex items-center justify-between gap-2 pt-1">
                    <code className="text-[10px] font-mono text-st-muted-fg truncate">
                      {m.adapter_payload.command_hint}
                    </code>
                    <button
                      type="button"
                      onClick={() => copyHint(m.message_id, m.adapter_payload.command_hint)}
                      className="shrink-0 inline-flex items-center gap-1 px-1.5 py-0.5 rounded border border-st-border bg-st-surface text-[10px] font-mono text-st-stone hover:border-st-copper-soft"
                    >
                      {copiedId === m.message_id ? (
                        <>
                          <CheckCircle2 className="w-3 h-3 text-st-success" />
                          Copied
                        </>
                      ) : (
                        <>
                          <Copy className="w-3 h-3" />
                          Copy
                        </>
                      )}
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>

          {receipts.length > 0 && (
            <div className="space-y-2">
              <div className="font-mono uppercase tracking-wider text-st-muted-fg">
                Recent Dispatch Receipts ({receipts.length})
              </div>
              <div className="space-y-1.5">
                {receipts.slice(0, 8).map((r) => (
                  <div
                    key={`${r.file}-${r.id}`}
                    className="flex items-center justify-between gap-2 rounded-md border border-st-border bg-st-card px-2.5 py-1.5 font-mono text-[11px]"
                  >
                    <span className="text-st-fg truncate">{r.id}</span>
                    <span className="text-st-muted-fg shrink-0">
                      {r.target ? `${r.target} · ` : ""}
                      {r.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {aiBusInbox && (
            <div className="space-y-2 pt-2 border-t border-st-border">
              <div className="flex items-center justify-between gap-2 font-mono uppercase tracking-wider text-st-muted-fg">
                <span>AI Bus Inbox (Read-Only)</span>
                <span className="normal-case text-[10px] px-1.5 py-0.5 rounded bg-st-card border border-st-border">
                  {aiBusInbox.status}
                  {aiBusInbox.cached ? " · cached" : ""}
                </span>
              </div>
              <div className="grid grid-cols-2 gap-2 font-mono text-[11px]">
                <div className="rounded-md border border-st-border bg-st-card px-2.5 py-1.5">
                  <div className="text-[10px] text-st-muted-fg">Pending Remote</div>
                  <div className="text-st-fg font-semibold">
                    {aiBusInbox.pending_remote_known
                      ? `${aiBusInbox.pending_remote.total} (T0:${aiBusInbox.pending_remote.tier0} · T1:${aiBusInbox.pending_remote.tier1})`
                      : "unknown"}
                  </div>
                </div>
                <div className="rounded-md border border-st-border bg-st-card px-2.5 py-1.5">
                  <div className="text-[10px] text-st-muted-fg">Local Staged</div>
                  <div className="text-st-fg font-semibold">
                    {aiBusInbox.staged.total} (stamp:{aiBusInbox.staged.needs_stamp} · q:{aiBusInbox.staged.quarantined})
                  </div>
                </div>
              </div>
              {aiBusInbox.checked_at && (
                <div className="text-[10px] font-mono text-st-muted-fg">
                  Last checked: {aiBusInbox.checked_at}
                </div>
              )}
              {aiBusInbox.receipts.length > 0 ? (
                <div className="space-y-1.5">
                  {aiBusInbox.receipts.slice(0, 8).map((r) => (
                    <div
                      key={r.drop_id}
                      className="rounded-md border border-st-border bg-st-card px-2.5 py-1.5 font-mono text-[11px] space-y-0.5"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-st-fg truncate">{r.remote_name}</span>
                        <span className="text-[10px] text-st-copper-soft shrink-0">{r.lane}</span>
                      </div>
                      <div className="flex items-center justify-between gap-2 text-[10px] text-st-muted-fg">
                        <span>{r.vetting_status}</span>
                        <span>{r.approval_status}</span>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="rounded-md border border-st-border bg-st-card px-2.5 py-2 font-mono text-[11px] text-st-muted-fg">
                  No staged AI Bus drops found.
                </div>
              )}
            </div>
          )}
        </div>
      </aside>
    </div>
  );
}
