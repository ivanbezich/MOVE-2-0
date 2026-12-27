import { useEffect, useMemo, useState } from "react";
import { Activity, Archive, Clock, FileText, RefreshCw, Search } from "lucide-react";
import { api } from "../api/client";
import type { ContinuityEvent, QuarantineSeal, SessionHistoryEntry } from "../types/mvp";

interface Props {
  refreshNonce: number;
  onOpenArtifact: (path: string) => void;
}

type SubTab = "sessions" | "seals" | "events";

export function SessionHistoryPanel({ refreshNonce, onOpenArtifact }: Props) {
  const [tab, setTab] = useState<SubTab>("sessions");
  const [sessions, setSessions] = useState<SessionHistoryEntry[]>([]);
  const [seals, setSeals] = useState<QuarantineSeal[]>([]);
  const [events, setEvents] = useState<ContinuityEvent[]>([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);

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

  const pendingSeals = seals.filter((s) => s.status === "pending_audit").length;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-st-border bg-st-surface px-4 py-3">
        <div>
          <div className="flex items-center gap-2">
            <Clock className="w-4 h-4 text-st-copper-soft" />
            <h1 className="st-heading text-xl text-st-fg">Session History & Activity</h1>
          </div>
          <p className="text-xs text-st-muted-fg mt-0.5">
            Chronological handoffs ({sessions.length} sessions), Session Seals ({pendingSeals} pending harvest), and state audit log
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center gap-1 rounded-lg bg-st-bg p-1 border border-st-border">
            {(
              [
                { id: "sessions", label: `Sessions (${sessions.length})` },
                { id: "seals", label: `Session Seals (${pendingSeals})` },
                { id: "events", label: `Activity Log (${events.length})` },
              ] as const
            ).map((opt) => (
              <button
                key={opt.id}
                type="button"
                onClick={() => setTab(opt.id)}
                className={`px-2.5 py-1 rounded-md text-xs font-mono transition-colors ${
                  tab === opt.id
                    ? "bg-st-copper text-st-fg font-semibold"
                    : "text-st-muted-fg hover:text-st-fg"
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {loading && sessions.length === 0 ? (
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
