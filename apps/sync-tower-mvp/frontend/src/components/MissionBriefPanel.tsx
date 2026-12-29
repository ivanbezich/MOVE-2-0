import { AlertTriangle, CheckCircle2, Compass, Layers, ShieldAlert, Sparkles } from "lucide-react";
import { CopyBootButton } from "./CopyBootButton";
import type {
  LiveSessionsResponse,
  OverviewResponse,
  RankedDeckEntry,
  ViewId,
  WorkItem,
} from "../types/mvp";

interface Props {
  overview: OverviewResponse;
  liveSessions?: LiveSessionsResponse | null;
  onSelectItem: (item: WorkItem) => void;
  onOpenArtifact: (path: string) => void;
  onSwitchView: (view: ViewId) => void;
}

export function MissionBriefPanel({
  overview,
  liveSessions,
  onSelectItem,
  onOpenArtifact,
  onSwitchView,
}: Props) {
  const itemById = new Map(overview.items.map((it) => [it.item_id, it]));
  const missionRanked = overview.ranked_decks.mission_control;
  const opsRanked = overview.ranked_decks.operations;
  const pendingSeals = overview.quarantine_summary.pending_audit_count ?? 0;
  const awaitingGates = overview.items.filter((i) => i.awaiting_gate && i.lane !== "done").length;

  const activeCount = liveSessions?.active_count ?? 0;
  const awaitingCount = liveSessions?.awaiting_human_count ?? 0;
  const staleCount = liveSessions?.stale_count ?? 0;
  const liveAlertTotal = activeCount + awaitingCount + staleCount;
  const liveEntries = (liveSessions?.sessions ?? []).filter((s) => s.live_status !== "closed");
  const liveIdsPreview = liveEntries
    .slice(0, 3)
    .map((s) => s.session_id)
    .join(", ");
  const hasMoreLiveIds = liveEntries.length > 3;

  const renderRow = (entry: RankedDeckEntry, accent: "mission" | "ops") => {
    const fullItem = itemById.get(entry.item_id);
    return (
      <div
        key={entry.item_id}
        role="button"
        tabIndex={0}
        onClick={() => fullItem && onSelectItem(fullItem)}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            if (fullItem) onSelectItem(fullItem);
          }
        }}
        className="w-full text-left rounded-lg border border-st-border bg-st-card hover:bg-st-muted/70 hover:border-st-border-strong p-3 transition-colors group cursor-pointer focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission"
      >
        <div className="flex items-start justify-between gap-2">
          <div className="flex items-center gap-2 min-w-0">
            <span
              className={`font-mono text-xs font-semibold px-1.5 py-0.5 rounded ${
                accent === "mission"
                  ? "bg-cyan-500/15 text-st-mission border border-cyan-500/30"
                  : "bg-amber-600/20 text-st-copper-soft border border-amber-600/35"
              }`}
            >
              #{entry.rank}
            </span>
            <span className="font-mono text-xs text-st-fg font-semibold truncate group-hover:text-st-mission">
              {entry.item_id}
            </span>
          </div>
          <div className="flex items-center gap-1.5 shrink-0">
            {entry.needs_ivan && (
              <span className="text-[10px] font-mono uppercase px-1.5 py-0.5 rounded bg-amber-600/20 text-st-copper-soft border border-amber-600/35">
                Principal
              </span>
            )}
            {entry.dec06_ready && (
              <span className="text-[10px] font-mono uppercase px-1.5 py-0.5 rounded bg-cyan-500/15 text-st-mission border border-cyan-500/30">
                Reviewed
              </span>
            )}
            <span className="text-[11px] font-mono text-st-muted-fg">{entry.band_label}</span>
            <CopyBootButton itemId={entry.item_id} />
          </div>
        </div>
        <p className="mt-1.5 text-sm text-st-fg/95 line-clamp-2">{entry.title}</p>
        {fullItem?.next_action && entry.lane !== "done" && (
          <p title={fullItem.next_action} className="mt-1 text-xs text-st-muted-fg line-clamp-1">
            → {fullItem.next_action}
          </p>
        )}
        <div className="mt-2 flex flex-wrap items-center gap-2 text-[11px] font-mono text-st-muted-fg">
          <span className="px-1.5 py-0.5 rounded bg-st-muted">{entry.lane}</span>
          <span>{entry.phase}</span>
          <span>·</span>
          <span>{entry.effective_priority}</span>
          <span>·</span>
          <span>score {entry.leverage_score}</span>
          {fullItem?.execution_mode && (
            <>
              <span>·</span>
              <span className="text-st-stone">{fullItem.execution_mode}</span>
            </>
          )}
          {fullItem?.domain_lead && (
            <>
              <span>·</span>
              <span>{fullItem.domain_lead.replace(/^cap-/, "")}</span>
            </>
          )}
          {fullItem?.anchored_sha && (
            <>
              <span>·</span>
              <span>@{fullItem.anchored_sha.slice(0, 7)}</span>
            </>
          )}
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-5">
      {/* KPI Strip */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <button
          type="button"
          onClick={() => onSwitchView("sessions")}
          className={`text-left rounded-xl border bg-st-card p-3.5 transition-colors ${
            activeCount > 0
              ? "border-emerald-500/45 hover:border-emerald-400"
              : awaitingCount > 0 || staleCount > 0
                ? "border-amber-500/45 hover:border-amber-400"
                : "border-st-border hover:border-st-copper-soft"
          }`}
        >
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-mono uppercase tracking-wider text-st-muted-fg">
              Active Session
            </span>
            <span className="inline-flex items-center gap-1.5 font-mono text-[10px]">
              <span className="relative flex h-2.5 w-2.5">
                {activeCount > 0 && (
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
                )}
                <span
                  className={`relative inline-flex rounded-full h-2.5 w-2.5 ${
                    activeCount > 0
                      ? "bg-emerald-500"
                      : awaitingCount > 0 || staleCount > 0
                        ? "bg-amber-400"
                        : "bg-slate-500"
                  }`}
                />
              </span>
              <span
                className={
                  activeCount > 0
                    ? "text-emerald-300 font-semibold"
                    : awaitingCount > 0 || staleCount > 0
                      ? "text-amber-300 font-semibold"
                      : "text-st-muted-fg"
                }
              >
                {activeCount > 0
                  ? `${activeCount} LIVE`
                  : awaitingCount > 0
                    ? `${awaitingCount} AWAITING`
                    : staleCount > 0
                      ? `${staleCount} STALE`
                      : "IDLE"}
              </span>
            </span>
          </div>
          <div className="mt-1 flex items-baseline justify-between gap-2">
            <span className="font-mono text-base font-bold text-st-fg truncate">
              {liveAlertTotal > 0
                ? `${activeCount > 0 ? `${activeCount} live` : `${liveAlertTotal} open`}${liveIdsPreview ? ` · ${liveIdsPreview}${hasMoreLiveIds ? "…" : ""}` : ""}`
                : overview.pickup.latest_session || "—"}
            </span>
            <span className="font-mono text-xs text-st-mission shrink-0">
              {liveSessions?.head_sha || overview.anchored_sha}
            </span>
          </div>
          <div className="mt-1 text-xs text-st-copper-soft font-mono">
            {liveAlertTotal > 0 ? "Open Live Sessions →" : "Open Session History →"}
          </div>
        </button>

        <button
          type="button"
          onClick={() => onSwitchView("mission")}
          className="text-left rounded-xl border border-st-border bg-st-card hover:border-st-mission p-3.5 transition-colors"
        >
          <div className="text-xs font-mono uppercase tracking-wider text-st-muted-fg">Work Inventory</div>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="font-mono text-lg font-bold text-st-fg">{overview.items.length}</span>
            <span className="text-xs text-st-muted-fg">
              ({overview.lane_counts.backlog} backlog · {overview.lane_counts.ready} ready ·{" "}
              {overview.lane_counts["in-progress"]} active · {overview.lane_counts.review} review ·{" "}
              {overview.lane_counts.blocked} blocked · {overview.lane_counts.done} done)
            </span>
          </div>
          <div className="mt-1 text-xs text-st-mission font-mono">Open Mission Control →</div>
        </button>

        <button
          type="button"
          onClick={() => onSwitchView("approvals")}
          className="text-left rounded-xl border border-st-border bg-st-card hover:border-st-copper-soft p-3.5 transition-colors"
        >
          <div className="text-xs font-mono uppercase tracking-wider text-st-muted-fg">Principal Approvals</div>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="font-mono text-lg font-bold text-st-fg">{awaitingGates}</span>
            <span className="text-xs text-st-muted-fg">awaiting sign-off / review</span>
          </div>
          <div className="mt-1 text-xs text-st-copper-soft font-mono">Open Approvals & Reviews →</div>
        </button>

        <button
          type="button"
          onClick={() => onSwitchView("roadmap")}
          className="text-left rounded-xl border border-st-border bg-st-card hover:border-st-mission p-3.5 transition-colors"
        >
          <div className="text-xs font-mono uppercase tracking-wider text-st-muted-fg">Session Seals</div>
          <div className="mt-1 flex items-baseline gap-2">
            <span
              className={`font-mono text-lg font-bold ${
                pendingSeals >= 3 ? "text-st-copper-soft" : "text-st-mission"
              }`}
            >
              {pendingSeals}
            </span>
            <span className="text-xs text-st-muted-fg">
              pending harvest ({overview.quarantine_summary.total_seals ?? 0} total)
            </span>
          </div>
          <div className="mt-1 text-xs text-st-mission font-mono">View Roadmap & Sprints →</div>
        </button>
      </div>

      {/* Holds & Advisories */}
      {((overview.pickup.holds && overview.pickup.holds.length > 0) ||
        overview.quarantine_summary.advisory ||
        overview.wip_warnings.length > 0) && (
        <div className="rounded-xl border border-st-copper/50 bg-st-copper/10 p-3.5 space-y-2">
          <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-st-copper-soft font-semibold">
            <ShieldAlert className="w-4 h-4 shrink-0" />
            Active Holds & Advisories
          </div>
          <ul className="space-y-1 text-xs text-st-stone">
            {(overview.pickup.holds || []).map((hold, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-st-copper-soft font-mono font-semibold">HOLD</span>
                <span>{hold}</span>
              </li>
            ))}
            {overview.quarantine_summary.advisory && (
              <li className="flex items-start gap-2">
                <AlertTriangle className="w-3.5 h-3.5 text-st-copper-soft mt-0.5 shrink-0" />
                <span>{overview.quarantine_summary.advisory}</span>
              </li>
            )}
            {overview.wip_warnings.map((w, idx) => (
              <li key={`wip-${idx}`} className="flex items-start gap-2">
                <AlertTriangle className="w-3.5 h-3.5 text-st-copper-soft mt-0.5 shrink-0" />
                <span>{w}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Horizontal Split Dual-Deck Ranked Priority Matrix (Operations on top) */}
      <div className="grid grid-cols-1 gap-4">
        <section className="rounded-xl border border-st-border bg-st-surface p-4 space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Layers className="w-4 h-4 text-st-copper-soft" />
              <h2 className="st-heading text-lg text-st-fg">
                Operations <span className="font-sans text-xs text-st-muted-fg font-normal">(Kanban)</span>
              </h2>
            </div>
            <button
              type="button"
              onClick={() => onSwitchView("operations")}
              className="font-mono text-xs text-st-copper-soft hover:underline"
            >
              Open Board ({opsRanked.length}) →
            </button>
          </div>
          <div className="space-y-2.5">
            {opsRanked.length === 0 ? (
              <div className="text-xs text-st-muted-fg py-6 text-center border border-dashed border-st-border rounded-lg">
                No ranked Operations items.
              </div>
            ) : (
              opsRanked.map((entry) => renderRow(entry, "ops"))
            )}
          </div>
        </section>

        <section className="rounded-xl border border-st-border bg-st-surface p-4 space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Compass className="w-4 h-4 text-st-mission" />
              <h2 className="st-heading text-lg text-st-fg">
                Mission Control <span className="font-sans text-xs text-st-muted-fg font-normal">(Scrumban)</span>
              </h2>
            </div>
            <button
              type="button"
              onClick={() => onSwitchView("mission")}
              className="font-mono text-xs text-st-mission hover:underline"
            >
              Open Board ({missionRanked.length}) →
            </button>
          </div>
          <div className="space-y-2.5">
            {missionRanked.length === 0 ? (
              <div className="text-xs text-st-muted-fg py-6 text-center border border-dashed border-st-border rounded-lg">
                No ranked Mission Control items.
              </div>
            ) : (
              missionRanked.map((entry) => renderRow(entry, "mission"))
            )}
          </div>
        </section>
      </div>

      {/* Quick MVP Docs Bar */}
      <div className="rounded-xl border border-st-border bg-st-surface p-3.5 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2 text-xs text-st-muted-fg">
          <Sparkles className="w-4 h-4 text-st-copper-soft" />
          <span>
            Sync-Tower (<code className="font-mono text-st-stone">main@{overview.anchored_sha}</code>) · Inspect docs:
          </span>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {[
            { label: "Spec Sheet", path: "apps/sync-tower-mvp/SPEC.md" },
            { label: "Operating Manual", path: "apps/sync-tower-mvp/MANUAL.md" },
            { label: "Process Record", path: "apps/sync-tower-mvp/PROCESS_RECORD.md" },
          ].map((doc) => (
            <button
              key={doc.path}
              type="button"
              onClick={() => onOpenArtifact(doc.path)}
              className="inline-flex items-center gap-1.5 text-xs font-mono px-2.5 py-1 rounded-md border border-st-border bg-st-card hover:border-st-copper-soft text-st-stone transition-colors"
            >
              <CheckCircle2 className="w-3.5 h-3.5 text-st-mission" />
              {doc.label}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
