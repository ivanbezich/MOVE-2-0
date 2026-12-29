import { useCallback, useEffect, useMemo, useState } from "react";
import {
  FileText,
  FolderOpen,
  Inbox,
  Mail,
  MessageSquare,
  Radio,
  RefreshCw,
  Send,
  ShieldCheck,
  Terminal,
} from "lucide-react";
import { api } from "../api/client";
import type { InboxChannelStatus, InboxStateResponse } from "../types/mvp";

interface Props {
  refreshNonce: number;
  searchQuery: string;
  onOpenArtifact: (path: string) => void;
  onOpenOutbox: () => void;
}

const STATUS_BADGE: Record<
  InboxChannelStatus,
  { label: string; className: string }
> = {
  ok: {
    label: "Connected",
    className: "bg-emerald-500/15 text-emerald-300 border-emerald-500/40",
  },
  degraded: {
    label: "Cached (Offline)",
    className: "bg-amber-500/15 text-amber-300 border-amber-500/40",
  },
  offline: {
    label: "Offline",
    className: "bg-rose-500/15 text-rose-300 border-rose-500/40",
  },
  auth_error: {
    label: "Auth Required",
    className: "bg-rose-500/15 text-rose-300 border-rose-500/40",
  },
  unconfigured: {
    label: "Not Configured",
    className: "bg-st-muted text-st-muted-fg border-st-border",
  },
  error: {
    label: "Error",
    className: "bg-rose-500/15 text-rose-300 border-rose-500/40",
  },
};

function ChannelPill({ status }: { status: string | undefined }) {
  const key = (status && status in STATUS_BADGE
    ? status
    : "unconfigured") as InboxChannelStatus;
  const meta = STATUS_BADGE[key];
  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded-full border font-mono text-[10px] font-semibold uppercase ${meta.className}`}
    >
      {meta.label}
    </span>
  );
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function InboxPanel({
  refreshNonce,
  searchQuery,
  onOpenArtifact,
  onOpenOutbox,
}: Props) {
  const [data, setData] = useState<InboxStateResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadInbox = useCallback(async (isManual = false) => {
    if (isManual) setRefreshing(true);
    try {
      const res = await api.getInbox();
      setData(res);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    loadInbox(false);
  }, [loadInbox, refreshNonce]);

  const q = searchQuery.trim().toLowerCase();

  const filteredWorkbenchItems = useMemo(() => {
    const items = data?.workbench_inbox.items ?? [];
    if (!q) return items;
    return items.filter(
      (item) =>
        item.title.toLowerCase().includes(q) ||
        item.path.toLowerCase().includes(q) ||
        item.name.toLowerCase().includes(q)
    );
  }, [data, q]);

  const filteredReceipts = useMemo(() => {
    const receipts = data?.ai_bus.receipts ?? [];
    if (!q) return receipts;
    return receipts.filter(
      (r) =>
        r.drop_id.toLowerCase().includes(q) ||
        r.remote_name.toLowerCase().includes(q) ||
        r.vetting_status.toLowerCase().includes(q) ||
        r.approval_status.toLowerCase().includes(q)
    );
  }, [data, q]);

  if (loading && !data) {
    return (
      <div className="py-16 text-center text-sm font-mono text-st-muted-fg">
        Loading Unified Inbox…
      </div>
    );
  }

  return (
    <div className="space-y-5">
      {/* Header & Triage Boundary Banner */}
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="flex items-center gap-2.5">
            <Inbox className="w-5 h-5 text-st-copper-soft" />
            <h1 className="st-heading text-2xl text-st-fg">Unified Inbox</h1>
            <span className="text-[11px] font-mono px-2 py-0.5 rounded-full border border-st-border bg-st-card text-st-muted-fg">
              Local Tier-0 Active
            </span>
          </div>
          <p className="mt-1 text-xs text-st-muted-fg">
            Read-only triage across MOVE Async AI Bus and Workbench Inbox. Open native Gmail or WhatsApp to read full threads or send replies.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={onOpenOutbox}
            className="inline-flex items-center gap-1.5 text-xs font-mono px-3 py-1.5 rounded-md border border-st-border bg-st-card hover:border-st-copper-soft text-st-fg"
          >
            <Send className="w-3.5 h-3.5 text-st-copper-soft" />
            Open Outbox
          </button>
          <button
            type="button"
            onClick={() => loadInbox(true)}
            disabled={refreshing}
            className="inline-flex items-center gap-1.5 text-xs font-mono px-3 py-1.5 rounded-md border border-st-border bg-st-card hover:border-st-mission text-st-fg disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${refreshing ? "animate-spin" : ""}`} />
            Refresh Inbox
          </button>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-st-danger/50 bg-st-danger/10 p-3 text-xs font-mono text-st-danger">
          {error}
        </div>
      )}

      {/* 4-Channel Status Strip */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        <div className="rounded-xl border border-st-border bg-st-card p-3.5">
          <div className="flex items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 text-xs font-mono text-st-muted-fg">
              <Radio className="w-3.5 h-3.5 text-st-mission" />
              AI Bus
            </span>
            <ChannelPill status={data?.ai_bus.status} />
          </div>
          <div className="mt-2 font-mono text-lg font-bold text-st-fg">
            {data?.summary.ai_bus_attention ?? 0}{" "}
            <span className="text-xs font-normal text-st-muted-fg">attention</span>
          </div>
          <div className="mt-0.5 text-[11px] font-mono text-st-muted-fg">
            {data?.ai_bus.staged.total ?? 0} staged · {data?.ai_bus.pending_remote.total ?? 0} remote
          </div>
        </div>

        <div className="rounded-xl border border-st-border bg-st-card p-3.5">
          <div className="flex items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 text-xs font-mono text-st-muted-fg">
              <FolderOpen className="w-3.5 h-3.5 text-st-copper-soft" />
              Workbench Inbox
            </span>
            <ChannelPill status={data?.workbench_inbox.status} />
          </div>
          <div className="mt-2 font-mono text-lg font-bold text-st-fg">
            {data?.workbench_inbox.total ?? 0}{" "}
            <span className="text-xs font-normal text-st-muted-fg">items</span>
          </div>
          <div className="mt-0.5 text-[11px] font-mono text-st-muted-fg">
            Unconfirmed drops &amp; follow-ups
          </div>
        </div>

        <div className="rounded-xl border border-st-border bg-st-card p-3.5">
          <div className="flex items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 text-xs font-mono text-st-muted-fg">
              <Mail className="w-3.5 h-3.5 text-st-muted-fg" />
              Email Bridge
            </span>
            <ChannelPill status={data?.email_bridge.status} />
          </div>
          <div className="mt-2 font-mono text-lg font-bold text-st-muted-fg">
            —
          </div>
          <div className="mt-0.5 text-[11px] font-mono text-st-muted-fg">
            Oracle summary connects in Slice 2
          </div>
        </div>

        <div className="rounded-xl border border-st-border bg-st-card p-3.5">
          <div className="flex items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 text-xs font-mono text-st-muted-fg">
              <MessageSquare className="w-3.5 h-3.5 text-st-muted-fg" />
              WhatsApp Bridge
            </span>
            <ChannelPill status={data?.whatsapp_bridge.status} />
          </div>
          <div className="mt-2 font-mono text-lg font-bold text-st-muted-fg">
            —
          </div>
          <div className="mt-0.5 text-[11px] font-mono text-st-muted-fg">
            Oracle summary connects in Slice 2
          </div>
        </div>
      </div>

      {/* Main Two-Column Local Tier-0 Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Column 1: MOVE Async AI Bus */}
        <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-3">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-st-mission" />
              <h2 className="text-sm font-semibold text-st-fg">MOVE Async AI Bus</h2>
            </div>
            <span className="text-[11px] font-mono text-st-muted-fg">
              {data?.ai_bus.transport ? `transport: ${data.ai_bus.transport}` : "local view"}
            </span>
          </div>

          <div className="grid grid-cols-3 gap-2 text-center font-mono text-xs">
            <div className="rounded-lg border border-st-border bg-st-surface p-2">
              <div className="text-st-muted-fg text-[10px] uppercase">Clean</div>
              <div className="text-sm font-bold text-emerald-300">
                {data?.ai_bus.staged.vetted_clean ?? 0}
              </div>
            </div>
            <div className="rounded-lg border border-st-border bg-st-surface p-2">
              <div className="text-st-muted-fg text-[10px] uppercase">Needs Stamp</div>
              <div className="text-sm font-bold text-amber-300">
                {data?.ai_bus.staged.needs_stamp ?? 0}
              </div>
            </div>
            <div className="rounded-lg border border-st-border bg-st-surface p-2">
              <div className="text-st-muted-fg text-[10px] uppercase">Quarantined</div>
              <div className="text-sm font-bold text-rose-300">
                {data?.ai_bus.staged.quarantined ?? 0}
              </div>
            </div>
          </div>

          {filteredReceipts.length === 0 ? (
            <div className="rounded-lg border border-dashed border-st-border p-6 text-center text-xs font-mono text-st-muted-fg">
              {q ? "No staged AI Bus receipts match your filter." : "No staged AI Bus receipts."}
            </div>
          ) : (
            <div className="space-y-2 max-h-96 overflow-y-auto pr-1">
              {filteredReceipts.map((r) => {
                const isRedacted = r.lane.toLowerCase() === "tier1";
                return (
                  <div
                    key={`${r.drop_id}-${r.ingested_at}`}
                    className="rounded-lg border border-st-border bg-st-surface p-3 text-xs space-y-1.5"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono font-semibold text-st-fg truncate">
                        {r.drop_id}
                      </span>
                      <span
                        className={`font-mono text-[10px] px-1.5 py-0.5 rounded border ${
                          isRedacted
                            ? "bg-amber-500/15 text-amber-300 border-amber-500/40"
                            : "bg-st-card text-st-muted-fg border-st-border"
                        }`}
                      >
                        {isRedacted ? "private-redacted" : r.lane}
                      </span>
                    </div>
                    <div className="text-st-muted-fg font-mono text-[11px] truncate">
                      {r.remote_name}
                    </div>
                    <div className="flex flex-wrap items-center gap-2 text-[10px] font-mono text-st-muted-fg">
                      <span className="px-1.5 py-0.5 rounded bg-st-card border border-st-border">
                        vetting: {r.vetting_status}
                      </span>
                      <span className="px-1.5 py-0.5 rounded bg-st-card border border-st-border">
                        approval: {r.approval_status}
                      </span>
                      {r.violations_count > 0 && (
                        <span className="px-1.5 py-0.5 rounded bg-rose-500/15 text-rose-300 border border-rose-500/40">
                          {r.violations_count} violation{r.violations_count === 1 ? "" : "s"}
                        </span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </section>

        {/* Column 2: Workbench Inbox */}
        <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-3">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <FileText className="w-4 h-4 text-st-copper-soft" />
              <h2 className="text-sm font-semibold text-st-fg">Workbench Inbox</h2>
            </div>
            <span className="text-[11px] font-mono text-st-muted-fg">
              workbench/inbox/
            </span>
          </div>

          {filteredWorkbenchItems.length === 0 ? (
            <div className="rounded-lg border border-dashed border-st-border p-6 text-center text-xs font-mono text-st-muted-fg">
              {q ? "No Workbench Inbox files match your filter." : "Workbench Inbox is empty."}
            </div>
          ) : (
            <div className="space-y-2 max-h-[27rem] overflow-y-auto pr-1">
              {filteredWorkbenchItems.map((item) => (
                <div
                  key={item.path}
                  className="rounded-lg border border-st-border bg-st-surface p-3 flex items-start justify-between gap-3"
                >
                  <div className="min-w-0 space-y-1">
                    <div className="text-xs font-semibold text-st-fg truncate">
                      {item.title}
                    </div>
                    <div className="text-[11px] font-mono text-st-muted-fg truncate">
                      {item.path}
                    </div>
                    <div className="flex flex-wrap items-center gap-2 text-[10px] font-mono text-st-muted-fg">
                      <span>{formatBytes(item.size_bytes)}</span>
                      <span>·</span>
                      <span>{item.modified_at}</span>
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => onOpenArtifact(item.path)}
                    className="shrink-0 text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card hover:border-st-copper-soft text-st-fg"
                  >
                    Open in Inspector
                  </button>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>

      {/* Slice 2 Ready Placeholder: Pickup Tray & Oracle Comms */}
      <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-2">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Terminal className="w-4 h-4 text-st-muted-fg" />
            <h2 className="text-sm font-semibold text-st-fg">
              Pickup Tray &amp; Oracle Comms (Slice 2)
            </h2>
          </div>
          <ChannelPill status={data?.pickup_tray.status} />
        </div>
        <p className="text-xs text-st-muted-fg">
          Owner-verified commands from Email Bridge and WhatsApp Bridge (<code>dispatch-queue.jsonl</code>) and ephemeral read-only triage summaries will appear here once Oracle intake endpoints are connected in Slice 2.
        </p>
      </section>
    </div>
  );
}
