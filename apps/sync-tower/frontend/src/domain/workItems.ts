import type { Lane, WorkItem } from "../types/visualizer";

export const OPS_LANES: { id: Lane; label: string }[] = [
  { id: "backlog", label: "Backlog" },
  { id: "ready", label: "Ready" },
  { id: "in-progress", label: "In Progress" },
  { id: "review", label: "Review (HITL)" },
  { id: "blocked", label: "Blocked" },
  { id: "done", label: "Done" },
];

export const COMMAND_LANES: { id: Lane; label: string }[] = [
  { id: "backlog", label: "Sprint / Backlog" },
  { id: "ready", label: "Queued (Ready)" },
  { id: "in-progress", label: "Running" },
  { id: "review", label: "Tech & HITL Gate" },
  { id: "blocked", label: "Halted / Blocked" },
  { id: "done", label: "Committed (Done)" },
];

export function isReviewReady(item: WorkItem): boolean {
  return (
    Boolean(item.builder_session_id) &&
    Boolean(item.reviewer_session_id) &&
    item.builder_session_id !== item.reviewer_session_id
  );
}

export function isGateAwaitingItem(item: WorkItem): boolean {
  return (
    item.lane !== "done" &&
    (item.needs_ivan ||
      item.lane === "review" ||
      item.lane === "blocked" ||
      item.gate_status.startsWith("AWAITING_") ||
      item.gate_status === "HALTED")
  );
}
