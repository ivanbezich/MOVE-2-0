import { useCallback, useEffect, useState } from "react";
import { apiClient } from "../api/client";
import type {
  HealthResponse,
  LiveSession,
  MissionControlSnapshot,
  OutboxDispatchRequest,
  OutboxMessage,
  QuarantineResponse,
  SeedOverlayResponse,
  SprintSummary,
  TransitionRequest,
  WorkspaceSummary,
} from "../types/visualizer";

export interface SyncTowerDataState {
  health: HealthResponse | null;
  workspaces: WorkspaceSummary[];
  activeWorkspaceId: string;
  activeWorkspace: WorkspaceSummary | undefined;
  snapshot: MissionControlSnapshot | null;
  sprints: SprintSummary[];
  selectedSprintId: string;
  setSelectedSprintId: (sprintId: string) => void;
  sessions: LiveSession[];
  outboxMessages: OutboxMessage[];
  quarantine: QuarantineResponse | null;
  seedOverlay: SeedOverlayResponse | null;
  sseConnected: boolean;
  error: string | null;
  refreshAll: () => Promise<void>;
  selectWorkspace: (workspaceId: string) => Promise<void>;
  transitionItem: (itemId: string, payload: TransitionRequest) => Promise<void>;
  dispatchOutbox: (req: OutboxDispatchRequest) => Promise<void>;
}

/**
 * Manages Sync-Tower backend data loading, SSE live event subscriptions,
 * and workspace, snapshot, session, outbox, and quarantine state.
 */
export function useSyncTowerData(): SyncTowerDataState {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [workspaces, setWorkspaces] = useState<WorkspaceSummary[]>([]);
  const [activeWorkspaceId, setActiveWorkspaceId] = useState<string>("move-common");
  const [snapshot, setSnapshot] = useState<MissionControlSnapshot | null>(null);
  const [sprints, setSprints] = useState<SprintSummary[]>([]);
  const [selectedSprintId, setSelectedSprintId] = useState<string>("");
  const [sessions, setSessions] = useState<LiveSession[]>([]);
  const [outboxMessages, setOutboxMessages] = useState<OutboxMessage[]>([]);
  const [quarantine, setQuarantine] = useState<QuarantineResponse | null>(null);
  const [seedOverlay, setSeedOverlay] = useState<SeedOverlayResponse | null>(null);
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

  const loadQuarantine = useCallback(async () => {
    const res = await apiClient.getQuarantine();
    setQuarantine(res);
  }, []);

  const loadSeedOverlay = useCallback(async () => {
    try {
      const res = await apiClient.getSeedOverlay();
      setSeedOverlay(res);
    } catch {
      setSeedOverlay(null);
    }
  }, []);

  const refreshAll = useCallback(async () => {
    try {
      setError(null);
      const [h, ws, sp] = await Promise.all([
        apiClient.getHealth(),
        apiClient.listWorkspaces(),
        apiClient.getSprints(),
        loadSnapshot(selectedSprintId),
        loadSessions(),
        loadOutbox(),
        loadQuarantine(),
        loadSeedOverlay(),
      ]);
      setHealth(h);
      setWorkspaces(ws.workspaces);
      setActiveWorkspaceId(ws.active_workspace_id);
      setSprints(sp.sprints);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load MOVE 2.1 Sync-Tower data");
    }
  }, [loadOutbox, loadQuarantine, loadSeedOverlay, loadSessions, loadSnapshot, selectedSprintId]);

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
  }, [activeWorkspaceId, loadOutbox, loadSessions, loadSnapshot, selectedSprintId]);

  const selectWorkspace = useCallback(
    async (workspaceId: string) => {
      try {
        setError(null);
        setSelectedSprintId("");
        const res = await apiClient.selectWorkspace(workspaceId);
        setActiveWorkspaceId(res.active_workspace_id);
        setSnapshot(res.snapshot);
        await refreshAll();
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to switch workspace");
      }
    },
    [refreshAll]
  );

  const transitionItem = useCallback(
    async (itemId: string, payload: TransitionRequest) => {
      const res = await apiClient.transitionItem(itemId, payload);
      if (selectedSprintId) {
        await loadSnapshot(selectedSprintId);
      } else {
        setSnapshot(res.snapshot);
      }
    },
    [loadSnapshot, selectedSprintId]
  );

  const dispatchOutbox = useCallback(
    async (req: OutboxDispatchRequest) => {
      await apiClient.dispatchOutbox(req);
      await loadOutbox();
    },
    [loadOutbox]
  );

  const activeWorkspace = workspaces.find((w) => w.workspace_id === activeWorkspaceId);

  return {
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
    transitionItem,
    dispatchOutbox,
  };
}
