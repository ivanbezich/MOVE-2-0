import { useEffect, useState } from "react";
import {
  Check,
  CheckCircle2,
  Copy,
  FileText,
  GitBranch,
  Maximize2,
  Minimize2,
  Send,
  ShieldAlert,
  X,
} from "lucide-react";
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
  const [expanded, setExpanded] = useState(true);
  const [showBootPreview, setShowBootPreview] = useState(false);

  useEffect(() => {
    setToLane("");
    setFeedback(null);
    setBootData(null);
    setBootCopied(false);
    setShowBootPreview(false);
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

  useEffect(() => {
    if (!item) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [item, onClose]);

  if (!item) return null;

  const tc = bootData?.packet.traffic_control;
  const recentCommits = tc?.recent_commits ?? [];
  const parallelConflicts = tc?.parallel_conflicts ?? [];
  const unfinishedDeps = tc?.unfinished_dependencies ?? [];
  const holds = tc?.holds ?? [];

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
      className={`fixed inset-0 z-50 flex bg-black/65 backdrop-blur-xs ${
        expanded ? "items-center justify-center p-3 sm:p-6" : "justify-end"
      }`}
      role="dialog"
      aria-modal="true"
      aria-label={`Inspect ${item.item_id}`}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        className={`bg-st-surface border border-st-border flex flex-col shadow-2xl overflow-hidden transition-all ${
          expanded
            ? "w-full max-w-6xl h-[92vh] rounded-2xl"
            : "w-full max-w-xl h-full border-l"
        }`}
      >
        <div className="px-5 py-3.5 border-b border-st-border flex items-start justify-between gap-4 shrink-0">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-xs font-bold text-st-mission">{item.item_id}</span>
              <span className="font-mono text-[11px] px-1.5 py-0.5 rounded bg-st-muted text-st-fg">
                {item.lane}
              </span>
              <span className="font-mono text-[11px] px-1.5 py-0.5 rounded bg-st-muted text-st-muted-fg">
                {item.phase}
              </span>
              {item.milestone_id && (
                <span className="font-mono text-[11px] px-1.5 py-0.5 rounded bg-st-card border border-st-border text-st-stone">
                  {item.milestone_id}
                </span>
              )}
              {item.execution_mode && (
                <span className="font-mono text-[11px] px-1.5 py-0.5 rounded bg-st-card border border-st-border text-st-copper-soft">
                  {item.execution_mode}
                </span>
              )}
            </div>
            <h2 className="mt-1.5 text-lg font-semibold text-st-fg leading-snug">{item.title}</h2>
          </div>
          <div className="flex items-center gap-1.5 shrink-0">
            <button
              type="button"
              onClick={() => setExpanded((v) => !v)}
              aria-label={expanded ? "Switch to side drawer" : "Expand to full view"}
              title={expanded ? "Side drawer view" : "Full view"}
              className="p-1.5 rounded-lg text-st-muted-fg hover:text-st-fg hover:bg-st-muted"
            >
              {expanded ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
            </button>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close detail view"
              className="p-1.5 rounded-lg text-st-muted-fg hover:text-st-fg hover:bg-st-muted"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        <div className="p-5 overflow-y-auto flex-1 text-xs">
          <div className={expanded ? "grid grid-cols-1 lg:grid-cols-3 gap-5" : "space-y-4"}>
            {/* Main Column */}
            <div className={expanded ? "lg:col-span-2 space-y-4" : "space-y-4"}>
              {/* Continuation Packet & Boot */}
              <div className="rounded-xl border border-st-border bg-st-card p-4 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="font-mono uppercase tracking-wider text-st-muted-fg">
                    Continuation Packet &amp; Boot
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    {tc && (
                      <span
                        className={`text-[10px] font-mono px-2 py-0.5 rounded border ${
                          parallelConflicts.length > 0
                            ? "border-rose-500/50 bg-rose-500/15 text-rose-300"
                            : tc.sha_drift
                            ? "border-amber-500/50 bg-amber-500/15 text-st-copper-soft"
                            : "border-st-mission/40 bg-st-mission/10 text-st-mission"
                        }`}
                      >
                        {parallelConflicts.length > 0
                          ? `Parallel Claim (${parallelConflicts.length})`
                          : tc.sha_drift
                          ? `Drift: +${tc.commits_since_anchor} commits`
                          : "In Sync"}
                      </span>
                    )}
                    {bootData?.markdown && (
                      <button
                        type="button"
                        onClick={() => setShowBootPreview((v) => !v)}
                        className="font-mono text-[11px] px-2 py-1 rounded-md border border-st-border bg-st-surface hover:border-st-mission text-st-stone"
                      >
                        {showBootPreview ? "Hide Primer" : "Preview Primer"}
                      </button>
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
                      className="inline-flex items-center gap-1 font-mono text-[11px] px-2.5 py-1 rounded-md border border-st-mission/50 bg-st-mission/15 hover:bg-st-mission/25 text-st-mission"
                    >
                      {bootCopied ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                      {bootCopied ? "Copied" : "Copy Boot Prompt"}
                    </button>
                  </div>
                </div>

                {item.summary && (
                  <div className="text-sm text-st-fg/95 leading-relaxed space-y-1.5">
                    {typeof item.summary === "string"
                      ? item.summary
                      : Object.entries(item.summary).map(([k, v]) => (
                          <div key={k}>
                            <span className="font-mono text-xs text-st-muted-fg uppercase mr-1.5">
                              {k}:
                            </span>
                            {v}
                          </div>
                        ))}
                  </div>
                )}

                {item.next_action && (
                  <div className="rounded-lg border border-st-copper/40 bg-st-surface p-3 text-st-fg">
                    <span className="font-mono text-[10px] uppercase tracking-wider text-st-copper-soft block mb-1">
                      Immediate Next Action
                    </span>
                    <div className="text-sm leading-snug">{item.next_action}</div>
                  </div>
                )}

                {showBootPreview && bootData?.markdown && (
                  <pre className="rounded-lg border border-st-border bg-st-bg p-3 text-[11px] font-mono text-st-stone overflow-x-auto whitespace-pre-wrap max-h-72 overflow-y-auto">
                    {bootData.markdown}
                  </pre>
                )}
              </div>

              {/* Settled Framing */}
              {item.settled_framing && item.settled_framing.length > 0 && (
                <div className="rounded-xl border border-st-border bg-st-card p-4 space-y-2">
                  <div className="font-mono uppercase tracking-wider text-st-muted-fg">
                    Settled Framing ({item.settled_framing.length})
                  </div>
                  <ul className="list-disc pl-4 space-y-1.5 text-st-fg/90 leading-relaxed">
                    {item.settled_framing.map((s, i) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Open Questions */}
              {item.open_questions && item.open_questions.length > 0 && (
                <div className="rounded-xl border border-st-border bg-st-card p-4 space-y-2">
                  <div className="font-mono uppercase tracking-wider text-st-warning">
                    Open Questions ({item.open_questions.length})
                  </div>
                  <ul className="list-disc pl-4 space-y-1.5 text-st-fg/90 leading-relaxed">
                    {item.open_questions.map((q, i) => (
                      <li key={i}>{q}</li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Live Git Commits Since Anchor */}
              {(item.anchored_sha || recentCommits.length > 0) && (
                <div className="rounded-xl border border-st-border bg-st-card p-4 space-y-2">
                  <div className="flex items-center justify-between gap-2">
                    <div className="inline-flex items-center gap-1.5 font-mono uppercase tracking-wider text-st-muted-fg">
                      <GitBranch className="w-3.5 h-3.5 text-st-mission" />
                      Git Drift &amp; Recent Commits
                    </div>
                    <span className="font-mono text-[11px] text-st-muted-fg">
                      Anchor: <span className="text-st-fg">{item.anchored_sha || "none"}</span>
                      {tc?.current_sha && (
                        <>
                          {" "}
                          → HEAD: <span className="text-st-mission">{tc.current_sha}</span>
                        </>
                      )}
                    </span>
                  </div>
                  {recentCommits.length > 0 ? (
                    <ul className="space-y-1 font-mono text-[11px] text-st-stone">
                      {recentCommits.map((c, i) => (
                        <li
                          key={i}
                          className="rounded bg-st-surface border border-st-border/60 px-2.5 py-1 truncate"
                        >
                          {c}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <div className="text-[11px] text-st-muted-fg">
                      {tc?.sha_drift
                        ? `Drifted (+${tc.commits_since_anchor} commits since anchor).`
                        : "Anchored commit matches HEAD."}
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Right Metadata & Actions Column */}
            <div className="space-y-4">
              {/* Linked Artifacts & Dispatch */}
              <div className="rounded-xl border border-st-border bg-st-card p-3.5 space-y-2">
                <div className="font-mono uppercase tracking-wider text-st-muted-fg">Actions &amp; Artifacts</div>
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
                      className="inline-flex items-center gap-1.5 font-mono px-2.5 py-1.5 rounded-lg border border-st-border bg-st-surface hover:border-st-mission text-st-mission"
                    >
                      <FileText className="w-3.5 h-3.5" />
                      Blueprint
                    </button>
                  )}
                  {item.handoff_ref && (
                    <button
                      type="button"
                      onClick={() => {
                        onClose();
                        onOpenArtifact(item.handoff_ref!);
                      }}
                      className="inline-flex items-center gap-1.5 font-mono px-2.5 py-1.5 rounded-lg border border-st-border bg-st-surface hover:border-st-mission text-st-stone"
                    >
                      <FileText className="w-3.5 h-3.5" />
                      Handoff
                    </button>
                  )}
                  {item.receipt_ref && (
                    <button
                      type="button"
                      onClick={() => {
                        onClose();
                        onOpenArtifact(item.receipt_ref!);
                      }}
                      className="inline-flex items-center gap-1.5 font-mono px-2.5 py-1.5 rounded-lg border border-st-border bg-st-surface hover:border-st-success text-st-success"
                    >
                      <FileText className="w-3.5 h-3.5" />
                      Receipt
                    </button>
                  )}
                </div>
              </div>

              {/* Governance & Ownership Grid */}
              <div className="rounded-xl border border-st-border bg-st-card p-3.5 space-y-2.5">
                <div className="font-mono uppercase tracking-wider text-st-muted-fg">
                  Governance &amp; Ownership
                </div>
                <div className="grid grid-cols-2 gap-2">
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Gate Status</div>
                    <div className="mt-0.5 font-mono font-semibold text-st-fg">{item.gate_status}</div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Independent Review</div>
                    <div className="mt-0.5 font-mono font-semibold flex items-center gap-1">
                      {item.dec06_ready ? (
                        <>
                          <CheckCircle2 className="w-3 h-3 text-st-mission" />
                          <span className="text-st-mission">Verified</span>
                        </>
                      ) : (
                        <>
                          <ShieldAlert className="w-3 h-3 text-st-muted-fg" />
                          <span className="text-st-muted-fg">Pending</span>
                        </>
                      )}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Deck / Track</div>
                    <div className="mt-0.5 font-mono text-st-fg">
                      {item.deck === "ops" ? "Ops" : item.track || "sprint"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Priority / Rank</div>
                    <div className="mt-0.5 font-mono text-st-fg">
                      {item.effective_priority || item.priority || "—"}
                      {item.rank ? ` · #${item.rank}` : " · unranked"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Band / Score</div>
                    <div className="mt-0.5 font-mono text-st-fg">
                      {item.band_label || "—"}
                      {item.leverage_score != null ? ` · ${item.leverage_score}` : ""}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Appetite / Scope</div>
                    <div className="mt-0.5 font-mono text-st-fg">
                      {item.appetite || "—"} · {item.impact_scope || "—"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Consequence</div>
                    <div className="mt-0.5 font-mono text-st-fg">
                      {item.consequence_of_waiting || "—"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Needs Ivan</div>
                    <div className="mt-0.5 font-mono text-st-fg">
                      {item.needs_ivan ? "Yes" : "No"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Accountable</div>
                    <div className="mt-0.5 font-mono text-st-fg truncate" title={item.accountable_role}>
                      {item.accountable_role || "—"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Privacy / Plane</div>
                    <div className="mt-0.5 font-mono text-st-fg truncate">
                      {item.privacy_tier || "—"} · {item.plane || "—"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Workspace / WIP</div>
                    <div className="mt-0.5 font-mono text-st-fg truncate">
                      {item.workspace_id || "—"} · w:{item.wip_weight ?? 0}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Domain Lead</div>
                    <div className="mt-0.5 font-mono text-st-fg truncate" title={item.domain_lead}>
                      {item.domain_lead || "—"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Last Session</div>
                    <div className="mt-0.5 font-mono text-st-fg">{item.last_session_id || "—"}</div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Builder</div>
                    <div className="mt-0.5 font-mono text-st-fg truncate">
                      {item.builder_session_id || "—"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-st-border/70 bg-st-surface p-2">
                    <div className="text-st-muted-fg font-mono text-[10px]">Reviewer</div>
                    <div className="mt-0.5 font-mono text-st-fg truncate" title={item.reviewer_session_id || ""}>
                      {item.reviewer_session_id || "—"}
                    </div>
                  </div>
                </div>
                {(item.created_at || item.updated_at) && (
                  <div className="flex flex-wrap justify-between gap-2 pt-1 border-t border-st-border/60 font-mono text-[10px] text-st-muted-fg">
                    <span>Created: {item.created_at ? item.created_at.slice(0, 10) : "—"}</span>
                    <span>Updated: {item.updated_at ? item.updated_at.slice(0, 10) : "—"}</span>
                    <span>v{item.version ?? 1}</span>
                  </div>
                )}
                {item.provenance && Object.keys(item.provenance).length > 0 && (
                  <div className="pt-1 border-t border-st-border/60 font-mono text-[10px] text-st-muted-fg space-y-0.5">
                    <div className="uppercase">Provenance</div>
                    <div className="flex flex-wrap gap-x-3 gap-y-0.5 text-st-stone">
                      {Object.entries(item.provenance).map(([k, v]) => (
                        <span key={k}>
                          {k}: {String(v)}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
                {item.rank_reasons && item.rank_reasons.length > 0 && (
                  <div className="pt-1 border-t border-st-border/60">
                    <div className="text-[10px] font-mono uppercase text-st-muted-fg mb-1">
                      Ranking Signals
                    </div>
                    <div className="flex flex-wrap gap-1">
                      {item.rank_reasons.map((r, i) => (
                        <span
                          key={i}
                          className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-st-surface text-st-stone border border-st-border/60"
                        >
                          {r}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* Dependencies, Reach & Traffic (always visible) */}
              <div className="rounded-xl border border-st-border bg-st-card p-3.5 space-y-2">
                <div className="font-mono uppercase tracking-wider text-st-muted-fg">
                  Dependencies, Reach &amp; Traffic
                </div>
                <div className="space-y-1 font-mono text-[11px]">
                  <div>
                    <span className="text-st-muted-fg">Depends on (hard): </span>
                    {item.depends_on && item.depends_on.length > 0 ? (
                      <span className="text-st-fg">{item.depends_on.join(", ")}</span>
                    ) : (
                      <span className="text-st-muted-fg/80">None</span>
                    )}
                  </div>
                  <div>
                    <span className="text-st-muted-fg">Accelerates (soft): </span>
                    {item.accelerates && item.accelerates.length > 0 ? (
                      <span className="text-st-mission">{item.accelerates.join(", ")}</span>
                    ) : (
                      <span className="text-st-muted-fg/80">None</span>
                    )}
                  </div>
                  {parallelConflicts.length > 0 && (
                    <div className="text-rose-300">
                      Parallel claim: {parallelConflicts.map((p) => `${p.session_id} (${p.harness})`).join(", ")}
                    </div>
                  )}
                  {unfinishedDeps.length > 0 && (
                    <div className="text-st-warning">
                      Unfinished deps: {unfinishedDeps.map((d) => `${d.item_id} (${d.lane})`).join(", ")}
                    </div>
                  )}
                </div>
                {holds.length > 0 && (
                  <ul className="space-y-1 text-[11px] text-st-warning pt-1 border-t border-st-border/60">
                    {holds.map((h, i) => (
                      <li key={i}>• {h}</li>
                    ))}
                  </ul>
                )}
              </div>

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
      </div>
    </div>
  );
}
