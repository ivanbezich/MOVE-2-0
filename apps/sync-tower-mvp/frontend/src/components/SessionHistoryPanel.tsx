import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  AlertTriangle,
  Archive,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Clock,
  Cpu,
  FileText,
  GitBranch,
  KeyRound,
  Radio,
  RefreshCw,
  Search,
  Shield,
  XCircle,
} from "lucide-react";
import { api } from "../api/client";
import type {
  ContinuityEvent,
  LiveSessionEntry,
  LiveSessionsResponse,
  QuarantineSeal,
  SessionHistoryEntry,
} from "../types/mvp";

interface Props {
  liveSessions?: LiveSessionsResponse | null;
  refreshNonce: number;
  onOpenArtifact: (path: string) => void;
}

type SubTab = "live" | "sessions" | "seals" | "events";

function statusMeta(status: LiveSessionEntry["live_status"]) {
  switch (status) {
    case "active":
      return {
        label: "Active",
        dot: "bg-emerald-400",
        ping: true,
        badge: "bg-emerald-500/15 text-emerald-300 border-emerald-500/40",
        card: "border-emerald-500/35",
      };
    case "awaiting_human":
      return {
        label: "Awaiting Human",
        dot: "bg-amber-400",
        ping: false,
        badge: "bg-amber-500/15 text-amber-300 border-amber-500/40",
        card: "border-amber-500/35",
      };
    case "stale":
      return {
        label: "Stale",
        dot: "bg-amber-400",
        ping: false,
        badge: "bg-amber-600/20 text-st-copper-soft border-amber-600/40",
        card: "border-amber-600/40",
      };
    default:
      return {
        label: "Closed",
        dot: "bg-slate-500",
        ping: false,
        badge: "bg-st-muted text-st-muted-fg border-st-border",
        card: "border-st-border",
      };
  }
}

export function SessionHistoryPanel({ liveSessions, refreshNonce, onOpenArtifact }: Props) {
  const hasLiveAlerts =
    (liveSessions?.active_count ?? 0) +
      (liveSessions?.awaiting_human_count ?? 0) +
      (liveSessions?.stale_count ?? 0) >
    0;

  const [tab, setTab] = useState<SubTab>(hasLiveAlerts ? "live" : "sessions");
  const [userPickedTab, setUserPickedTab] = useState(false);
  const [sessions, setSessions] = useState<SessionHistoryEntry[]>([]);
  const [seals, setSeals] = useState<QuarantineSeal[]>([]);
  const [events, setEvents] = useState<ContinuityEvent[]>([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [expandedClosed, setExpandedClosed] = useState<Record<string, boolean>>({});

  useEffect(() => {
    if (!userPickedTab && hasLiveAlerts) {
      setTab("live");
    }
  }, [hasLiveAlerts, userPickedTab]);

  useEffect(() => {
    let active = true;
    setLoading(true);
    Promise.all([api.getSessions(120), api.getQuarantine(40), api.getEvents(undefined, 80)])
      .then(([s, q, ev]) => {
        if (!active) return;
        setSessions(s.sessions);
        setSeals(q.seals);
        setEvents(ev.events);
      })
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [refreshNonce]);

  const filteredSessions = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return sessions;
    return sessions.filter(
      (s) =>
        s.session_id.toLowerCase().includes(q) ||
        s.topic.toLowerCase().includes(q) ||
        s.harness.toLowerCase().includes(q) ||
        s.anchored_sha.toLowerCase().includes(q)
    );
  }, [sessions, query]);

  const liveList = liveSessions?.sessions ?? [];
  const liveCount = liveList.filter((s) => s.live_status !== "closed").length;
  const recentSignals = liveSessions?.recent_events ?? [];
  const pendingSeals = seals.filter((s) => s.status === "pending_audit").length;

  const handleSelectTab = (next: SubTab) => {
    setUserPickedTab(true);
    setTab(next);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-st-border bg-st-surface px-4 py-3">
        <div>
          <div className="flex items-center gap-2">
            <Clock className="w-4 h-4 text-st-copper-soft" />
            <h1 className="st-heading text-xl text-st-fg">Session History & Activity</h1>
          </div>
          <p className="text-xs text-st-muted-fg mt-0.5">
            Live sessions ({liveCount}), chronological handoffs ({sessions.length} sessions), Session Seals ({pendingSeals} pending harvest), and state audit log
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center gap-1 rounded-lg bg-st-bg p-1 border border-st-border">
            {(
              [
                { id: "live", label: `Live (${liveCount})` },
                { id: "sessions", label: `Sessions (${sessions.length})` },
                { id: "seals", label: `Session Seals (${pendingSeals})` },
                { id: "events", label: `Activity Log (${events.length})` },
              ] as const
            ).map((opt) => (
              <button
                key={opt.id}
                type="button"
                onClick={() => handleSelectTab(opt.id)}
                className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-mono transition-colors ${
                  tab === opt.id
                    ? "bg-st-copper text-st-fg font-semibold"
                    : "text-st-muted-fg hover:text-st-fg"
                }`}
              >
                {opt.id === "live" && hasLiveAlerts && (
                  <span className="relative flex h-2 w-2">
                    {(liveSessions?.active_count ?? 0) > 0 && (
                      <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
                    )}
                    <span
                      className={`relative inline-flex rounded-full h-2 w-2 ${
                        (liveSessions?.active_count ?? 0) > 0 ? "bg-emerald-400" : "bg-amber-400"
                      }`}
                    />
                  </span>
                )}
                {opt.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {tab === "live" ? (
        <div className="space-y-4">
          {liveList.length === 0 ? (
            <div className="rounded-xl border border-dashed border-st-border bg-st-surface py-12 px-4 text-center space-y-1.5">
              <div className="inline-flex items-center gap-2 text-xs font-mono text-st-muted-fg">
                <Radio className="w-4 h-4" />
                No live session heartbeats recorded.
              </div>
              <p className="text-[11px] font-mono text-st-muted-fg/80">
                Active, awaiting-human, and stale sessions will appear here in real time.
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-3.5 items-start">
              {liveList.map((s) => {
                const meta = statusMeta(s.live_status);
                const isClosed = s.live_status === "closed";
                const isExpanded = !isClosed || Boolean(expandedClosed[s.session_id]);
                const workingItems = s.active_items ?? [];
                const claims = s.resource_claims ?? [];
                const leases = s.leases ?? [];
                const delegations = s.delegations ?? [];
                if (isClosed && !isExpanded) {
                  return (
                    <article
                      key={s.session_id}
                      className={`rounded-xl border bg-st-card/70 px-3.5 py-2.5 flex items-center justify-between gap-2 ${meta.card}`}
                    >
                      <button
                        type="button"
                        onClick={() =>
                          setExpandedClosed((prev) => ({ ...prev, [s.session_id]: true }))
                        }
                        className="flex flex-wrap items-center gap-2 min-w-0 flex-1 text-left"
                      >
                        <ChevronRight className="w-3.5 h-3.5 text-st-muted-fg shrink-0" />
                        <span className="font-mono text-xs font-bold px-2 py-0.5 rounded bg-st-muted text-st-fg">
                          {s.session_id}
                        </span>
                        <span
                          className={`inline-flex items-center gap-1 font-mono text-[10px] uppercase font-semibold px-2 py-0.5 rounded-full border ${meta.badge}`}
                        >
                          <span className={`inline-flex rounded-full h-1.5 w-1.5 ${meta.dot}`} />
                          {meta.label}
                        </span>
                        {s.harness && (
                          <span className="font-mono text-[11px] text-st-muted-fg truncate">
                            {s.harness}
                          </span>
                        )}
                      </button>
                      {s.handoff_ref && (
                        <button
                          type="button"
                          onClick={() => onOpenArtifact(s.handoff_ref!)}
                          className="inline-flex items-center gap-1 font-mono text-[11px] px-2 py-0.5 rounded-md border border-st-border bg-st-surface hover:border-st-copper-soft text-st-stone shrink-0"
                        >
                          <FileText className="w-3 h-3 text-st-copper-soft" />
                          Handoff
                        </button>
                      )}
                    </article>
                  );
                }
                return (
                  <article
                    key={s.session_id}
                    className={`rounded-xl border bg-st-card p-4 space-y-3 ${meta.card}`}
                  >
                    {/* Header: Session ID + live_status badge + mode pill */}
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div className="flex flex-wrap items-center gap-2 min-w-0">
                        {isClosed && (
                          <button
                            type="button"
                            onClick={() =>
                              setExpandedClosed((prev) => ({ ...prev, [s.session_id]: false }))
                            }
                            title="Collapse closed session"
                            className="p-0.5 rounded text-st-muted-fg hover:text-st-fg"
                          >
                            <ChevronDown className="w-3.5 h-3.5" />
                          </button>
                        )}
                        <span className="font-mono text-sm font-bold px-2 py-0.5 rounded bg-st-muted text-st-fg">
                          {s.session_id}
                        </span>
                        <span
                          className={`inline-flex items-center gap-1.5 font-mono text-[10px] uppercase font-semibold px-2 py-0.5 rounded-full border ${meta.badge}`}
                        >
                          <span className="relative flex h-2 w-2">
                            {meta.ping && (
                              <span
                                className={`animate-ping absolute inline-flex h-full w-full rounded-full ${meta.dot} opacity-75`}
                              />
                            )}
                            <span className={`relative inline-flex rounded-full h-2 w-2 ${meta.dot}`} />
                          </span>
                          {meta.label}
                        </span>
                        {s.mode && (
                          <span className="font-mono text-[10px] uppercase px-2 py-0.5 rounded bg-cyan-500/15 text-st-mission border border-cyan-500/30">
                            {s.mode}
                          </span>
                        )}
                      </div>
                      {s.handoff_ref && (
                        <button
                          type="button"
                          onClick={() => onOpenArtifact(s.handoff_ref!)}
                          className="inline-flex items-center gap-1.5 font-mono text-[11px] px-2.5 py-1 rounded-lg border border-st-border bg-st-surface hover:border-st-copper-soft text-st-stone shrink-0"
                        >
                          <FileText className="w-3.5 h-3.5 text-st-copper-soft" />
                          Handoff
                        </button>
                      )}
                    </div>

                    {s.parse_error && (
                      <div className="rounded-lg border border-st-danger/40 bg-st-danger/10 px-2.5 py-1.5 text-[11px] font-mono text-st-danger flex items-start gap-1.5">
                        <AlertTriangle className="w-3.5 h-3.5 shrink-0 mt-0.5" />
                        <span>Parse error: {s.parse_error}</span>
                      </div>
                    )}

                    {/* Claimed by: harness, branch, start_sha + SHA drift */}
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs font-mono">
                      <div className="rounded-lg bg-st-surface border border-st-border px-2.5 py-2 space-y-1">
                        <div className="text-[10px] uppercase tracking-wider text-st-muted-fg">
                          Claimed By
                        </div>
                        <div className="flex flex-wrap items-center gap-1.5 text-st-fg">
                          <span className="font-semibold text-st-mission">{s.harness || "unknown"}</span>
                          {s.branch && (
                            <span className="inline-flex items-center gap-1 text-st-stone">
                              <GitBranch className="w-3 h-3 text-st-muted-fg" />
                              {s.branch}
                            </span>
                          )}
                        </div>
                        <div className="flex flex-wrap items-center gap-1.5 text-[11px] text-st-muted-fg">
                          <span>start {s.start_sha ? s.start_sha.slice(0, 8) : "—"}</span>
                          {s.drift === true && (
                            <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/40 text-[10px] uppercase font-semibold">
                              <AlertTriangle className="w-3 h-3" />
                              SHA drift
                            </span>
                          )}
                        </div>
                      </div>

                      <div className="rounded-lg bg-st-surface border border-st-border px-2.5 py-2 space-y-1">
                        <div className="text-[10px] uppercase tracking-wider text-st-muted-fg flex items-center gap-1">
                          <Shield className="w-3 h-3" />
                          Active Lead
                        </div>
                        <div className="text-st-fg font-medium truncate">
                          {s.active_lead || "—"}
                        </div>
                        <div className="text-[11px] text-st-muted-fg truncate">
                          {s.heartbeat_at ? `hb ${s.heartbeat_at}` : s.started_at ? `started ${s.started_at}` : "no heartbeat"}
                        </div>
                      </div>
                    </div>

                    {/* Working Items, Resource Claims & Joined Leases */}
                    {(workingItems.length > 0 || claims.length > 0 || leases.length > 0) && (
                      <div className="space-y-2 text-[11px] font-mono">
                        {workingItems.length > 0 && (
                          <div className="flex flex-wrap items-center gap-1.5">
                            <span className="text-st-muted-fg uppercase text-[10px] mr-1">Working:</span>
                            {workingItems.map((item) => (
                              <span
                                key={item}
                                className="px-1.5 py-0.5 rounded bg-cyan-500/15 text-st-mission border border-cyan-500/30"
                              >
                                {item}
                              </span>
                            ))}
                          </div>
                        )}
                        {claims.length > 0 && (
                          <div className="flex flex-wrap items-center gap-1.5">
                            <span className="text-st-muted-fg uppercase text-[10px] mr-1">Claims:</span>
                            {claims.map((claim) => (
                              <span
                                key={claim}
                                className="px-1.5 py-0.5 rounded bg-st-muted text-st-stone border border-st-border"
                              >
                                {claim}
                              </span>
                            ))}
                          </div>
                        )}
                        {leases.length > 0 && (
                          <div className="flex flex-wrap items-center gap-1.5">
                            <span className="inline-flex items-center gap-1 text-st-muted-fg uppercase text-[10px] mr-1">
                              <KeyRound className="w-3 h-3" />
                              Leases:
                            </span>
                            {leases.map((lease, idx) => {
                              const label = String(
                                lease.resource_id ?? lease.item_id ?? lease.path ?? lease.scope ?? lease.id ?? `lease-${idx + 1}`
                              );
                              return (
                                <span
                                  key={`${label}-${idx}`}
                                  className="px-1.5 py-0.5 rounded bg-amber-600/20 text-st-copper-soft border border-amber-600/35"
                                >
                                  {label}
                                </span>
                              );
                            })}
                          </div>
                        )}
                      </div>
                    )}

                    {/* Live Delegations */}
                    {delegations.length > 0 && (
                      <div className="rounded-lg bg-st-bg border border-st-border p-2.5 space-y-1.5">
                        <div className="flex items-center gap-1.5 text-[10px] font-mono uppercase tracking-wider text-st-muted-fg">
                          <Cpu className="w-3 h-3 text-st-copper-soft" />
                          Live Delegations ({delegations.length})
                        </div>
                        <div className="space-y-1">
                          {delegations.map((d, idx) => {
                            const failed = d.valid === false || Boolean(d.error);
                            return (
                              <div
                                key={d.id || idx}
                                className="flex flex-wrap items-center justify-between gap-2 text-[11px] font-mono rounded bg-st-surface/80 px-2 py-1 border border-st-border/70"
                              >
                                <div className="flex flex-wrap items-center gap-1.5 min-w-0">
                                  <span className="text-st-fg font-medium">{d.scope || d.target || "task"}</span>
                                  {d.resource_id && (
                                    <span className="text-st-muted-fg truncate">· {d.resource_id}</span>
                                  )}
                                </div>
                                <div className="flex items-center gap-2 shrink-0">
                                  {typeof d.ms === "number" && (
                                    <span className="text-st-muted-fg">{d.ms}ms</span>
                                  )}
                                  {failed ? (
                                    <span
                                      title={d.error || "failed"}
                                      className="inline-flex items-center gap-1 text-st-danger"
                                    >
                                      <XCircle className="w-3 h-3" />
                                      {d.error ? "err" : "fail"}
                                    </span>
                                  ) : (
                                    <span className="inline-flex items-center gap-1 text-emerald-300">
                                      <CheckCircle2 className="w-3 h-3" />
                                      pass
                                    </span>
                                  )}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    )}
                  </article>
                );
              })}
            </div>
          )}

          {/* Recent Live Signals Feed */}
          <section className="rounded-xl border border-st-border bg-st-surface p-3.5 space-y-2.5">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-st-copper-soft font-semibold">
                <Activity className="w-3.5 h-3.5" />
                Recent Live Signals
              </div>
              <span className="font-mono text-[10px] text-st-muted-fg">
                {recentSignals.length} event{recentSignals.length === 1 ? "" : "s"}
              </span>
            </div>
            {recentSignals.length === 0 ? (
              <div className="text-[11px] font-mono text-st-muted-fg py-3 text-center border border-dashed border-st-border rounded-lg">
                No recent live signal events.
              </div>
            ) : (
              <div className="space-y-1.5 max-h-64 overflow-y-auto pr-1">
                {recentSignals.map((ev, idx) => (
                  <div
                    key={`${ev.ts || "ev"}-${ev.session_id || "sys"}-${idx}`}
                    className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-st-border bg-st-card px-2.5 py-1.5 text-[11px] font-mono"
                  >
                    <div className="flex flex-wrap items-center gap-2 min-w-0">
                      <span className="text-st-fg font-semibold">{ev.session_id || "system"}</span>
                      <span className="px-1.5 py-0.5 rounded bg-st-muted text-st-mission">
                        {ev.event_type || "signal"}
                      </span>
                      {ev.harness && <span className="text-st-muted-fg">{ev.harness}</span>}
                      {ev.detail && <span className="text-st-stone truncate max-w-md">{ev.detail}</span>}
                    </div>
                    <div className="flex items-center gap-2 text-st-muted-fg shrink-0">
                      {ev.sha && <span>{ev.sha.slice(0, 8)}</span>}
                      {ev.ts && <span>{ev.ts}</span>}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>
      ) : loading && sessions.length === 0 ? (
        <div className="py-16 flex items-center justify-center gap-2 text-xs font-mono text-st-muted-fg">
          <RefreshCw className="w-4 h-4 animate-spin" /> Loading session history…
        </div>
      ) : tab === "sessions" ? (
        <div className="space-y-3">
          <div className="relative max-w-md">
            <Search className="w-3.5 h-3.5 text-st-muted-fg absolute left-3 top-2.5" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Filter sessions by ID, topic, harness, or SHA…"
              aria-label="Filter sessions"
              className="w-full text-xs font-mono bg-st-card border border-st-border rounded-lg pl-9 pr-3 py-2 text-st-fg placeholder:text-st-muted-fg"
            />
          </div>

          <div className="space-y-2">
            {filteredSessions.map((s) => (
              <div
                key={s.session_id}
                className="rounded-xl border border-st-border bg-st-card p-3.5 flex flex-wrap items-start justify-between gap-3 hover:border-st-border-strong transition-colors"
              >
                <div className="space-y-1 min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono text-xs font-bold px-2 py-0.5 rounded bg-st-muted text-st-fg">
                      {s.session_id}
                    </span>
                    {s.harness && (
                      <span className="font-mono text-[11px] px-1.5 py-0.5 rounded bg-cyan-500/15 text-st-mission">
                        {s.harness}
                      </span>
                    )}
                    {s.anchored_sha && (
                      <span className="font-mono text-[11px] text-st-muted-fg">{s.anchored_sha}</span>
                    )}
                    {s.quarantine_status && (
                      <span
                        className={`font-mono text-[10px] uppercase px-1.5 py-0.5 rounded ${
                          s.quarantine_status === "pending_audit"
                            ? "bg-amber-600/20 text-st-copper-soft"
                            : "bg-st-muted text-st-muted-fg"
                        }`}
                      >
                        {s.quarantine_status === "pending_audit" ? "Pending Harvest" : s.quarantine_status}
                      </span>
                    )}
                  </div>
                  <div className="text-sm font-medium text-st-fg">{s.topic}</div>
                  {s.goal && <p className="text-xs text-st-muted-fg line-clamp-2">{s.goal}</p>}
                  {s.created_at && (
                    <div className="font-mono text-[11px] text-st-muted-fg">{s.created_at}</div>
                  )}
                </div>

                {s.handoff_path && (
                  <button
                    type="button"
                    onClick={() => onOpenArtifact(s.handoff_path!)}
                    className="inline-flex items-center gap-1.5 font-mono text-xs px-3 py-1.5 rounded-lg border border-st-border bg-st-surface hover:border-st-copper-soft text-st-stone shrink-0"
                  >
                    <FileText className="w-3.5 h-3.5 text-st-copper-soft" />
                    Open Handoff
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      ) : tab === "seals" ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {seals.map((seal) => (
            <div key={seal.session_id} className="rounded-xl border border-st-border bg-st-card p-3.5 space-y-1.5">
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Archive className="w-3.5 h-3.5 text-st-copper-soft" />
                  <span className="font-mono text-xs font-bold text-st-fg">{seal.session_id}</span>
                  <span className="font-mono text-[11px] text-st-muted-fg">{seal.harness}</span>
                </div>
                <span
                  className={`font-mono text-[10px] uppercase px-1.5 py-0.5 rounded ${
                    seal.status === "pending_audit"
                      ? "bg-amber-600/20 text-st-copper-soft"
                      : "bg-cyan-500/15 text-st-mission"
                  }`}
                >
                  {seal.status === "pending_audit" ? "Pending Harvest" : seal.status}
                </span>
              </div>
              <div className="font-mono text-[11px] text-st-muted-fg">
                {seal.start_sha || "?"} → {seal.end_sha || "?"} · {seal.touched_count} paths
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="space-y-2">
          {events.map((ev, idx) => (
            <div key={ev.event_id || idx} className="rounded-lg border border-st-border bg-st-card p-3 space-y-1">
              <div className="flex items-center justify-between gap-2 text-xs font-mono">
                <span className="inline-flex items-center gap-1.5 text-st-mission font-semibold">
                  <Activity className="w-3.5 h-3.5" />
                  {ev.item_id || "system"}
                </span>
                <span className="text-st-copper-soft">{ev.event_type || "event"}</span>
              </div>
              <div className="flex flex-wrap items-center gap-2 text-[11px] font-mono text-st-muted-fg">
                <span>{ev.timestamp}</span>
                {ev.harness && <span>· {ev.harness}</span>}
                {ev.actor_role && <span>· {ev.actor_role}</span>}
                {ev.anchored_sha && <span>· {ev.anchored_sha}</span>}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
