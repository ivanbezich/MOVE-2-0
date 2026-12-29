import { useCallback, useEffect, useRef, useState } from "react";
import {
  ArrowUpRight,
  Check,
  Clock,
  Compass,
  Copy,
  Database,
  FileSearch,
  Inbox,
  KanbanSquare,
  Layers,
  Map as MapIcon,
  MessageSquarePlus,
  Moon,
  Radio,
  RefreshCw,
  Search,
  ShieldCheck,
  Sprout,
  Terminal,
} from "lucide-react";
import { api } from "./api/client";
import { ArtifactInspectorPanel } from "./components/ArtifactInspectorPanel";
import { GatesQueuePanel } from "./components/GatesQueuePanel";
import { InboxPanel } from "./components/InboxPanel";
import { ItemDetailDrawer } from "./components/ItemDetailDrawer";
import { MissionBriefPanel } from "./components/MissionBriefPanel";
import { MissionControlBoardPanel } from "./components/MissionControlBoardPanel";
import { NightCrewPanel } from "./components/NightCrewPanel";
import { OperationsBoardPanel } from "./components/OperationsBoardPanel";
import { OutboxDrawer } from "./components/OutboxDrawer";
import { ResourcesHubPanel } from "./components/ResourcesHubPanel";
import { RoadmapSprintsPanel } from "./components/RoadmapSprintsPanel";
import { SeedPanel } from "./components/SeedPanel";
import { SessionHistoryPanel } from "./components/SessionHistoryPanel";
import type {
  LiveSessionsResponse,
  OutboxDispatchRequest,
  OutboxStateResponse,
  OverviewResponse,
  ViewId,
  WorkItem,
  WorkspaceSummary,
} from "./types/mvp";

const NAV_ITEMS: { id: ViewId; label: string; icon: typeof Compass }[] = [
  { id: "brief", label: "Mission Brief", icon: Compass },
  { id: "operations", label: "Operations", icon: Layers },
  { id: "inbox", label: "Inbox", icon: Inbox },
  { id: "mission", label: "Mission Control", icon: KanbanSquare },
  { id: "roadmap", label: "Roadmap & Sprints", icon: MapIcon },
  { id: "approvals", label: "Approvals & Reviews", icon: ShieldCheck },
  { id: "sessions", label: "Sessions", icon: Clock },
  { id: "artifacts", label: "Artifact Inspector", icon: FileSearch },
  { id: "resources", label: "Resources & Bridges", icon: Database },
  { id: "seed", label: "S.E.E.D.", icon: Sprout },
  { id: "night-crew", label: "Night Crew", icon: Moon },
];

const QUICK_PROMPT_GROUPS: {
  title: string;
  items: { label: string; prompt: string; view?: ViewId; artifactPath?: string }[];
}[] = [
  {
    title: "Roles",
    items: [
      { label: "DAVINCI", prompt: "Call davinci. ", artifactPath: "capabilities/skills/davinci/SKILL.md" },
      { label: "AI Systems Engineer", prompt: "Call ai-systems-engineer. ", artifactPath: "capabilities/skills/ai-systems-engineer/SKILL.md" },
      { label: "Solution Architect", prompt: "Call solution-architect. ", artifactPath: "capabilities/skills/solution-architect/SKILL.md" },
      { label: "Business & Org", prompt: "Call business-org-architect. ", artifactPath: "capabilities/skills/business-org-architect/SKILL.md" },
      { label: "UX/UI Engineer", prompt: "Call ux-ui-engineer. ", artifactPath: "capabilities/skills/ux-ui-engineer/SKILL.md" },
      { label: "GALILEO", prompt: "Call galileo to research: ", artifactPath: "capabilities/skills/galileo/SKILL.md" },
      { label: "SCRIBA", prompt: "Call scriba to truth-check and commit our touched files.", artifactPath: "capabilities/skills/scriba/SKILL.md" },
    ],
  },
  {
    title: "Modules & Actions",
    items: [
      { label: "Status (Weighted Matrix)", prompt: "status", view: "brief" },
      { label: "Quick Help Menu", prompt: "Run py -3 -B scripts/session_banner.py --help-menu and show the output." },
      { label: "S.E.E.D. Capture", prompt: "Park this idea in S.E.E.D.: ", view: "seed" },
      { label: "Onboard Project", prompt: "Start project onboarding using docs/operational/onboarding-projects.md for: ", artifactPath: "docs/operational/onboarding-projects.md" },
      { label: "Onboard Business", prompt: "Continue Tier B business onboarding (in dev): " },
      { label: "Run Harvest", prompt: "Run harvest on pending quarantine seals.", artifactPath: "capabilities/skills/harvest/SKILL.md" },
      { label: "Session Closeout", prompt: "Run session-closeout-sync and commit touched files via scriba.", artifactPath: "capabilities/skills/session-closeout-sync/SKILL.md" },
    ],
  },
  {
    title: "Modes",
    items: [
      { label: "Express (<=2f)", prompt: "Use Express fast-track mode: ", artifactPath: "governance/core-lifecycle.md" },
      { label: "Hotfix", prompt: "Use Hotfix mode for live bug: ", artifactPath: "governance/core-lifecycle.md" },
      { label: "DAVINCI Takeover", prompt: "Run DAVINCI Takeover (Spec-to-Ship) on: ", artifactPath: "governance/core-lifecycle.md" },
      { label: "Governed", prompt: "Use Governed C.O.R.E. lane for: ", artifactPath: "governance/core-lifecycle.md" },
    ],
  },
];

async function copyTextToClipboard(text: string): Promise<boolean> {
  if (navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // Fall through to execCommand fallback
    }
  }
  const textarea = document.createElement("textarea");
  textarea.value = text;
  textarea.readOnly = true;
  textarea.style.position = "fixed";
  textarea.style.top = "0";
  textarea.style.left = "0";
  textarea.style.opacity = "0";
  textarea.style.pointerEvents = "none";
  document.body.appendChild(textarea);
  try {
    textarea.focus();
    textarea.select();
    textarea.setSelectionRange(0, text.length);
    return document.execCommand("copy");
  } catch {
    return false;
  } finally {
    document.body.removeChild(textarea);
  }
}

export default function App() {
  const params = new URLSearchParams(window.location.search);
  const initialView = (params.get("view") as ViewId) || "brief";
  const initialArtifact = params.get("path");

  const [view, setView] = useState<ViewId>(
    NAV_ITEMS.some((n) => n.id === initialView) ? initialView : "brief"
  );
  const [overview, setOverview] = useState<OverviewResponse | null>(null);
  const [liveSessions, setLiveSessions] = useState<LiveSessionsResponse | null>(null);
  const [workspaces, setWorkspaces] = useState<WorkspaceSummary[]>([]);
  const [activeWs, setActiveWs] = useState("move-common");
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedItem, setSelectedItem] = useState<WorkItem | null>(null);
  const [artifactPath, setArtifactPath] = useState<string | null>(initialArtifact);
  const [artifactRoot, setArtifactRoot] = useState<string | null>(null);
  const [outboxOpen, setOutboxOpen] = useState(false);
  const [promptsOpen, setPromptsOpen] = useState(false);
  const [copiedPrompt, setCopiedPrompt] = useState<string | null>(null);
  const [outboxState, setOutboxState] = useState<OutboxStateResponse>({
    participants: [],
    roles: [],
    messages: [],
    receipts: [],
  });
  const [outboxInitialItemId, setOutboxInitialItemId] = useState<string | null>(null);
  const [outboxInitialPrompt, setOutboxInitialPrompt] = useState<string | null>(null);
  const [inboxActionCount, setInboxActionCount] = useState<number>(0);
  const [sseConnected, setSseConnected] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [refreshNonce, setRefreshNonce] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const searchRef = useRef<HTMLInputElement>(null);

  const refreshLiveSessions = useCallback(async () => {
    try {
      const ls = await api.getLiveSessions();
      setLiveSessions(ls);
    } catch {
      // Tolerate transient failures while backend restarts
    }
  }, []);

  const loadAll = useCallback(async () => {
    api
      .getInbox()
      .then((ib) => setInboxActionCount(ib.summary.actionable_total))
      .catch(() => {});
    try {
      const [ov, ws, ob, ls] = await Promise.all([
        api.getOverview(),
        api.getWorkspaces(),
        api.getOutbox().catch(() => null),
        api.getLiveSessions().catch(() => null),
      ]);
      setOverview(ov);
      setWorkspaces(ws.workspaces);
      setActiveWs(ws.active_workspace_id);
      if (ob) setOutboxState(ob);
      if (ls) setLiveSessions(ls);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  useEffect(() => {
    if (!outboxOpen) return;
    api.getOutbox().then(setOutboxState).catch(() => {});
  }, [outboxOpen]);

  useEffect(() => {
    const es = new EventSource("/api/stream");
    es.onopen = () => setSseConnected(true);
    es.onerror = () => setSseConnected(false);
    es.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data || "{}") as { event?: string };
        if (payload.event === "live_sessions_changed") {
          refreshLiveSessions();
          return;
        }
        if (payload.event === "snapshot_changed") {
          loadAll();
          setRefreshNonce((n) => n + 1);
          return;
        }
      } catch {
        // Fallback if SSE payload is non-JSON
      }
      loadAll();
      setRefreshNonce((n) => n + 1);
    };
    return () => es.close();
  }, [loadAll, refreshLiveSessions]);

  const handleRefresh = useCallback(async () => {
    setRefreshing(true);
    try {
      const [fresh] = await Promise.all([
        api.refreshSnapshot(),
        refreshLiveSessions(),
      ]);
      setOverview(fresh);
      setRefreshNonce((n) => n + 1);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setRefreshing(false);
    }
  }, [refreshLiveSessions]);

  // Keyboard shortcuts: 1-7 switch views, / focuses search, r refreshes, Esc closes drawer
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement | null)?.tagName;
      const inInput = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
      if (e.key === "Escape") {
        setSelectedItem(null);
        setOutboxOpen(false);
        setPromptsOpen(false);
        return;
      }
      if (inInput) return;
      if (e.key === "/") {
        e.preventDefault();
        searchRef.current?.focus();
      } else if (e.key === "r") {
        handleRefresh();
      } else if (e.key === "i") {
        navigateView("inbox");
      } else if (e.key === "o") {
        setOutboxOpen((prev) => !prev);
      } else if (e.key >= "1" && e.key <= "9") {
        const idx = Number(e.key) - 1;
        if (idx < NAV_ITEMS.length) {
          navigateView(NAV_ITEMS[idx].id);
        }
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [handleRefresh]);

  const navigateView = useCallback((nextView: ViewId) => {
    setView(nextView);
    const url = new URL(window.location.href);
    if (nextView === "brief") {
      url.searchParams.delete("view");
    } else {
      url.searchParams.set("view", nextView);
    }
    if (nextView !== "artifacts") {
      url.searchParams.delete("path");
    }
    window.history.replaceState({}, "", url.toString());
  }, []);

  const handleOpenArtifact = useCallback((path: string) => {
    setArtifactPath(path);
    setView("artifacts");
    const url = new URL(window.location.href);
    url.searchParams.set("view", "artifacts");
    url.searchParams.set("path", path);
    window.history.replaceState({}, "", url.toString());
  }, []);

  const handleOpenArtifactRoot = useCallback((root: string) => {
    setArtifactRoot(root);
    setArtifactPath(null);
    setView("artifacts");
    const url = new URL(window.location.href);
    url.searchParams.set("view", "artifacts");
    url.searchParams.set("root", root);
    url.searchParams.delete("path");
    window.history.replaceState({}, "", url.toString());
  }, []);

  const handleArtifactPathChange = useCallback((path: string) => {
    const url = new URL(window.location.href);
    url.searchParams.set("view", "artifacts");
    url.searchParams.set("path", path);
    window.history.replaceState({}, "", url.toString());
  }, []);

  const handleDispatchItem = useCallback((item: WorkItem) => {
    setOutboxInitialItemId(item.item_id);
    setOutboxInitialPrompt(`Review / advance ${item.item_id}: ${item.title}`);
    setOutboxOpen(true);
  }, []);

  const handleDispatchOutbox = useCallback(async (req: OutboxDispatchRequest) => {
    const res = await api.dispatchOutbox(req);
    setOutboxState({
      participants: res.participants,
      roles: res.roles,
      messages: res.messages,
      receipts: res.receipts,
      ai_bus_inbox: res.ai_bus_inbox,
    });
  }, []);

  const handleCopyQuickPrompt = useCallback(async (prompt: string) => {
    const ok = await copyTextToClipboard(prompt);
    if (!ok) return;
    setCopiedPrompt(prompt);
    window.setTimeout(() => {
      setCopiedPrompt((curr) => (curr === prompt ? null : curr));
    }, 1500);
  }, []);

  const handleWorkspaceChange = async (wsId: string) => {
    setRefreshing(true);
    try {
      const res = await api.selectWorkspace(wsId);
      setActiveWs(wsId);
      setOverview(res.overview);
      setRefreshNonce((n) => n + 1);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setRefreshing(false);
    }
  };

  const activeCount = liveSessions?.active_count ?? 0;
  const awaitingCount = liveSessions?.awaiting_human_count ?? 0;
  const staleCount = liveSessions?.stale_count ?? 0;
  const liveAlertTotal = activeCount + awaitingCount + staleCount;
  const hasActiveLive = activeCount > 0;
  const hasAmberLive = staleCount > 0 || awaitingCount > 0;
  const livePillLabel = [
    activeCount > 0 ? `${activeCount} active` : null,
    awaitingCount > 0 ? `${awaitingCount} awaiting` : null,
    staleCount > 0 ? `${staleCount} stale` : null,
  ]
    .filter(Boolean)
    .join(" · ");

  return (
    <div className="min-h-screen bg-st-bg text-st-fg flex flex-col md:flex-row border-t-[3px] border-st-copper">
      {/* Left Navigation Rail */}
      <nav
        aria-label="Primary navigation"
        className="md:w-60 shrink-0 border-b md:border-b-0 md:border-r border-st-border bg-st-surface flex md:flex-col justify-between"
      >
        <div className="p-3 md:p-4 space-y-4 w-full">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2.5">
              <img src="/move-logo.svg" alt="MOVE logo" className="w-10 h-10 shrink-0" />
              <div>
                <div className="st-heading text-lg leading-tight text-st-fg">Sync-Tower</div>
                <div className="text-[11px] font-mono text-st-muted-fg">MOVE v2.2 · v1.1.0 · :8787</div>
              </div>
            </div>
            <span
              className={`md:hidden inline-flex items-center gap-1 font-mono text-[10px] ${
                sseConnected ? "text-st-mission" : "text-st-muted-fg"
              }`}
            >
              <Radio className="w-3 h-3" />
              {sseConnected ? "LIVE" : "OFF"}
            </span>
          </div>

          <div className="flex md:flex-col gap-1 overflow-x-auto">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const active = view === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => navigateView(item.id)}
                  className={`flex items-center justify-between gap-2 px-3 py-2 rounded-lg text-xs font-medium whitespace-nowrap transition-colors ${
                    active
                      ? "bg-st-copper text-st-fg font-semibold shadow-sm"
                      : "text-st-muted-fg hover:text-st-fg hover:bg-st-card"
                  }`}
                >
                  <span className="inline-flex items-center gap-2">
                    <Icon className="w-4 h-4 shrink-0" />
                    {item.label}
                  </span>
                  {item.id === "inbox" && inboxActionCount > 0 && (
                    <span className="px-1.5 py-0.5 rounded-full font-mono text-[10px] font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/40">
                      {inboxActionCount}
                    </span>
                  )}
                  {item.id === "sessions" && liveAlertTotal > 0 && (
                    <span className="inline-flex items-center gap-1.5 shrink-0">
                      <span
                        title={livePillLabel}
                        className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded-full font-mono text-[10px] font-semibold border ${
                          hasActiveLive
                            ? active
                              ? "bg-emerald-950/70 text-emerald-200 border-emerald-300/40"
                              : "bg-emerald-500/15 text-emerald-300 border-emerald-500/40"
                            : active
                              ? "bg-amber-950/70 text-amber-200 border-amber-300/40"
                              : "bg-amber-500/15 text-amber-300 border-amber-500/40"
                        }`}
                      >
                        <span className="relative flex h-2 w-2">
                          {hasActiveLive && (
                            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
                          )}
                          <span
                            className={`relative inline-flex rounded-full h-2 w-2 ${
                              hasActiveLive ? "bg-emerald-400" : "bg-amber-400"
                            }`}
                          />
                        </span>
                      </span>
                    </span>
                  )}
                </button>
              );
            })}
          </div>
        </div>

        <div className="hidden md:block p-4 border-t border-st-border text-[11px] font-mono text-st-muted-fg space-y-1">
          <div className="flex items-center gap-1.5">
            <Radio className={`w-3.5 h-3.5 ${sseConnected ? "text-st-mission" : "text-st-copper-soft"}`} />
            <span>{sseConnected ? "Live Sync Connected" : "Reconnecting…"}</span>
          </div>
          <div>Keys: i · o · / · r · Esc</div>
        </div>
      </nav>

      {/* Main Content Column */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Telemetry Bar */}
        <header className="border-b border-st-border bg-st-surface/90 px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2.5">
            <select
              value={activeWs}
              onChange={(e) => handleWorkspaceChange(e.target.value)}
              aria-label="Active MOVE workspace"
              className="text-xs font-mono bg-st-card border border-st-border rounded-md px-2.5 py-1.5 text-st-fg"
            >
              {workspaces.map((ws) => (
                <option key={ws.workspace_id} value={ws.workspace_id} disabled={!ws.exists}>
                  {ws.display_name} ({ws.privacy_tier})
                </option>
              ))}
            </select>
            {overview && (
              <span className="font-mono text-xs px-2 py-1 rounded bg-st-card border border-st-border text-st-muted-fg">
                SHA <strong className="text-st-stone">{overview.anchored_sha}</strong>
              </span>
            )}
            {liveAlertTotal > 0 && (
              <button
                type="button"
                onClick={() => navigateView("sessions")}
                title="View live sessions"
                className={`inline-flex items-center gap-1.5 font-mono text-xs px-2.5 py-1 rounded-full border transition-colors ${
                  hasActiveLive
                    ? "bg-emerald-500/15 border-emerald-500/40 text-emerald-300 hover:bg-emerald-500/25"
                    : hasAmberLive
                      ? "bg-amber-500/15 border-amber-500/40 text-amber-300 hover:bg-amber-500/25"
                      : "bg-st-card border-st-border text-st-muted-fg"
                }`}
              >
                <span className="relative flex h-2 w-2 shrink-0">
                  {hasActiveLive && (
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
                  )}
                  <span
                    className={`relative inline-flex rounded-full h-2 w-2 ${
                      hasActiveLive ? "bg-emerald-400" : "bg-amber-400"
                    }`}
                  />
                </span>
                <span>{livePillLabel}</span>
              </button>
            )}
          </div>

          <div className="flex items-center gap-2">
            <div className="relative">
              <Search className="w-3.5 h-3.5 text-st-muted-fg absolute left-2.5 top-2" />
              <input
                ref={searchRef}
                type="text"
                value={searchQuery}
                onChange={(e) => {
                  setSearchQuery(e.target.value);
                  if (view !== "mission" && view !== "operations" && e.target.value.trim()) {
                    navigateView("mission");
                  }
                }}
                placeholder="Search items (/)…"
                aria-label="Search work items"
                className="text-xs font-mono bg-st-card border border-st-border rounded-md pl-8 pr-2.5 py-1.5 text-st-fg placeholder:text-st-muted-fg w-44 sm:w-56"
              />
            </div>
            <div className="relative">
              <button
                type="button"
                onClick={() => setPromptsOpen((prev) => !prev)}
                aria-label="Open 1-click Quick Prompts"
                aria-expanded={promptsOpen}
                className="inline-flex items-center gap-1.5 text-xs font-mono px-2.5 py-1.5 rounded-md border border-st-border bg-st-card hover:border-st-mission text-st-stone"
              >
                <Terminal className="w-3.5 h-3.5 text-st-mission" />
                Prompts
              </button>
              {promptsOpen && (
                <div className="absolute right-0 mt-2 w-80 sm:w-96 z-40 rounded-xl border border-st-border bg-st-surface shadow-2xl p-3 space-y-3">
                  <div className="flex items-center justify-between border-b border-st-border pb-2">
                    <span className="text-xs font-mono font-semibold text-st-fg">
                      Quick Prompts (1-click copy)
                    </span>
                    <button
                      type="button"
                      onClick={() => setPromptsOpen(false)}
                      className="text-[11px] font-mono text-st-muted-fg hover:text-st-fg"
                    >
                      Esc
                    </button>
                  </div>
                  {QUICK_PROMPT_GROUPS.map((group) => (
                    <div key={group.title} className="space-y-1.5">
                      <div className="text-[10px] font-mono uppercase tracking-wider text-st-muted-fg">
                        {group.title}
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        {group.items.map((item) => {
                          const isCopied = copiedPrompt === item.prompt;
                          const hasLink = Boolean(item.view || item.artifactPath);
                          return (
                            <span
                              key={item.label}
                              className={`inline-flex items-center rounded border transition-colors ${
                                isCopied
                                  ? "bg-emerald-500/20 border-emerald-500/50 text-emerald-300"
                                  : "bg-st-card border-st-border hover:border-st-copper-soft text-st-stone"
                              }`}
                            >
                              <button
                                type="button"
                                onClick={() => handleCopyQuickPrompt(item.prompt)}
                                title={`Copy: ${item.prompt}`}
                                className="inline-flex items-center gap-1 text-[11px] font-mono px-2 py-1"
                              >
                                {isCopied ? (
                                  <Check className="w-3 h-3 text-emerald-400 shrink-0" />
                                ) : (
                                  <Copy className="w-3 h-3 text-st-muted-fg shrink-0" />
                                )}
                                <span>{isCopied ? "Copied" : item.label}</span>
                              </button>
                              {hasLink && (
                                <button
                                  type="button"
                                  onClick={() => {
                                    if (item.view) navigateView(item.view);
                                    else if (item.artifactPath) handleOpenArtifact(item.artifactPath);
                                    setPromptsOpen(false);
                                  }}
                                  title={item.view ? `Open ${item.view} view` : `Open ${item.artifactPath}`}
                                  aria-label={`Open ${item.label}`}
                                  className="px-1.5 py-1 border-l border-st-border/70 text-st-muted-fg hover:text-st-mission"
                                >
                                  <ArrowUpRight className="w-3 h-3" />
                                </button>
                              )}
                            </span>
                          );
                        })}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
            <button
              type="button"
              onClick={() => {
                setOutboxInitialItemId(null);
                setOutboxInitialPrompt(null);
                setOutboxOpen(true);
              }}
              aria-label="Open Dispatch Outbox and AI Bus Inbox"
              className="inline-flex items-center gap-1.5 text-xs font-mono px-2.5 py-1.5 rounded-md border border-st-copper/60 bg-st-copper/15 hover:bg-st-copper/25 text-st-copper-soft"
            >
              <MessageSquarePlus className="w-3.5 h-3.5" />
              Outbox / AI Bus
              {outboxState.ai_bus_inbox &&
                (outboxState.ai_bus_inbox.pending_remote.total > 0 ||
                  outboxState.ai_bus_inbox.staged.needs_stamp > 0 ||
                  outboxState.ai_bus_inbox.staged.quarantined > 0) && (
                  <span className="px-1.5 py-0.5 rounded-full text-[10px] font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/40">
                    {outboxState.ai_bus_inbox.pending_remote.total > 0
                      ? outboxState.ai_bus_inbox.pending_remote.total
                      : outboxState.ai_bus_inbox.staged.needs_stamp +
                        outboxState.ai_bus_inbox.staged.quarantined}
                  </span>
                )}
            </button>
            <button
              type="button"
              onClick={handleRefresh}
              disabled={refreshing}
              aria-label="Recompile and refresh snapshot"
              className="inline-flex items-center gap-1.5 text-xs font-mono px-2.5 py-1.5 rounded-md border border-st-border bg-st-card hover:border-st-copper-soft text-st-stone disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${refreshing ? "animate-spin" : ""}`} />
              Refresh
            </button>
          </div>
        </header>

        <main className="p-4 md:p-5 flex-1 overflow-x-hidden">
          {error && (
            <div className="mb-4 rounded-lg border border-st-danger/50 bg-st-danger/10 p-3 text-xs font-mono text-st-danger">
              {error}
            </div>
          )}

          {!overview ? (
            <div className="py-20 text-center text-sm font-mono text-st-muted-fg">
              Loading MOVE Mission Control snapshot…
            </div>
          ) : (
            <>
              {view === "brief" && (
                <MissionBriefPanel
                  overview={overview}
                  liveSessions={liveSessions}
                  onSelectItem={setSelectedItem}
                  onOpenArtifact={handleOpenArtifact}
                  onSwitchView={(v) => navigateView(v)}
                />
              )}
              {view === "mission" && (
                <MissionControlBoardPanel
                  items={overview.items}
                  wipLimits={overview.wip_limits}
                  searchQuery={searchQuery}
                  onSelectItem={setSelectedItem}
                />
              )}
              {view === "operations" && (
                <OperationsBoardPanel
                  items={overview.items}
                  operationsGlidepath={overview.operations_glidepath}
                  searchQuery={searchQuery}
                  onSelectItem={setSelectedItem}
                />
              )}
              {view === "inbox" && (
                <InboxPanel
                  refreshNonce={refreshNonce}
                  searchQuery={searchQuery}
                  onOpenArtifact={handleOpenArtifact}
                  onOpenArtifactRoot={handleOpenArtifactRoot}
                  onOpenOutbox={() => setOutboxOpen(true)}
                />
              )}
              {view === "roadmap" && (
                <RoadmapSprintsPanel
                  items={overview.items}
                  refreshNonce={refreshNonce}
                  onSelectItem={setSelectedItem}
                  onOpenArtifact={handleOpenArtifact}
                />
              )}
              {view === "approvals" && (
                <GatesQueuePanel
                  items={overview.items}
                  onSelectItem={setSelectedItem}
                  onOpenArtifact={handleOpenArtifact}
                />
              )}
              {view === "sessions" && (
                <SessionHistoryPanel
                  liveSessions={liveSessions}
                  refreshNonce={refreshNonce}
                  onOpenArtifact={handleOpenArtifact}
                />
              )}
              {view === "artifacts" && (
                <ArtifactInspectorPanel
                  initialPath={artifactPath}
                  initialRoot={artifactRoot}
                  onPathChange={handleArtifactPathChange}
                />
              )}
              {view === "resources" && (
                <ResourcesHubPanel
                  refreshNonce={refreshNonce}
                  searchQuery={searchQuery}
                  onOpenArtifact={handleOpenArtifact}
                />
              )}
              {view === "seed" && <SeedPanel refreshNonce={refreshNonce} />}
              {view === "night-crew" && (
                <NightCrewPanel
                  refreshNonce={refreshNonce}
                  onOpenArtifact={handleOpenArtifact}
                />
              )}
            </>
          )}
        </main>
      </div>

      <ItemDetailDrawer
        item={selectedItem}
        onClose={() => setSelectedItem(null)}
        onOpenArtifact={handleOpenArtifact}
        onDispatchItem={handleDispatchItem}
        onOverviewUpdated={(ov) => {
          setOverview(ov);
          if (selectedItem) {
            const updated = ov.items.find((i) => i.item_id === selectedItem.item_id) || null;
            setSelectedItem(updated);
          }
        }}
      />

      <OutboxDrawer
        open={outboxOpen}
        participants={outboxState.participants}
        messages={outboxState.messages}
        receipts={outboxState.receipts}
        aiBusInbox={outboxState.ai_bus_inbox}
        initialItemId={outboxInitialItemId}
        initialPrompt={outboxInitialPrompt}
        onClose={() => setOutboxOpen(false)}
        onDispatch={handleDispatchOutbox}
      />
    </div>
  );
}
