import { useCallback, useEffect, useRef, useState } from "react";
import {
  Clock,
  Compass,
  FileSearch,
  KanbanSquare,
  Layers,
  Map as MapIcon,
  MessageSquarePlus,
  Radio,
  RefreshCw,
  Search,
  ShieldCheck,
  Sprout,
} from "lucide-react";
import { api } from "./api/client";
import { ArtifactInspectorPanel } from "./components/ArtifactInspectorPanel";
import { GatesQueuePanel } from "./components/GatesQueuePanel";
import { ItemDetailDrawer } from "./components/ItemDetailDrawer";
import { MissionBriefPanel } from "./components/MissionBriefPanel";
import { MissionControlBoardPanel } from "./components/MissionControlBoardPanel";
import { OperationsBoardPanel } from "./components/OperationsBoardPanel";
import { OutboxDrawer } from "./components/OutboxDrawer";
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

const NAV_ITEMS: { id: ViewId; label: string; keyHint: string; icon: typeof Compass }[] = [
  { id: "brief", label: "Mission Brief", keyHint: "1", icon: Compass },
  { id: "mission", label: "Mission Control", keyHint: "2", icon: KanbanSquare },
  { id: "operations", label: "Operations", keyHint: "3", icon: Layers },
  { id: "roadmap", label: "Roadmap & Sprints", keyHint: "4", icon: MapIcon },
  { id: "approvals", label: "Approvals & Reviews", keyHint: "5", icon: ShieldCheck },
  { id: "sessions", label: "Session History", keyHint: "6", icon: Clock },
  { id: "artifacts", label: "Artifact Inspector", keyHint: "7", icon: FileSearch },
  { id: "seed", label: "S.E.E.D.", keyHint: "8", icon: Sprout },
];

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
  const [outboxOpen, setOutboxOpen] = useState(false);
  const [outboxState, setOutboxState] = useState<OutboxStateResponse>({
    participants: [],
    roles: [],
    messages: [],
    receipts: [],
  });
  const [outboxInitialItemId, setOutboxInitialItemId] = useState<string | null>(null);
  const [outboxInitialPrompt, setOutboxInitialPrompt] = useState<string | null>(null);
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
        return;
      }
      if (inInput) return;
      if (e.key === "/") {
        e.preventDefault();
        searchRef.current?.focus();
      } else if (e.key === "r") {
        handleRefresh();
      } else if (e.key === "o") {
        setOutboxOpen((prev) => !prev);
      } else if (e.key >= "1" && e.key <= "8") {
        const idx = Number(e.key) - 1;
        setView(NAV_ITEMS[idx].id);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [handleRefresh]);

  const handleOpenArtifact = useCallback((path: string) => {
    setArtifactPath(path);
    setView("artifacts");
    const url = new URL(window.location.href);
    url.searchParams.set("view", "artifacts");
    url.searchParams.set("path", path);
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
              <div className="st-monogram w-9 h-9 rounded-full flex items-center justify-center text-xl shrink-0">
                M
              </div>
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
                  onClick={() => setView(item.id)}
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
                  <span className="inline-flex items-center gap-1.5 shrink-0">
                    {item.id === "sessions" && liveAlertTotal > 0 && (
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
                        {hasActiveLive ? activeCount : liveAlertTotal}
                      </span>
                    )}
                    <kbd
                      className={`hidden md:inline font-mono text-[10px] px-1.5 py-0.5 rounded border ${
                        active
                          ? "bg-black/25 text-st-fg border-white/20"
                          : "bg-st-bg text-st-muted-fg border-st-border"
                      }`}
                    >
                      {item.keyHint}
                    </kbd>
                  </span>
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
          <div>Keys: 1–8 · o · / · r · Esc</div>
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
                onClick={() => setView("sessions")}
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
                    setView("mission");
                  }
                }}
                placeholder="Search items (/)…"
                aria-label="Search work items"
                className="text-xs font-mono bg-st-card border border-st-border rounded-md pl-8 pr-2.5 py-1.5 text-st-fg placeholder:text-st-muted-fg w-44 sm:w-56"
              />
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
                  onSwitchView={(v) => setView(v)}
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
                  searchQuery={searchQuery}
                  onSelectItem={setSelectedItem}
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
                  onPathChange={handleArtifactPathChange}
                />
              )}
              {view === "seed" && <SeedPanel refreshNonce={refreshNonce} />}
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
