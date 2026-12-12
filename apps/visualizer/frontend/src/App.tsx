import { useCallback, useEffect, useState } from "react";
import { Activity, Bot, FileSearch, Kanban, MessageSquare, RefreshCw } from "lucide-react";
import { apiClient } from "./api/client";
import { DraftReviewPanel } from "./components/DraftReviewPanel";
import { LiveSessionsDrawer } from "./components/LiveSessionsDrawer";
import { OutboxDrawer } from "./components/OutboxDrawer";
import { ScrumbanBoard } from "./components/ScrumbanBoard";
import { TransitionModal } from "./components/TransitionModal";
import type {
  HealthResponse,
  LiveSession,
  MissionControlSnapshot,
  OutboxDispatchRequest,
  OutboxMessage,
  SprintSummary,
  TransitionRequest,
  WorkItem,
} from "./types/visualizer";

export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [snapshot, setSnapshot] = useState<MissionControlSnapshot | null>(null);
  const [sprints, setSprints] = useState<SprintSummary[]>([]);
  const [sessions, setSessions] = useState<LiveSession[]>([]);
  const [outboxMessages, setOutboxMessages] = useState<OutboxMessage[]>([]);

  const [selectedSprintId, setSelectedSprintId] = useState<string>("");
  const [groupBySprint, setGroupBySprint] = useState<boolean>(false);
  const [activeTab, setActiveTab] = useState<"board" | "drafts">("board");

  const [transitionItem, setTransitionItem] = useState<WorkItem | null>(null);
  const [outboxOpen, setOutboxOpen] = useState(false);
  const [outboxItemId, setOutboxItemId] = useState<string | null>(null);
  const [sessionsOpen, setSessionsOpen] = useState(false);
  const [subagentsOnly, setSubagentsOnly] = useState(false);

  const [sseConnected, setSseConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadSnapshot = useCallback(async (sprintId?: string) => {
    const snap = await apiClient.getSnapshot(sprintId || undefined);
    setSnapshot(snap);
  }, []);

  const loadSessions = useCallback(async () => {
    const res = await apiClient.listSessions(false);
    setSessions(res.sessions);
  }, []);

  const loadOutbox = useCallback(async () => {
    const res = await apiClient.listOutbox();
    setOutboxMessages(res.messages);
  }, []);

  const refreshAll = useCallback(async () => {
    try {
      setError(null);
      const [h, sp] = await Promise.all([
        apiClient.getHealth(),
        apiClient.getSprints(),
        loadSnapshot(selectedSprintId),
        loadSessions(),
        loadOutbox(),
      ]);
      setHealth(h);
      setSprints(sp.sprints);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load MOVE Visualizer data");
    }
  }, [loadOutbox, loadSessions, loadSnapshot, selectedSprintId]);

  useEffect(() => {
    void refreshAll();
  }, [refreshAll]);

  useEffect(() => {
    const unsubscribe = apiClient.subscribeEvents(
      {
        heartbeat: () => setSseConnected(true),
        snapshot_updated: () => {
          void loadSnapshot(selectedSprintId);
        },
        sessions_updated: () => {
          void loadSessions();
        },
        outbox_updated: () => {
          void loadOutbox();
        },
      },
      () => setSseConnected(false)
    );
    return unsubscribe;
  }, [loadOutbox, loadSessions, loadSnapshot, selectedSprintId]);

  const handleTransition = async (itemId: string, payload: TransitionRequest) => {
    const res = await apiClient.transitionItem(itemId, payload);
    if (selectedSprintId) {
      await loadSnapshot(selectedSprintId);
    } else {
      setSnapshot(res.snapshot);
    }
  };

  const handleDispatchOutbox = async (req: OutboxDispatchRequest) => {
    await apiClient.dispatchOutbox(req);
    await loadOutbox();
  };

  const subagentCount = sessions.filter(
    (s) => s.is_subagent === true || s.parent_session_id !== null
  ).length;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="sticky top-0 z-30 border-b border-slate-800 bg-slate-950/90 backdrop-blur">
        <div className="mx-auto flex max-w-[1600px] flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div className="flex items-center gap-3">
            <Activity className="h-5 w-5 text-sky-400" />
            <div>
              <h1 className="text-sm font-bold tracking-tight text-slate-100">
                MOVE 2.0 Maintenance Visualizer
              </h1>
              <p className="font-mono text-[11px] text-slate-400">
                sha:{health?.anchored_sha ?? "..."} · hash:{snapshot?.projection_hash ?? "..."} ·{" "}
                <span className={sseConnected ? "text-emerald-400" : "text-amber-400"}>
                  {sseConnected ? "SSE Live" : "SSE Connecting"}
                </span>
              </p>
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
              Scrumban Board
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
              Draft Review
            </button>

            <button
              type="button"
              onClick={() => {
                setSubagentsOnly(true);
                setSessionsOpen(true);
              }}
              className="inline-flex items-center gap-1.5 rounded-md border border-violet-500/40 bg-violet-500/15 px-3 py-1.5 text-xs font-medium text-violet-200 hover:bg-violet-500/25"
            >
              <Bot className="h-3.5 w-3.5" />
              Subagents Only ({subagentCount})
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

            <button
              type="button"
              onClick={() => {
                setOutboxItemId(null);
                setOutboxOpen(true);
              }}
              className="inline-flex items-center gap-1.5 rounded-md border border-sky-500/40 bg-sky-500/15 px-3 py-1.5 text-xs font-medium text-sky-200 hover:bg-sky-500/25"
            >
              <MessageSquare className="h-3.5 w-3.5" />
              Talk to DAVINCI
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
              selectedSprintId={selectedSprintId}
              groupBySprint={groupBySprint}
              onSelectSprint={setSelectedSprintId}
              onToggleGroupBySprint={() => setGroupBySprint((v) => !v)}
              onOpenTransition={setTransitionItem}
              onTalkAboutItem={(item) => {
                setOutboxItemId(item.item_id);
                setOutboxOpen(true);
              }}
            />
          ) : (
            <p className="py-12 text-center text-xs text-slate-400">Loading Mission Control snapshot...</p>
          )
        ) : (
          <DraftReviewPanel />
        )}
      </main>

      {transitionItem && (
        <TransitionModal
          item={transitionItem}
          onClose={() => setTransitionItem(null)}
          onSubmit={handleTransition}
        />
      )}

      <OutboxDrawer
        open={outboxOpen}
        messages={outboxMessages}
        initialItemId={outboxItemId}
        onClose={() => setOutboxOpen(false)}
        onDispatch={handleDispatchOutbox}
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
