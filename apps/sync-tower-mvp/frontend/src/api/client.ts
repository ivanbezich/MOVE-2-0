import type {
  AiBusInboxState,
  ArtifactDocument,
  ArtifactEntry,
  ContinuityEvent,
  LiveSessionsResponse,
  NightCrewRun,
  NightCrewStateResponse,
  OutboxDispatchRequest,
  OutboxMessage,
  OutboxStateResponse,
  OverviewResponse,
  QuarantineSeal,
  RoadmapResponse,
  SeedOverlayResponse,
  SessionHistoryResponse,
  WorkspaceSummary,
} from "../types/mvp";

async function fetchJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error((data as { error?: string }).error || `HTTP ${res.status}`);
  }
  return data as T;
}

export const api = {
  getOverview: () => fetchJson<OverviewResponse>("/api/overview"),
  getRoadmap: () => fetchJson<RoadmapResponse>("/api/roadmap"),
  getSessions: (limit = 100) => fetchJson<SessionHistoryResponse>(`/api/sessions?limit=${limit}`),
  getLiveSessions: (limit = 40) =>
    fetchJson<LiveSessionsResponse>(`/api/sessions/live?limit=${limit}`),
  refreshSnapshot: () => fetchJson<OverviewResponse>("/api/snapshot/refresh", { method: "POST" }),
  getWorkspaces: () =>
    fetchJson<{ active_workspace_id: string; workspaces: WorkspaceSummary[] }>("/api/workspaces"),
  selectWorkspace: (workspace_id: string) =>
    fetchJson<{ workspace: WorkspaceSummary; overview: OverviewResponse }>("/api/workspaces/select", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ workspace_id }),
    }),
  getQuarantine: (limit = 40) =>
    fetchJson<{ seals: QuarantineSeal[] }>(`/api/quarantine?limit=${limit}`),
  getSeedOverlay: () => fetchJson<SeedOverlayResponse>("/api/seed-overlay"),
  getOutbox: (limit = 50) =>
    fetchJson<OutboxStateResponse>(`/api/outbox?limit=${limit}`),
  getAiBusInbox: (limit = 20) =>
    fetchJson<AiBusInboxState>(`/api/ai-bus/inbox?limit=${limit}`),
  dispatchOutbox: (payload: OutboxDispatchRequest) =>
    fetchJson<{ message: OutboxMessage } & OutboxStateResponse>("/api/outbox/dispatch", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  getEvents: (itemId?: string, limit = 80) => {
    const qs = new URLSearchParams({ limit: String(limit) });
    if (itemId) qs.set("item_id", itemId);
    return fetchJson<{ events: ContinuityEvent[] }>(`/api/events?${qs.toString()}`);
  },
  listArtifacts: (root?: string) => {
    const qs = root ? `?root=${encodeURIComponent(root)}` : "";
    return fetchJson<{ artifacts: ArtifactEntry[] }>(`/api/artifacts/list${qs}`);
  },
  readArtifact: (path: string) =>
    fetchJson<ArtifactDocument>(`/api/artifacts/read?path=${encodeURIComponent(path)}`),
  transitionItem: (
    itemId: string,
    payload: {
      action: "claim" | "transition" | "release";
      to_lane?: string;
      expected_version?: number;
      to_phase?: string;
      to_gate_status?: string;
      harness?: string;
    }
  ) =>
    fetchJson<{ transition: Record<string, unknown>; overview: OverviewResponse }>(
      `/api/items/${encodeURIComponent(itemId)}/transition`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }
    ),
  getNightCrew: () => fetchJson<NightCrewStateResponse>("/api/night-crew"),
  updateNightCrewConfig: (
    tasks: Record<
      string,
      {
        enabled?: boolean;
        frequency?: string;
        preferred_time?: string | null;
        days_of_week?: string[];
      }
    >
  ) =>
    fetchJson<NightCrewStateResponse>("/api/night-crew/config", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tasks }),
    }),
  runNightCrewNow: (taskIds?: string[]) =>
    fetchJson<{ run: NightCrewRun } & NightCrewStateResponse>("/api/night-crew/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(taskIds ? { task_ids: taskIds } : {}),
    }),
  getNightCrewHistoryRun: (runId: string) =>
    fetchJson<NightCrewRun>(`/api/night-crew/history/${encodeURIComponent(runId)}`),
};
