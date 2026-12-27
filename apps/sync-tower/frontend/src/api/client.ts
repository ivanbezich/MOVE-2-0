import type {
  DraftContentResponse,
  DraftDiffResponse,
  DraftEntry,
  HealthResponse,
  LiveSession,
  MissionControlSnapshot,
  OutboxDispatchRequest,
  OutboxMessage,
  QuarantineResponse,
  SeedOverlayResponse,
  SprintSummary,
  SseEventName,
  TransitionRequest,
  TransitionResponse,
  WorkspaceSelectResponse,
  WorkspacesResponse,
} from "../types/visualizer";

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init,
  });
  if (!resp.ok) {
    let detail = `HTTP ${resp.status}`;
    try {
      const body = (await resp.json()) as { detail?: string };
      if (body.detail) detail = body.detail;
    } catch {
      // keep status fallback
    }
    throw new Error(detail);
  }
  return (await resp.json()) as T;
}

export const apiClient = {
  getHealth: (): Promise<HealthResponse> => requestJson<HealthResponse>("/api/health"),

  listWorkspaces: (): Promise<WorkspacesResponse> =>
    requestJson<WorkspacesResponse>("/api/workspaces"),

  selectWorkspace: (workspaceId: string): Promise<WorkspaceSelectResponse> =>
    requestJson<WorkspaceSelectResponse>("/api/workspaces/select", {
      method: "POST",
      body: JSON.stringify({ workspace_id: workspaceId }),
    }),

  getSnapshot: (sprintId?: string): Promise<MissionControlSnapshot> => {
    const q = sprintId ? `?sprint_id=${encodeURIComponent(sprintId)}` : "";
    return requestJson<MissionControlSnapshot>(`/api/snapshot${q}`);
  },

  getSprints: (): Promise<{ sprints: SprintSummary[] }> =>
    requestJson<{ sprints: SprintSummary[] }>("/api/sprints"),

  transitionItem: (itemId: string, body: TransitionRequest): Promise<TransitionResponse> =>
    requestJson<TransitionResponse>(`/api/items/${encodeURIComponent(itemId)}/transition`, {
      method: "POST",
      body: JSON.stringify(body),
    }),

  listOutbox: (): Promise<{ messages: OutboxMessage[] }> =>
    requestJson<{ messages: OutboxMessage[] }>("/api/outbox"),

  dispatchOutbox: (body: OutboxDispatchRequest): Promise<OutboxMessage> =>
    requestJson<OutboxMessage>("/api/outbox/dispatch", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  listDrafts: (root?: string): Promise<{ drafts: DraftEntry[] }> => {
    const q = root ? `?root=${encodeURIComponent(root)}` : "";
    return requestJson<{ drafts: DraftEntry[] }>(`/api/drafts/list${q}`);
  },

  readDraft: (path: string): Promise<DraftContentResponse> =>
    requestJson<DraftContentResponse>(`/api/drafts/content?path=${encodeURIComponent(path)}`),

  diffDraft: (path: string): Promise<DraftDiffResponse> =>
    requestJson<DraftDiffResponse>(`/api/drafts/diff?path=${encodeURIComponent(path)}`),

  getQuarantine: (): Promise<QuarantineResponse> =>
    requestJson<QuarantineResponse>("/api/quarantine"),

  getSeedOverlay: (): Promise<SeedOverlayResponse> =>
    requestJson<SeedOverlayResponse>("/api/seed-overlay"),

  listSessions: (subagentsOnly = false): Promise<{ sessions: LiveSession[] }> =>
    requestJson<{ sessions: LiveSession[] }>(`/api/sessions?subagents_only=${subagentsOnly ? "true" : "false"}`),

  subscribeEvents: (
    handlers: Partial<Record<SseEventName, (payload: unknown) => void>>,
    onError?: (err: Event) => void
  ): (() => void) => {
    const es = new EventSource("/api/events/stream");
    const eventNames: SseEventName[] = [
      "snapshot_updated",
      "sessions_updated",
      "outbox_updated",
      "heartbeat",
    ];
    for (const evt of eventNames) {
      es.addEventListener(evt, (e) => {
        const cb = handlers[evt];
        if (!cb) return;
        try {
          cb(JSON.parse((e as MessageEvent).data));
        } catch {
          cb((e as MessageEvent).data);
        }
      });
    }
    if (onError) {
      es.onerror = onError;
    }
    return () => es.close();
  },
};
