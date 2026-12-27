/// <reference types="vite/client" />
import { useEffect, useState } from "react";
import {
  Activity,
  Bot,
  Copy,
  Eye,
  FileSearch,
  FolderGit2,
  Kanban,
  MessageSquare,
  RefreshCw,
  ShieldCheck,
  Sprout,
  TerminalSquare,
} from "lucide-react";
import { DraftReviewPanel } from "./components/DraftReviewPanel";
import { GatesPanel } from "./components/GatesPanel";
import { LiveSessionsDrawer } from "./components/LiveSessionsDrawer";
import { OutboxDrawer } from "./components/OutboxDrawer";
import { ScrumbanBoard } from "./components/ScrumbanBoard";
import { TransitionModal } from "./components/TransitionModal";
import { useSyncTowerData } from "./hooks/useSyncTowerData";
import type { GroupingMode, LensMode, TargetRole, WorkItem } from "./types/visualizer";

const brand = import.meta.env.VITE_BRAND_NAME;
const signature = import.meta.env.VITE_BRAND_SIGNATURE;

export default function App() {
  useEffect(() => {
    if (brand) document.title = `Sync-Tower · ${brand}`;
  }, []);
  const {
    health,
    workspaces,
    activeWorkspaceId,
    activeWorkspace,
    snapshot,
    sprints,
    selectedSprintId,
    setSelectedSprintId,
    sessions,
    outboxMessages,
    quarantine,
    seedOverlay,
    sseConnected,
    error,
    refreshAll,
    selectWorkspace,
    transitionItem: submitTransition,
    dispatchOutbox,
  } = useSyncTowerData();

  const [lens, setLens] = useState<LensMode>("ops");
  const [groupingMode, setGroupingMode] = useState<GroupingMode>("flat");
  const initialQuery = (() => {
    const params = new URLSearchParams(window.location.search);
    const rawTab = params.get("tab");
    const tab: "board" | "gates" | "drafts" | "seed" =
      rawTab === "drafts" || rawTab === "gates" || rawTab === "board" || rawTab === "seed"
        ? rawTab
        : "board";
    const rawDraft = params.get("draft")?.trim() || null;
    return { tab, draft: rawDraft };
  })();
  const [activeTab, setActiveTab] = useState<"board" | "gates" | "drafts" | "seed">(initialQuery.tab);
  const [copiedSeedId, setCopiedSeedId] = useState<string | null>(null);
  const [seedModeFilter, setSeedModeFilter] = useState<"all" | "project" | "continuous">("all");
  const [initialDraftPath] = useState<string | null>(initialQuery.draft);

  const [transitionItem, setTransitionItem] = useState<WorkItem | null>(null);
  const [outboxOpen, setOutboxOpen] = useState(false);
  const [outboxItemId, setOutboxItemId] = useState<string | null>(null);
  const [outboxPrompt, setOutboxPrompt] = useState<string | null>(null);
  const [sessionsOpen, setSessionsOpen] = useState(false);
  const [subagentsOnly, setSubagentsOnly] = useState(false);

  const handleSelectWorkspace = async (workspaceId: string) => {
    setTransitionItem(null);
    setOutboxItemId(null);
    setOutboxPrompt(null);
    await selectWorkspace(workspaceId);
  };

  const openLeadOutbox = (itemId: string | null, prefillPrompt?: string) => {
    setOutboxItemId(itemId);
    setOutboxPrompt(prefillPrompt ?? null);
    setOutboxOpen(true);
  };

  const defaultLeadRole: TargetRole =
    activeWorkspace?.workspace_type === "project" || activeWorkspace?.workspace_type === "organization"
      ? "SUBSYSTEM_MANAGER"
      : "DAVINCI";

  const subagentCount = sessions.filter(
    (s) => s.is_subagent === true || s.parent_session_id !== null
  ).length;

  const gatesCount =
    snapshot?.items.filter(
      (i) =>
        i.lane !== "done" &&
        (i.needs_ivan ||
          i.lane === "review" ||
          i.lane === "blocked" ||
          i.gate_status.startsWith("AWAITING_") ||
          i.gate_status === "HALTED")
    ).length ?? 0;

  const activeSeedCount =
    seedOverlay?.items.filter((i) => i.stage !== "closed").length ?? 0;

  const milestoneProgress = (["M10", "M11", "M12", "M16"] as const).map((mid) => {
    const mItems = snapshot?.items.filter((i) => i.milestone_id === mid || i.item_id.startsWith(`${mid}-`)) ?? [];
    const mSprint = sprints.find((s) => s.milestone_id === mid || s.sprint_id.includes(mid));
    const seedCandidates =
      seedOverlay?.items.filter((s) => s.stage !== "closed" && s.roadmap_ref === mid).length ?? 0;
    let state: "done" | "active" | "planned" = "planned";
    if (mItems.length > 0 && mItems.every((i) => i.lane === "done")) {
      state = "done";
    } else if (mSprint?.status === "completed") {
      state = "done";
    } else if (mItems.some((i) => i.lane === "in-progress" || i.lane === "review") || mSprint?.status === "active") {
      state = "active";
    }
    return { id: mid, state, seedCandidates };
  });

  return (
    <div data-brand={brand || undefined} className="min-h-screen bg-slate-950 text-slate-100">
      <header className="sticky top-0 z-30 border-b border-slate-800 bg-slate-950/90 backdrop-blur">
        <div className="mx-auto flex max-w-[1600px] flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div className="flex flex-wrap items-center gap-3">
            {brand ? (
              <span aria-hidden="true" className="monogram grid place-items-center">
                {import.meta.env.VITE_BRAND_INITIALS || brand.charAt(0)}
              </span>
            ) : <Activity className="h-5 w-5 text-sky-400" />}
            <div className="min-w-0">
              {brand && <div className="text-[10px] font-bold uppercase tracking-[0.2em] text-slate-300">{brand}</div>}
              <h1 className="text-lg font-bold leading-tight tracking-tight text-slate-100">
                Sync-Tower <span className="ml-1 font-mono text-xs font-medium tracking-normal text-sky-300">MOVE 2.1</span>
              </h1>
              <p className="font-mono text-[11px] text-slate-400">
                <span title={snapshot?.projection_hash}>sha:{health?.anchored_sha ?? "..."} · hash:{snapshot?.projection_hash?.slice(0, 7) ?? "..."}</span> ·{" "}
                <span className={sseConnected ? "text-emerald-400" : "text-amber-400"}>
                  {sseConnected ? "State Engine Live" : "Connecting"}
                </span>
              </p>
            </div>

            {workspaces.length > 0 && (
              <label className="ml-1 flex items-center gap-1.5 rounded-md border border-slate-800 bg-slate-900 px-2.5 py-1 text-xs text-slate-200">
                <FolderGit2 className="h-3.5 w-3.5 text-sky-400" />
                <select
                  value={activeWorkspaceId}
                  onChange={(e) => void handleSelectWorkspace(e.target.value)}
                  className="bg-transparent text-xs font-medium text-slate-100 focus:outline-none"
                >
                  {workspaces.map((ws) => (
                    <option key={ws.workspace_id} value={ws.workspace_id} className="bg-slate-900">
                      [{ws.workspace_type}] {ws.display_name}
                    </option>
                  ))}
                </select>
              </label>
            )}

            <div className="inline-flex rounded-md border border-slate-800 bg-slate-900 p-0.5 text-xs">
              <button
                type="button"
                aria-pressed={lens === "ops"}
                onClick={() => {
                  setLens("ops");
                  if (groupingMode === "runtime") setGroupingMode("flat");
                }}
                className={`inline-flex items-center gap-1 rounded px-2.5 py-1 font-medium ${
                  lens === "ops" ? "bg-emerald-600 text-white" : "text-slate-300 hover:text-white"
                }`}
              >
                <Eye className="h-3.5 w-3.5" />
                Command Center
              </button>
              <button
                type="button"
                aria-pressed={lens === "command"}
                onClick={() => setLens("command")}
                className={`inline-flex items-center gap-1 rounded px-2.5 py-1 font-medium ${
                  lens === "command" ? "bg-indigo-600 text-white" : "text-slate-300 hover:text-white"
                }`}
              >
                <TerminalSquare className="h-3.5 w-3.5" />
                Mission Control
              </button>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => setActiveTab("board")}
              className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium ${
                activeTab === "board"
                  ? "bg-sky-600 text-white"
                  : "border border-slate-800 bg-slate-900 text-slate-300 hover:bg-slate-800"
              }`}
            >
              <Kanban className="h-3.5 w-3.5" />
              {lens === "ops" ? "Ops Kanban" : "Scrumban"}
            </button>

            <button
              type="button"
              onClick={() => setActiveTab("gates")}
              className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium ${
                activeTab === "gates"
                  ? "bg-rose-600 text-white"
                  : "border border-slate-800 bg-slate-900 text-slate-300 hover:bg-slate-800"
              }`}
            >
              <ShieldCheck className="h-3.5 w-3.5" />
              Gates ({gatesCount})
            </button>

            <button
              type="button"
              onClick={() => setActiveTab("drafts")}
              className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium ${
                activeTab === "drafts"
                  ? "bg-sky-600 text-white"
                  : "border border-slate-800 bg-slate-900 text-slate-300 hover:bg-slate-800"
              }`}
            >
              <FileSearch className="h-3.5 w-3.5" />
              Drafts &amp; Quarantine
              {quarantine && quarantine.pending_audit_count > 0 && (
                <span className="rounded bg-amber-500/25 px-1.5 py-0.5 text-[10px] font-semibold text-amber-200">
                  {quarantine.pending_audit_count}
                </span>
              )}
            </button>

            <button
              type="button"
              onClick={() => setActiveTab("seed")}
              className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium ${
                activeTab === "seed"
                  ? "bg-emerald-600 text-white"
                  : "border border-slate-800 bg-slate-900 text-slate-300 hover:bg-slate-800"
              }`}
            >
              <Sprout className="h-3.5 w-3.5" />
              S.E.E.D.
              {seedOverlay?.configured && activeSeedCount > 0 && (
                <span className="rounded bg-emerald-500/25 px-1.5 py-0.5 text-[10px] font-semibold text-emerald-200">
                  {activeSeedCount}
                </span>
              )}
            </button>

            {lens === "command" && (
              <>
                <button
                  type="button"
                  onClick={() => {
                    setSubagentsOnly(true);
                    setSessionsOpen(true);
                  }}
                  className="inline-flex items-center gap-1.5 rounded-md border border-violet-500/40 bg-violet-500/15 px-3 py-1.5 text-xs font-medium text-violet-200 hover:bg-violet-500/25"
                >
                  <Bot className="h-3.5 w-3.5" />
                  Subagents ({subagentCount})
                </button>

                <button
                  type="button"
                  onClick={() => {
                    setSubagentsOnly(false);
                    setSessionsOpen(true);
                  }}
                  className="inline-flex items-center gap-1.5 rounded-md border border-slate-800 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-200 hover:bg-slate-800"
                >
                  Sessions ({sessions.length})
                </button>
              </>
            )}

            <button
              type="button"
              onClick={() => openLeadOutbox(null)}
              className="inline-flex items-center gap-1.5 rounded-md border border-sky-500/40 bg-sky-500/15 px-3 py-1.5 text-xs font-medium text-sky-200 hover:bg-sky-500/25"
            >
              <MessageSquare className="h-3.5 w-3.5" />
              {defaultLeadRole === "SUBSYSTEM_MANAGER" ? "Talk to Manager" : "Talk to DAVINCI"}
            </button>

            <button
              type="button"
              onClick={() => void refreshAll()}
              title="Refresh"
              className="rounded-md border border-slate-800 bg-slate-900 p-1.5 text-slate-300 hover:bg-slate-800"
            >
              <RefreshCw className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
        <div className="border-t border-slate-800/80 bg-slate-900/50">
          <div className="mx-auto flex max-w-[1600px] flex-wrap items-center gap-2 px-4 py-1.5 text-[11px]">
            <span className="font-semibold uppercase tracking-wider text-slate-400">
              Roadmap
            </span>
            {milestoneProgress.map((m) => (
              <span
                key={m.id}
                className={`inline-flex items-center gap-1 rounded px-2 py-0.5 font-mono font-medium ${
                  m.state === "done"
                    ? "bg-emerald-500/15 text-emerald-300 ring-1 ring-emerald-500/30"
                    : m.state === "active"
                      ? "bg-sky-500/20 text-sky-200 ring-1 ring-sky-500/40"
                      : "bg-slate-800 text-slate-400"
                }`}
              >
                {m.id}: {m.state === "done" ? "Done" : m.state === "active" ? "Active" : "Planned"}
                {m.seedCandidates > 0 && (
                  <span
                    title="Local-only S.E.E.D. incubating candidates tagged for this milestone"
                    className="ml-1 rounded bg-slate-950/60 px-1 text-[10px] text-emerald-300"
                  >
                    +{m.seedCandidates} seed
                  </span>
                )}
              </span>
            ))}
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-[1600px] p-4">
        {error && (
          <div className="mb-4 rounded-lg border border-rose-500/40 bg-rose-500/15 p-3 text-xs text-rose-200">
            {error}
          </div>
        )}

        {activeTab === "board" ? (
          snapshot ? (
            <ScrumbanBoard
              snapshot={snapshot}
              sprints={sprints}
              lens={lens}
              groupingMode={groupingMode}
              selectedSprintId={selectedSprintId}
              onSelectSprint={setSelectedSprintId}
              onChangeGroupingMode={setGroupingMode}
              onOpenTransition={setTransitionItem}
              onTalkAboutItem={(item, prefill) => openLeadOutbox(item.item_id, prefill)}
            />
          ) : (
            <p className="py-12 text-center text-xs text-slate-400">Loading Mission Control snapshot...</p>
          )
        ) : activeTab === "gates" ? (
          snapshot ? (
            <GatesPanel
              snapshot={snapshot}
              onOpenTransition={setTransitionItem}
              onTalkAboutItem={(item, prefill) => openLeadOutbox(item.item_id, prefill)}
            />
          ) : (
            <p className="py-12 text-center text-xs text-slate-400">Loading Gates queue...</p>
          )
        ) : activeTab === "drafts" ? (
          <DraftReviewPanel
            key={activeWorkspaceId}
            quarantine={quarantine}
            initialDraftPath={initialDraftPath}
          />
        ) : (
          <section className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-800 bg-slate-900/70 p-4">
              <div>
                <h2 className="flex items-center gap-2 text-sm font-semibold text-emerald-300">
                  <Sprout className="h-4 w-4" />
                  S.E.E.D. Incubator Submenu
                  <span className="rounded bg-slate-800 px-2 py-0.5 font-mono text-[10px] text-slate-300">
                    Local-Only · Read-Only · Frontmatter Metadata Only
                  </span>
                </h2>
                <p className="mt-1 text-xs text-slate-400">
                  Ideas stay isolated from active Sprint WIP until you explicitly promote them from a MOVE session.
                </p>
              </div>
              <div className="inline-flex rounded-md border border-slate-800 bg-slate-950 p-0.5 text-xs">
                {(["all", "project", "continuous"] as const).map((m) => (
                  <button
                    key={m}
                    type="button"
                    onClick={() => setSeedModeFilter(m)}
                    className={`rounded px-2.5 py-1 font-medium capitalize ${
                      seedModeFilter === m ? "bg-emerald-600 text-white" : "text-slate-300 hover:text-white"
                    }`}
                  >
                    {m === "all" ? "All" : m === "project" ? "Project (Sprint)" : "Continuous (Ops)"}
                  </button>
                ))}
              </div>
            </div>

            {!seedOverlay?.configured ? (
              <div className="rounded-lg border border-slate-800 bg-slate-900/40 p-6 text-center text-xs text-slate-400">
                No local <code className="text-slate-200">SEED_VAULT</code> configured for Sync-Tower. Set{" "}
                <code className="text-slate-200">$env:SEED_VAULT</code> before launching Sync-Tower to inspect incubating ideas locally.
              </div>
            ) : (
              <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
                {seedOverlay.items
                  .filter((it) => seedModeFilter === "all" || it.work_mode === seedModeFilter)
                  .map((it) => {
                    const promotePrompt = `Promote ${it.id} ("${it.title}") from S.E.E.D. into MOVE via cap-seed and scripts/seed_to_move_item.py.`;
                    return (
                      <article
                        key={it.id}
                        className="flex flex-col justify-between rounded-lg border border-slate-800 bg-slate-900/60 p-3.5"
                      >
                        <div>
                          <div className="flex flex-wrap items-center justify-between gap-1.5">
                            <span className="font-mono text-xs font-semibold text-emerald-300">{it.id}</span>
                            <div className="flex flex-wrap items-center gap-1">
                              <span className="rounded bg-slate-800 px-1.5 py-0.5 font-mono text-[10px] text-slate-200">
                                {it.stage}
                              </span>
                              <span className="rounded bg-slate-800 px-1.5 py-0.5 font-mono text-[10px] text-sky-300">
                                {it.work_mode || "project"}
                              </span>
                              {it.roadmap_ref && (
                                <span className="rounded bg-indigo-500/20 px-1.5 py-0.5 font-mono text-[10px] text-indigo-200">
                                  {it.roadmap_ref}
                                </span>
                              )}
                            </div>
                          </div>
                          <h3 className="mt-2 text-xs font-medium text-slate-100">{it.title}</h3>
                          <p className="mt-1.5 font-mono text-[10px] text-slate-400">
                            pri:{it.priority} · holon:{it.target_holon || "-"}
                            {it.appetite ? ` · appetite:${it.appetite}` : ""}
                            {it.horizon ? ` · horizon:${it.horizon}` : ""}
                          </p>
                        </div>

                        <div className="mt-3 flex items-center justify-between border-t border-slate-800/80 pt-2.5">
                          {it.stage === "closed" && it.resolution === "promoted" ? (
                            <span className="font-mono text-[10px] text-emerald-400">
                              Promoted → {it.promoted_to}
                            </span>
                          ) : (
                            <button
                              type="button"
                              onClick={() => {
                                void navigator.clipboard?.writeText(promotePrompt);
                                setCopiedSeedId(it.id);
                                setTimeout(() => setCopiedSeedId((cur) => (cur === it.id ? null : cur)), 2000);
                              }}
                              className="inline-flex items-center gap-1 rounded border border-emerald-500/40 bg-emerald-500/15 px-2 py-1 text-[11px] font-medium text-emerald-200 hover:bg-emerald-500/25"
                            >
                              <Copy className="h-3 w-3" />
                              {copiedSeedId === it.id ? "Copied Promote Prompt" : "Copy Promote Prompt"}
                            </button>
                          )}
                          <span className="font-mono text-[10px] text-slate-500">{it.updated}</span>
                        </div>
                      </article>
                    );
                  })}
              </div>
            )}
          </section>
        )}
      </main>
      {brand && signature && (
        <footer className="mx-auto flex max-w-[1600px] flex-wrap items-center gap-x-4 gap-y-1 border-t border-slate-800 px-4 py-6 text-sm text-slate-300">
          <span className="text-xs font-bold uppercase tracking-widest text-sky-300">{brand}</span>
          {signature}
        </footer>
      )}

      {transitionItem && (
        <TransitionModal
          item={transitionItem}
          onClose={() => setTransitionItem(null)}
          onSubmit={submitTransition}
        />
      )}

      <OutboxDrawer
        open={outboxOpen}
        messages={outboxMessages}
        initialItemId={outboxItemId}
        initialPrompt={outboxPrompt}
        defaultRole={defaultLeadRole}
        onClose={() => setOutboxOpen(false)}
        onDispatch={dispatchOutbox}
      />

      <LiveSessionsDrawer
        open={sessionsOpen}
        sessions={sessions}
        subagentsOnly={subagentsOnly}
        onToggleSubagentsOnly={() => setSubagentsOnly((v) => !v)}
        onClose={() => setSessionsOpen(false)}
      />
    </div>
  );
}
