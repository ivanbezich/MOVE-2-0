import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Archive,
  ArrowRight,
  ArrowUpRight,
  Check,
  Copy,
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
import type {
  InboxChannelStatus,
  InboxPickupTrayItem,
  InboxStateResponse,
  PickupTrayStatus,
  StagingInboxItem,
  StagingMoveDestination,
} from "../types/mvp";

interface Props {
  refreshNonce: number;
  searchQuery: string;
  onOpenArtifact: (path: string) => void;
  onOpenArtifactRoot?: (root: string) => void;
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

const ITEM_ID_RE = /^OI-[a-z0-9][a-z0-9-]{1,62}$/;

function slugifyItemId(name: string): string {
  const stem = name
    .replace(/\.[^.]+$/, "")
    .replace(/^\d{4}-\d{2}-\d{2}-/, "")
    .replace(/^(note|spark|concept|draft|blueprint)-/i, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 48);
  if (!stem) return "OI-item";
  return stem.length === 1 ? `OI-${stem}-item` : `OI-${stem}`;
}

export function InboxPanel({
  refreshNonce,
  searchQuery,
  onOpenArtifact,
  onOpenArtifactRoot,
  onOpenOutbox,
}: Props) {
  const [data, setData] = useState<InboxStateResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [busyPickupId, setBusyPickupId] = useState<string | null>(null);
  const [busyStagingPath, setBusyStagingPath] = useState<string | null>(null);
  const [stagingNotice, setStagingNotice] = useState<string | null>(null);
  const [promoteTarget, setPromoteTarget] = useState<StagingInboxItem | null>(null);
  const [promoteId, setPromoteId] = useState("");
  const [promoteTitle, setPromoteTitle] = useState("");
  const [promoteTrack, setPromoteTrack] = useState<"sprint" | "runtime" | "ops">("sprint");
  const [promoteError, setPromoteError] = useState<string | null>(null);
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadInbox = useCallback(async (isManual = false) => {
    if (isManual) setRefreshing(true);
    try {
      const res = await api.getInbox(20, 50, isManual);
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

  const handleCopyPickup = async (item: InboxPickupTrayItem) => {
    const text = `${item.command} [${item.project_slug}] ${item.instruction_preview || item.title_redacted}`.trim();
    try {
      await navigator.clipboard.writeText(text);
      setCopiedId(item.pickup_id);
      window.setTimeout(() => {
        setCopiedId((curr) => (curr === item.pickup_id ? null : curr));
      }, 1500);
    } catch {
      // Clipboard may be unavailable in headless contexts
    }
  };

  const handleTransitionPickup = async (
    item: InboxPickupTrayItem,
    nextStatus: PickupTrayStatus
  ) => {
    setBusyPickupId(item.pickup_id);
    setError(null);
    try {
      await api.transitionPickupItem(item.pickup_id, {
        expected_status: item.status,
        next_status: nextStatus,
        actor: "principal",
        idempotency_key: `${item.pickup_id}-${nextStatus}-${Date.now()}`,
      });
      await loadInbox(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusyPickupId(null);
    }
  };

  const handleMoveStaging = async (
    path: string,
    destination: StagingMoveDestination
  ) => {
    setBusyStagingPath(path);
    setError(null);
    setStagingNotice(null);
    try {
      const res = await api.moveStagingItem(
        path,
        destination,
        destination === "archive" ? "rename" : "error"
      );
      setStagingNotice(`Moved ${res.moved_from} → ${res.moved_to}`);
      await loadInbox(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusyStagingPath(null);
    }
  };

  const openPromoteModal = (item: StagingInboxItem) => {
    setPromoteTarget(item);
    setPromoteId(slugifyItemId(item.name));
    setPromoteTitle(item.title);
    setPromoteTrack("sprint");
    setPromoteError(null);
    setError(null);
  };

  const promoteIdValid = ITEM_ID_RE.test(promoteId.trim());
  const promoteCanSubmit =
    Boolean(promoteTarget) &&
    promoteIdValid &&
    promoteTitle.trim().length > 0 &&
    busyStagingPath !== promoteTarget?.path;

  const handlePromoteStaging = async () => {
    if (!promoteTarget) return;
    if (!promoteIdValid) {
      setPromoteError("ID must match ^OI-[a-z0-9][a-z0-9-]{1,62}$");
      return;
    }
    if (!promoteTitle.trim()) {
      setPromoteError("Title is required.");
      return;
    }
    setBusyStagingPath(promoteTarget.path);
    setPromoteError(null);
    setError(null);
    setStagingNotice(null);
    try {
      const res = await api.promoteStagingItem({
        path: promoteTarget.path,
        item_id: promoteId.trim(),
        title: promoteTitle.trim(),
        track: promoteTrack,
      });
      setStagingNotice(`Promoted ${res.item_id} and archived source → ${res.archived_to}`);
      setPromoteTarget(null);
      setPromoteError(null);
      await loadInbox(true);
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      setPromoteError(msg);
      setError(msg);
    } finally {
      setBusyStagingPath(null);
    }
  };

  const q = searchQuery.trim().toLowerCase();

  const filteredStagingItems = useMemo(() => {
    const items = data?.staging_inbox.items ?? [];
    if (!q) return items;
    return items.filter(
      (item) =>
        item.title.toLowerCase().includes(q) ||
        item.path.toLowerCase().includes(q) ||
        item.name.toLowerCase().includes(q)
    );
  }, [data, q]);

  const filteredActiveItems = useMemo(() => {
    const items = data?.staging_active?.items ?? [];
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

  const filteredPickupItems = useMemo(() => {
    const items = data?.pickup_tray.items ?? [];
    if (!q) return items;
    return items.filter(
      (i) =>
        i.command.toLowerCase().includes(q) ||
        i.project_slug.toLowerCase().includes(q) ||
        i.title_redacted.toLowerCase().includes(q) ||
        i.instruction_preview.toLowerCase().includes(q)
    );
  }, [data, q]);

  const filteredEmailSummaries = useMemo(() => {
    const items = data?.email_bridge.recent_summaries ?? [];
    if (!q) return items;
    return items.filter(
      (e) =>
        e.subject_redacted.toLowerCase().includes(q) ||
        e.summary.toLowerCase().includes(q) ||
        e.sender_domain.toLowerCase().includes(q) ||
        e.project_slug.toLowerCase().includes(q)
    );
  }, [data, q]);

  if (loading && !data) {
    return (
      <div className="py-16 text-center text-sm font-mono text-st-muted-fg">
        Loading Unified Inbox…
      </div>
    );
  }

  const isHybrid = data?.privacy_mode === "hybrid-ephemeral";

  return (
    <div className="space-y-5">
      {/* Header & Triage Boundary Banner */}
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="flex items-center gap-2.5">
            <Inbox className="w-5 h-5 text-st-copper-soft" />
            <h1 className="st-heading text-2xl text-st-fg">Unified Inbox</h1>
            <span className="text-[11px] font-mono px-2 py-0.5 rounded-full border border-st-border bg-st-card text-st-muted-fg">
              {isHybrid ? "Hybrid Ephemeral (RAM Only)" : "Local Tier-0 Active"}
            </span>
          </div>
          <p className="mt-1 text-xs text-st-muted-fg">
            Read-only triage across AI Bus, Staging Inbox, and Oracle comms. Open native Gmail or WhatsApp to read full threads or send replies.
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
              Staging Inbox
            </span>
            <ChannelPill status={data?.staging_inbox.status} />
          </div>
          <div className="mt-2 font-mono text-lg font-bold text-st-fg">
            {data?.staging_inbox.total ?? 0}{" "}
            <span className="text-xs font-normal text-st-muted-fg">items</span>
          </div>
          <div className="mt-0.5 text-[11px] font-mono text-st-muted-fg">
            Unconfirmed drops &amp; follow-ups
          </div>
        </div>

        <div className="rounded-xl border border-st-border bg-st-card p-3.5">
          <div className="flex items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 text-xs font-mono text-st-muted-fg">
              <Mail className="w-3.5 h-3.5 text-st-mission" />
              Email Bridge
            </span>
            <ChannelPill status={data?.email_bridge.status} />
          </div>
          <div className="mt-2 font-mono text-lg font-bold text-st-fg">
            {data?.email_bridge.status === "unconfigured"
              ? "—"
              : data?.email_bridge.actionable_count ?? 0}{" "}
            {data?.email_bridge.status !== "unconfigured" && (
              <span className="text-xs font-normal text-st-muted-fg">actionable</span>
            )}
          </div>
          <div className="mt-0.5 text-[11px] font-mono text-st-muted-fg truncate">
            {data?.email_bridge.error_summary ||
              (data?.email_bridge.status === "unconfigured"
                ? "Set COMMS_HUB_BASE_URL to connect"
                : `${data?.email_bridge.drafts_this_hour ?? 0} drafts this hour`)}
          </div>
        </div>

        <div className="rounded-xl border border-st-border bg-st-card p-3.5">
          <div className="flex items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 text-xs font-mono text-st-muted-fg">
              <MessageSquare className="w-3.5 h-3.5 text-st-copper-soft" />
              WhatsApp Bridge
            </span>
            <ChannelPill status={data?.whatsapp_bridge.status} />
          </div>
          <div className="mt-2 font-mono text-lg font-bold text-st-fg">
            {data?.whatsapp_bridge.status === "unconfigured"
              ? "—"
              : data?.whatsapp_bridge.unread_routed_count ?? 0}{" "}
            {data?.whatsapp_bridge.status !== "unconfigured" && (
              <span className="text-xs font-normal text-st-muted-fg">routed</span>
            )}
          </div>
          <div className="mt-0.5 text-[11px] font-mono text-st-muted-fg truncate">
            {data?.whatsapp_bridge.error_summary ||
              (data?.whatsapp_bridge.status === "unconfigured"
                ? "Set COMMS_HUB_BASE_URL to connect"
                : `state: ${data?.whatsapp_bridge.connection_state ?? "unknown"}`)}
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
            <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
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

        {/* Column 2: Staging Inbox */}
        <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-3">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <FileText className="w-4 h-4 text-st-copper-soft" />
              <h2 className="text-sm font-semibold text-st-fg">Staging Inbox</h2>
            </div>
            <span className="text-[11px] font-mono text-st-muted-fg">
              staging/inbox/
            </span>
          </div>

          {stagingNotice && (
            <div className="rounded-lg border border-emerald-500/40 bg-emerald-500/10 px-3 py-2 text-[11px] font-mono text-emerald-300">
              {stagingNotice}
            </div>
          )}

          {filteredStagingItems.length === 0 ? (
            <div className="rounded-lg border border-dashed border-st-border p-6 text-center space-y-2">
              <div className="text-xs font-mono text-st-fg/85">
                {q
                  ? "No Staging Inbox files match your filter."
                  : "All caught up — 0 untriaged drops in staging/inbox/."}
              </div>
              {!q && data?.staging_summary && (
                <div className="text-[11px] font-mono text-st-muted-fg">
                  Other staging folders remain available in Artifact Inspector.
                </div>
              )}
            </div>
          ) : (
            <div className="space-y-2 max-h-96 overflow-y-auto pr-1">
              {filteredStagingItems.map((item) => {
                const busy = busyStagingPath === item.path;
                return (
                  <div
                    key={item.path}
                    className="rounded-lg border border-st-border bg-st-surface p-3 flex flex-wrap items-start justify-between gap-3"
                  >
                    <div className="min-w-0 flex-1 space-y-1">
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
                    <div className="flex flex-wrap items-center gap-1.5 min-w-0 max-w-full">
                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => onOpenArtifact(item.path)}
                        className="text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card hover:border-st-copper-soft text-st-fg disabled:opacity-50"
                      >
                        Open in Inspector
                      </button>
                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => handleMoveStaging(item.path, "active")}
                        className="inline-flex items-center gap-1 text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card hover:border-st-mission text-st-fg disabled:opacity-50"
                      >
                        <ArrowRight className="w-3 h-3 text-st-mission" />
                        Move to Scratch
                      </button>
                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => openPromoteModal(item)}
                        className="inline-flex items-center gap-1 text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card hover:border-emerald-500/60 text-emerald-300 disabled:opacity-50"
                      >
                        <ArrowUpRight className="w-3 h-3" />
                        Promote to OI-* Card
                      </button>
                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => handleMoveStaging(item.path, "archive")}
                        className="inline-flex items-center gap-1 text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card hover:border-st-copper-soft text-st-muted-fg hover:text-st-fg disabled:opacity-50"
                      >
                        <Archive className="w-3 h-3" />
                        Archive
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {data?.staging_summary && (
            <div className="pt-2 border-t border-st-border flex flex-wrap items-center justify-between gap-2 text-[11px] font-mono text-st-muted-fg">
              <span>Browse staging:</span>
              <div className="flex flex-wrap items-center gap-1.5">
                {(
                  [
                    ["active", data.staging_summary.active],
                    ["outputs", data.staging_summary.outputs],
                    ["memory", data.staging_summary.memory],
                  ] as const
                ).map(([sub, count]) => (
                  <button
                    key={sub}
                    type="button"
                    onClick={() => onOpenArtifactRoot?.(`staging/${sub}`)}
                    disabled={!onOpenArtifactRoot}
                    className="px-2 py-0.5 rounded border border-st-border bg-st-surface hover:border-st-mission hover:text-st-fg transition-colors disabled:opacity-60"
                  >
                    {sub}: <span className="text-st-fg">{count}</span>
                  </button>
                ))}
              </div>
            </div>
          )}
        </section>
      </div>

      {/* Scratch / Active Files (staging/active/) */}
      <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-3">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <FolderOpen className="w-4 h-4 text-st-mission" />
            <h2 className="text-sm font-semibold text-st-fg">Scratch / Active Files</h2>
            <span className="text-[11px] font-mono px-1.5 py-0.5 rounded bg-st-surface border border-st-border text-st-muted-fg">
              {data?.staging_active?.total ?? 0}
            </span>
          </div>
          <span className="text-[11px] font-mono text-st-muted-fg">
            staging/active/ (working files, not tracked OI-* cards)
          </span>
        </div>

        {promoteTarget && (
          <div
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4"
            onClick={(e) => {
              if (e.target === e.currentTarget && busyStagingPath !== promoteTarget.path) {
                setPromoteTarget(null);
                setPromoteError(null);
              }
            }}
            onKeyDown={(e) => {
              if (e.key === "Escape" && busyStagingPath !== promoteTarget.path) {
                setPromoteTarget(null);
                setPromoteError(null);
              }
            }}
          >
            <div
              role="dialog"
              aria-modal="true"
              aria-labelledby="promote-modal-title"
              className="w-full max-w-lg rounded-xl border border-emerald-500/50 bg-st-card p-4 shadow-2xl space-y-3"
            >
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <h3 id="promote-modal-title" className="text-sm font-mono font-semibold text-emerald-300">
                    Promote to OI-* Card
                  </h3>
                  <div className="text-[11px] font-mono text-st-muted-fg truncate">
                    {promoteTarget.path}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    setPromoteTarget(null);
                    setPromoteError(null);
                  }}
                  className="text-[11px] font-mono text-st-muted-fg hover:text-st-fg shrink-0"
                >
                  Cancel
                </button>
              </div>
              <div className="space-y-2.5">
                <div className="space-y-1">
                  <label className="text-[11px] font-mono text-st-muted-fg">Item ID</label>
                  <input
                    type="text"
                    value={promoteId}
                    onChange={(e) => {
                      setPromoteId(e.target.value);
                      if (promoteError) setPromoteError(null);
                    }}
                    placeholder="OI-my-slug"
                    autoFocus
                    className={`w-full rounded border bg-st-surface px-2.5 py-1.5 text-xs font-mono text-st-fg ${
                      promoteId.trim().length > 0 && !promoteIdValid
                        ? "border-rose-500/70"
                        : "border-st-border"
                    }`}
                  />
                  <div className="text-[10px] font-mono text-st-muted-fg">
                    Format: ^OI-[a-z0-9][a-z0-9-]&#123;1,62&#125;$ (lowercase, digits, hyphens)
                  </div>
                </div>
                <div className="space-y-1">
                  <label className="text-[11px] font-mono text-st-muted-fg">Card title</label>
                  <input
                    type="text"
                    value={promoteTitle}
                    onChange={(e) => {
                      setPromoteTitle(e.target.value);
                      if (promoteError) setPromoteError(null);
                    }}
                    placeholder="Card title"
                    className="w-full rounded border border-st-border bg-st-surface px-2.5 py-1.5 text-xs text-st-fg"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-[11px] font-mono text-st-muted-fg">Track</label>
                  <select
                    value={promoteTrack}
                    onChange={(e) =>
                      setPromoteTrack(e.target.value as "sprint" | "runtime" | "ops")
                    }
                    className="w-full rounded border border-st-border bg-st-surface px-2.5 py-1.5 text-xs font-mono text-st-fg"
                  >
                    <option value="sprint">sprint</option>
                    <option value="runtime">runtime</option>
                    <option value="ops">ops</option>
                  </select>
                </div>
              </div>
              {promoteError && (
                <div className="rounded border border-rose-500/40 bg-rose-500/10 px-2.5 py-1.5 text-[11px] font-mono text-rose-300">
                  {promoteError}
                </div>
              )}
              <div className="flex items-center justify-end gap-2 pt-1">
                <button
                  type="button"
                  onClick={() => {
                    setPromoteTarget(null);
                    setPromoteError(null);
                  }}
                  className="rounded border border-st-border bg-st-surface px-3 py-1.5 text-xs font-mono text-st-muted-fg hover:text-st-fg"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  disabled={!promoteCanSubmit}
                  onClick={handlePromoteStaging}
                  className="rounded border border-emerald-500/50 bg-emerald-500/20 px-3 py-1.5 text-xs font-mono font-semibold text-emerald-200 hover:bg-emerald-500/30 disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  {busyStagingPath === promoteTarget.path ? "Promoting…" : "Promote & Archive"}
                </button>
              </div>
            </div>
          </div>
        )}

        {filteredActiveItems.length === 0 ? (
          <div className="rounded-lg border border-dashed border-st-border p-5 text-center text-xs font-mono text-st-muted-fg">
            {q ? "No Scratch / Active Files match your filter." : "No working files in staging/active/."}
          </div>
        ) : (
          <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
            {filteredActiveItems.map((item) => {
              const busy = busyStagingPath === item.path;
              return (
                <div
                  key={item.path}
                  className="rounded-lg border border-st-border bg-st-surface p-3 flex flex-wrap items-start justify-between gap-3"
                >
                  <div className="min-w-0 flex-1 space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-xs font-semibold text-st-fg truncate">
                        {item.title}
                      </span>
                      {item.is_stale && (
                        <span className="font-mono text-[10px] px-1.5 py-0.5 rounded-full border border-amber-500/40 bg-amber-500/15 text-amber-300">
                          Stale · {item.age_days ?? 0}d
                        </span>
                      )}
                    </div>
                    <div className="text-[11px] font-mono text-st-muted-fg truncate">
                      {item.path}
                    </div>
                    <div className="flex flex-wrap items-center gap-2 text-[10px] font-mono text-st-muted-fg">
                      <span>{formatBytes(item.size_bytes)}</span>
                      <span>·</span>
                      <span>{item.age_days ?? 0}d old</span>
                      <span>·</span>
                      <span>{item.modified_at}</span>
                    </div>
                  </div>
                  <div className="flex flex-wrap items-center gap-1.5 shrink-0">
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => onOpenArtifact(item.path)}
                      className="text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card hover:border-st-copper-soft text-st-fg disabled:opacity-50"
                    >
                      Open
                    </button>
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => openPromoteModal(item)}
                      className="inline-flex items-center gap-1 text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card hover:border-emerald-500/60 text-emerald-300 disabled:opacity-50"
                    >
                      <ArrowUpRight className="w-3 h-3" />
                      Promote to OI-* Card
                    </button>
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => handleMoveStaging(item.path, "archive")}
                      className="inline-flex items-center gap-1 text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card hover:border-st-copper-soft text-st-muted-fg hover:text-st-fg disabled:opacity-50"
                    >
                      <Archive className="w-3 h-3" />
                      Archive
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* Pickup Tray (Unified Owner Commands) */}
      <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-3">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Terminal className="w-4 h-4 text-st-copper-soft" />
            <h2 className="text-sm font-semibold text-st-fg">
              Pickup Tray (<code>dispatch-queue.jsonl</code>)
            </h2>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-[11px] font-mono text-st-muted-fg">
              Clipboard handoff only (zero local disk writes)
            </span>
            <ChannelPill status={data?.pickup_tray.status} />
          </div>
        </div>

        {data?.pickup_tray.status === "unconfigured" ? (
          <p className="text-xs text-st-muted-fg">
            Set <code>COMMS_HUB_BASE_URL</code> (and Cloudflare Access / API tokens) in your local environment to stream owner-verified commands and redacted Email/WhatsApp summaries in RAM.
          </p>
        ) : filteredPickupItems.length === 0 ? (
          <div className="rounded-lg border border-dashed border-st-border p-5 text-center text-xs font-mono text-st-muted-fg">
            No Pickup Tray commands queued.
          </div>
        ) : (
          <div className="space-y-2">
            {filteredPickupItems.map((item) => {
              const busy = busyPickupId === item.pickup_id;
              return (
                <div
                  key={item.pickup_id}
                  className="rounded-lg border border-st-border bg-st-surface p-3 flex flex-wrap items-start justify-between gap-3"
                >
                  <div className="min-w-0 flex-1 space-y-1">
                    <div className="flex flex-wrap items-center gap-2 text-xs">
                      <span className="font-mono font-semibold text-st-copper-soft">
                        {item.command}
                      </span>
                      <span className="font-mono text-[11px] px-1.5 py-0.5 rounded bg-st-card border border-st-border text-st-fg">
                        {item.project_slug}
                      </span>
                      <span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-st-card border border-st-border text-st-muted-fg uppercase">
                        {item.status}
                      </span>
                      <span className="font-mono text-[10px] text-st-muted-fg">
                        {item.source} · {item.created_at}
                      </span>
                    </div>
                    <div className="text-xs font-semibold text-st-fg">
                      {item.title_redacted}
                    </div>
                    {item.instruction_preview && (
                      <div className="text-xs text-st-muted-fg">
                        {item.instruction_preview}
                      </div>
                    )}
                  </div>

                  <div className="flex flex-wrap items-center gap-1.5 shrink-0">
                    <button
                      type="button"
                      onClick={() => handleCopyPickup(item)}
                      className="inline-flex items-center gap-1 text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card hover:border-st-mission text-st-fg"
                    >
                      {copiedId === item.pickup_id ? (
                        <Check className="w-3 h-3 text-emerald-300" />
                      ) : (
                        <Copy className="w-3 h-3" />
                      )}
                      {copiedId === item.pickup_id ? "Copied" : "Copy Command"}
                    </button>
                    {item.status === "queued" && (
                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => handleTransitionPickup(item, "claimed")}
                        className="text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card hover:border-st-copper-soft text-st-fg disabled:opacity-50"
                      >
                        Claim
                      </button>
                    )}
                    {item.status === "claimed" && (
                      <>
                        <button
                          type="button"
                          disabled={busy}
                          onClick={() => handleTransitionPickup(item, "handled")}
                          className="text-[11px] font-mono px-2.5 py-1 rounded-md border border-emerald-500/40 bg-emerald-500/15 text-emerald-300 disabled:opacity-50"
                        >
                          Mark Handled
                        </button>
                        <button
                          type="button"
                          disabled={busy}
                          onClick={() => handleTransitionPickup(item, "queued")}
                          className="text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card text-st-muted-fg disabled:opacity-50"
                        >
                          Release
                        </button>
                      </>
                    )}
                    {(item.status === "queued" || item.status === "claimed" || item.status === "handled") && (
                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => handleTransitionPickup(item, "archived")}
                        className="text-[11px] font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card text-st-muted-fg disabled:opacity-50"
                      >
                        Archive
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* Oracle Email Triage Summaries (when configured) */}
      {data?.email_bridge.status !== "unconfigured" && (
        <section className="rounded-xl border border-st-border bg-st-card p-4 space-y-3">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Mail className="w-4 h-4 text-st-mission" />
              <h2 className="text-sm font-semibold text-st-fg">
                Email Bridge — Redacted Triage Summaries
              </h2>
            </div>
            <span className="text-[11px] font-mono text-st-muted-fg">
              {data?.email_bridge.last_poll_at
                ? `last poll: ${data.email_bridge.last_poll_at}`
                : "hourly IMAP triage"}
            </span>
          </div>

          {filteredEmailSummaries.length === 0 ? (
            <div className="rounded-lg border border-dashed border-st-border p-5 text-center text-xs font-mono text-st-muted-fg">
              No recent redacted email summaries.
            </div>
          ) : (
            <div className="space-y-2 max-h-72 overflow-y-auto pr-1">
              {filteredEmailSummaries.map((entry) => (
                <div
                  key={`${entry.id}-${entry.timestamp}`}
                  className="rounded-lg border border-st-border bg-st-surface p-3 text-xs space-y-1"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-semibold text-st-fg">{entry.subject_redacted}</span>
                    <div className="flex items-center gap-1.5 font-mono text-[10px]">
                      <span className="px-1.5 py-0.5 rounded bg-st-card border border-st-border text-st-muted-fg">
                        {entry.sender_domain}
                      </span>
                      <span className="px-1.5 py-0.5 rounded bg-st-card border border-st-border text-st-copper-soft">
                        {entry.category}
                      </span>
                      {entry.draft_ready && (
                        <span className="px-1.5 py-0.5 rounded bg-emerald-500/15 border border-emerald-500/40 text-emerald-300">
                          Draft Ready
                        </span>
                      )}
                    </div>
                  </div>
                  {entry.summary && <p className="text-st-muted-fg">{entry.summary}</p>}
                </div>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}
