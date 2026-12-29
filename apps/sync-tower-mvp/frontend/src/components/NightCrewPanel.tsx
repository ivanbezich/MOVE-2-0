import { useCallback, useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import {
  AlertTriangle,
  CalendarClock,
  Check,
  CheckCircle2,
  Clock,
  Copy,
  FileText,
  History,
  Moon,
  Play,
  RefreshCw,
  Sparkles,
  XCircle,
} from "lucide-react";
import { api } from "../api/client";
import type {
  NightCrewAutoSchedulePreview,
  NightCrewFrequency,
  NightCrewLane,
  NightCrewRun,
  NightCrewStateResponse,
  NightCrewWeekday,
} from "../types/mvp";

const FREQUENCY_LABELS: Record<NightCrewFrequency, string> = {
  every_6h: "Every 6h",
  daily: "Daily",
  weekly: "Weekly",
  manual: "Manual Only",
};

const LANE_LABELS: Record<NightCrewLane, string> = {
  r0_script: "Deterministic Script",
  ollama_local: "Local Ollama",
  ollama_oracle: "Oracle Ollama",
  harness_hermes: "Hermes",
  harness_codex: "Codex",
  harness_antigravity: "Antigravity",
};

const WEEKDAYS: { id: NightCrewWeekday; short: string; label: string }[] = [
  { id: "mon", short: "M", label: "Monday" },
  { id: "tue", short: "T", label: "Tuesday" },
  { id: "wed", short: "W", label: "Wednesday" },
  { id: "thu", short: "T", label: "Thursday" },
  { id: "fri", short: "F", label: "Friday" },
  { id: "sat", short: "S", label: "Saturday" },
  { id: "sun", short: "S", label: "Sunday" },
];

const ALL_WEEKDAYS: NightCrewWeekday[] = WEEKDAYS.map((d) => d.id);

function StatusBadge({ status }: { status?: string | null }) {
  if (status === "PASS") {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-mono bg-emerald-500/15 text-emerald-300 border border-emerald-500/40">
        <CheckCircle2 className="w-3 h-3" />
        PASS
      </span>
    );
  }
  if (status === "WARN") {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-mono bg-amber-500/15 text-amber-300 border border-amber-500/40">
        <AlertTriangle className="w-3 h-3" />
        WARN
      </span>
    );
  }
  if (status === "FAIL") {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-mono bg-red-500/15 text-red-300 border border-red-500/40">
        <XCircle className="w-3 h-3" />
        FAIL
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-mono bg-st-card text-st-muted-fg border border-st-border">
      <Clock className="w-3 h-3" />
      {status || "NEVER"}
    </span>
  );
}

export function NightCrewPanel({
  refreshNonce,
  onOpenArtifact,
}: {
  refreshNonce: number;
  onOpenArtifact: (path: string) => void;
}) {
  const [state, setState] = useState<NightCrewStateResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [runningTaskId, setRunningTaskId] = useState<string | null>(null);
  const [savingTaskId, setSavingTaskId] = useState<string | null>(null);
  const [savedBanner, setSavedBanner] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copiedCron, setCopiedCron] = useState(false);
  const [copiedSchtasks, setCopiedSchtasks] = useState(false);
  const [reportTab, setReportTab] = useState<"brief" | "history">("brief");
  const [selectedRun, setSelectedRun] = useState<NightCrewRun | null>(null);
  const [quietStart, setQuietStart] = useState("00:00");
  const [quietEnd, setQuietEnd] = useState("06:00");
  const [autoPreview, setAutoPreview] = useState<NightCrewAutoSchedulePreview | null>(null);
  const [autoBusy, setAutoBusy] = useState(false);

  const loadState = useCallback(async () => {
    try {
      setError(null);
      const data = await api.getNightCrew();
      setState(data);
      setSelectedRun((prev) => prev || data.latest_run);
      if (data.config.scheduler) {
        setQuietStart(data.config.scheduler.quiet_hours_start || "00:00");
        setQuietEnd(data.config.scheduler.quiet_hours_end || "06:00");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load Night Crew state");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadState();
  }, [loadState, refreshNonce]);

  const handleToggleEnabled = async (taskId: string, nextEnabled: boolean) => {
    if (!state) return;
    setSavingTaskId(taskId);
    setError(null);
    try {
      const updated = await api.updateNightCrewConfig({
        [taskId]: { enabled: nextEnabled },
      });
      setState(updated);
      setSavedBanner(`${taskId} ${nextEnabled ? "enabled" : "dropped"}`);
      setTimeout(() => setSavedBanner(null), 2000);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update task");
    } finally {
      setSavingTaskId(null);
    }
  };

  const handleChangeFrequency = async (taskId: string, frequency: NightCrewFrequency) => {
    if (!state) return;
    setSavingTaskId(taskId);
    setError(null);
    try {
      const updated = await api.updateNightCrewConfig({
        [taskId]: { frequency },
      });
      setState(updated);
      setSavedBanner(`${taskId} → ${FREQUENCY_LABELS[frequency]}`);
      setTimeout(() => setSavedBanner(null), 2000);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update frequency");
    } finally {
      setSavingTaskId(null);
    }
  };

  const handleChangePreferredTime = async (taskId: string, preferredTime: string | null) => {
    if (!state) return;
    setSavingTaskId(taskId);
    setError(null);
    try {
      const updated = await api.updateNightCrewConfig({
        [taskId]: { preferred_time: preferredTime },
      });
      setState(updated);
      const tzLabel = updated.config.scheduler?.timezone === "utc" ? "UTC" : "Local";
      setSavedBanner(preferredTime ? `${taskId} @ ${preferredTime} ${tzLabel}` : `${taskId} time cleared`);
      setTimeout(() => setSavedBanner(null), 2000);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update preferred time");
    } finally {
      setSavingTaskId(null);
    }
  };

  const handleChangeLane = async (taskId: string, lane: NightCrewLane) => {
    if (!state) return;
    setSavingTaskId(taskId);
    setError(null);
    try {
      const updated = await api.updateNightCrewConfig({
        [taskId]: { lane },
      });
      setState(updated);
      setSavedBanner(`${taskId} → ${LANE_LABELS[lane]}`);
      setTimeout(() => setSavedBanner(null), 2000);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update execution lane");
    } finally {
      setSavingTaskId(null);
    }
  };

  const handlePreviewAutoSchedule = async () => {
    setAutoBusy(true);
    setError(null);
    try {
      const prev = await api.previewNightCrewAutoSchedule({
        quiet_hours_start: quietStart,
        quiet_hours_end: quietEnd,
      });
      setAutoPreview(prev);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to preview auto-schedule");
    } finally {
      setAutoBusy(false);
    }
  };

  const handleApplyAutoSchedule = async () => {
    setAutoBusy(true);
    setError(null);
    try {
      const res = await api.applyNightCrewAutoSchedule({
        quiet_hours_start: quietStart,
        quiet_hours_end: quietEnd,
      });
      setState(res);
      setAutoPreview(null);
      setSavedBanner("Auto-schedule applied (pool-staggered)");
      setTimeout(() => setSavedBanner(null), 3000);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to apply auto-schedule");
    } finally {
      setAutoBusy(false);
    }
  };

  const handleCopySchtasks = async () => {
    if (!state?.schtasks_command) return;
    try {
      await navigator.clipboard.writeText(state.schtasks_command);
      setCopiedSchtasks(true);
      setTimeout(() => setCopiedSchtasks(false), 1800);
    } catch {
      // ignore clipboard errors
    }
  };

  const handleToggleDay = async (
    taskId: string,
    currentDays: NightCrewWeekday[],
    day: NightCrewWeekday
  ) => {
    if (!state) return;
    const hasDay = currentDays.includes(day);
    if (hasDay && currentDays.length <= 1) {
      return;
    }
    const nextSet = new Set<NightCrewWeekday>(currentDays);
    if (hasDay) {
      nextSet.delete(day);
    } else {
      nextSet.add(day);
    }
    const nextDays = ALL_WEEKDAYS.filter((d) => nextSet.has(d));
    setSavingTaskId(taskId);
    setError(null);
    try {
      const updated = await api.updateNightCrewConfig({
        [taskId]: { days_of_week: nextDays },
      });
      setState(updated);
      setSavedBanner(`${taskId} days updated`);
      setTimeout(() => setSavedBanner(null), 2000);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update days");
    } finally {
      setSavingTaskId(null);
    }
  };

  const handleRunNow = async (taskIds?: string[]) => {
    setRunningTaskId(taskIds && taskIds.length === 1 ? taskIds[0] : "__all__");
    setError(null);
    try {
      const res = await api.runNightCrewNow(taskIds);
      setState(res);
      setSelectedRun(res.run);
      setSavedBanner(`Run ${res.run.run_id} finished (${res.run.overall_status})`);
      setTimeout(() => setSavedBanner(null), 3000);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Night Crew run failed");
    } finally {
      setRunningTaskId(null);
    }
  };

  const handleCopyCron = async () => {
    if (!state?.cron_command) return;
    try {
      await navigator.clipboard.writeText(state.cron_command);
      setCopiedCron(true);
      setTimeout(() => setCopiedCron(false), 1800);
    } catch {
      // ignore clipboard errors
    }
  };

  const handleSelectHistory = async (runId: string) => {
    try {
      setError(null);
      const run = await api.getNightCrewHistoryRun(runId);
      setSelectedRun(run);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load run details");
    }
  };

  if (loading && !state) {
    return (
      <div className="py-12 text-center text-sm font-mono text-st-muted-fg">
        Loading Night Crew catalog & reports…
      </div>
    );
  }

  if (!state) {
    return (
      <div className="rounded-lg border border-st-danger/50 bg-st-danger/10 p-4 text-xs font-mono text-st-danger">
        {error || "Night Crew unavailable."}
      </div>
    );
  }

  const enabledIds = state.catalog
    .filter((item) => state.config.tasks[item.task_id]?.enabled)
    .map((item) => item.task_id);

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="rounded-xl border border-st-border bg-st-card/80 p-4 flex flex-wrap items-center justify-between gap-3">
        <div className="space-y-1">
          <div className="flex items-center gap-2.5">
            <Moon className="w-5 h-5 text-st-copper-soft" />
            <h2 className="text-base font-semibold text-st-fg tracking-tight">
              Night Crew — Off-Hours Maintenance
            </h2>
            <StatusBadge status={state.latest_run?.overall_status} />
            {savedBanner && (
              <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/40">
                ✓ {savedBanner}
              </span>
            )}
          </div>
          <p className="text-xs text-st-muted-fg">
            Strictly report-only whitelisted checks. Zero repo edits, zero git push, harness-owned routing.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => handleRunNow(enabledIds)}
            disabled={runningTaskId !== null || enabledIds.length === 0}
            className="inline-flex items-center gap-1.5 text-xs font-mono px-3 py-1.5 rounded-md border border-st-copper/60 bg-st-copper/20 hover:bg-st-copper/30 text-st-copper-soft disabled:opacity-50"
          >
            {runningTaskId === "__all__" ? (
              <RefreshCw className="w-3.5 h-3.5 animate-spin" />
            ) : (
              <Play className="w-3.5 h-3.5" />
            )}
            Run Enabled Now ({enabledIds.length})
          </button>
          <button
            type="button"
            onClick={() => onOpenArtifact(state.latest_brief_path)}
            className="inline-flex items-center gap-1.5 text-xs font-mono px-2.5 py-1.5 rounded-md border border-st-border bg-st-bg hover:border-st-copper-soft text-st-stone"
          >
            <FileText className="w-3.5 h-3.5" />
            Open MORNING_BRIEF.md
          </button>
        </div>
      </div>

      {/* Scheduler & Auto-Stagger Bar */}
      <div className="rounded-lg border border-st-border bg-st-bg/70 px-3.5 py-2.5 space-y-2">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="text-xs font-mono text-st-muted-fg truncate">
            <span className="text-st-stone font-semibold mr-2">Cron Command:</span>
            <code className="text-st-fg">{state.cron_command}</code>
          </div>
          <div className="flex flex-wrap items-center gap-1.5 shrink-0">
            <button
              type="button"
              onClick={handleCopyCron}
              className="inline-flex items-center gap-1 text-[11px] font-mono px-2.5 py-1 rounded border border-st-border bg-st-card hover:border-st-copper-soft text-st-stone"
            >
              {copiedCron ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
              {copiedCron ? "Copied" : "Copy Cron Cmd"}
            </button>
            {state.schtasks_command && (
              <button
                type="button"
                onClick={handleCopySchtasks}
                title="Copy CLI command to register hourly Windows Task Scheduler job"
                className="inline-flex items-center gap-1 text-[11px] font-mono px-2.5 py-1 rounded border border-st-border bg-st-card hover:border-st-copper-soft text-st-stone"
              >
                {copiedSchtasks ? <Check className="w-3 h-3 text-emerald-400" /> : <CalendarClock className="w-3 h-3" />}
                {copiedSchtasks ? "Copied CLI" : "Copy --install-schtasks"}
              </button>
            )}
          </div>
        </div>

        <div className="pt-2 border-t border-st-border/50 flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-2 text-[11px] font-mono text-st-muted-fg">
            <span className="text-st-stone font-semibold">
              Quiet Hours ({state.config.scheduler?.timezone === "utc" ? "UTC" : "Local"}):
            </span>
            <input
              type="time"
              aria-label="Quiet hours start"
              value={quietStart}
              onChange={(e) => setQuietStart(e.target.value)}
              className="text-[11px] font-mono px-1.5 py-0.5 rounded border border-st-border bg-st-card text-st-stone"
            />
            <span>to</span>
            <input
              type="time"
              aria-label="Quiet hours end"
              value={quietEnd}
              onChange={(e) => setQuietEnd(e.target.value)}
              className="text-[11px] font-mono px-1.5 py-0.5 rounded border border-st-border bg-st-card text-st-stone"
            />
          </div>
          <button
            type="button"
            disabled={autoBusy}
            onClick={handlePreviewAutoSchedule}
            className="inline-flex items-center gap-1.5 text-xs font-mono px-3 py-1 rounded border border-st-copper/60 bg-st-copper/15 hover:bg-st-copper/25 text-st-copper-soft disabled:opacity-50"
          >
            <Sparkles className="w-3.5 h-3.5" />
            {autoBusy ? "Planning…" : "Auto-Schedule (Preview)"}
          </button>
        </div>
      </div>

      {autoPreview && (
        <div className="rounded-xl border border-st-copper/50 bg-st-card/90 p-4 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-sm font-semibold text-st-fg">
                Auto-Schedule Preview (Pool-Staggered · {autoPreview.scheduler.timezone.toUpperCase()})
              </h3>
              <p className="text-xs text-st-muted-fg">
                Quiet hours {autoPreview.scheduler.quiet_hours_start}–{autoPreview.scheduler.quiet_hours_end} with{" "}
                {autoPreview.scheduler.min_cooldown_gap_min}m cooldown gap between same-pool jobs.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={autoBusy}
                onClick={handleApplyAutoSchedule}
                className="text-xs font-mono px-3 py-1.5 rounded border border-emerald-500/50 bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 disabled:opacity-50"
              >
                Apply Schedule
              </button>
              <button
                type="button"
                disabled={autoBusy}
                onClick={() => setAutoPreview(null)}
                className="text-xs font-mono px-2.5 py-1.5 rounded border border-st-border bg-st-bg text-st-muted-fg hover:text-st-fg"
              >
                Cancel
              </button>
            </div>
          </div>

          {autoPreview.conflicts.length > 0 && (
            <div className="rounded border border-amber-500/40 bg-amber-500/10 p-2.5 text-xs font-mono text-amber-300 space-y-1">
              {autoPreview.conflicts.map((c, idx) => (
                <div key={idx}>⚠ {c}</div>
              ))}
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-7 gap-2">
            {WEEKDAYS.map((day) => {
              const slots = autoPreview.timeline[day.id] || [];
              return (
                <div key={day.id} className="rounded border border-st-border/70 bg-st-bg/60 p-2 space-y-1.5">
                  <div className="text-[11px] font-mono font-semibold uppercase text-st-stone border-b border-st-border/40 pb-1">
                    {day.label.slice(0, 3)}
                  </div>
                  {slots.length === 0 ? (
                    <div className="text-[10px] font-mono text-st-muted-fg">No tasks</div>
                  ) : (
                    slots.map((s) => (
                      <div key={`${day.id}-${s.task_id}`} className="rounded bg-st-card/90 border border-st-border/60 p-1.5 space-y-0.5">
                        <div className="text-[10px] font-mono text-st-copper-soft">
                          {s.start_time}–{s.end_time}
                        </div>
                        <div className="text-[11px] font-medium text-st-fg truncate" title={s.title}>
                          {s.task_id}
                        </div>
                        <div className="text-[10px] font-mono text-st-muted-fg">
                          {s.pool}
                        </div>
                      </div>
                    ))
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {error && (
        <div className="rounded-lg border border-st-danger/50 bg-st-danger/10 p-3 text-xs font-mono text-st-danger">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        {/* Left: Task Catalog & Schedule (Operate mode) */}
        <section className="xl:col-span-6 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-mono uppercase tracking-wider text-st-muted-fg">
              Whitelisted Maintenance Catalog ({state.catalog.length})
            </h3>
            <span className="text-[11px] font-mono text-st-muted-fg">
              Manifest: continuity/.mc-local/night-crew/config.json
            </span>
          </div>

          <div className="space-y-2.5">
            {state.catalog.map((item) => {
              const tCfg = state.config.tasks[item.task_id] || {
                enabled: true,
                frequency: "daily" as NightCrewFrequency,
                preferred_time: null,
                days_of_week: ALL_WEEKDAYS,
                lane: (item.default_lane || "r0_script") as NightCrewLane,
                pool: item.default_pool || "r0_cpu",
                estimated_duration_min: item.estimated_duration_min || 5,
                last_run_at: null,
                last_status: null,
              };
              const activeDays =
                tCfg.days_of_week && tCfg.days_of_week.length > 0 ? tCfg.days_of_week : ALL_WEEKDAYS;
              const laneChoices = (state.lanes || Object.keys(LANE_LABELS)) as NightCrewLane[];
              const tzLabel = state.config.scheduler?.timezone === "utc" ? "UTC" : "Local";
              const isSaving = savingTaskId === item.task_id;
              const isRunning = runningTaskId === item.task_id;

              return (
                <div
                  key={item.task_id}
                  className={`rounded-lg border p-3.5 transition-colors ${
                    tCfg.enabled
                      ? "border-st-border bg-st-card/90"
                      : "border-st-border/50 bg-st-bg/40 opacity-75"
                  }`}
                >
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div className="space-y-1 min-w-0 flex-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-sm font-semibold text-st-fg">{item.title}</span>
                        <StatusBadge status={tCfg.last_status} />
                      </div>
                      <p className="text-xs text-st-muted-fg">{item.description}</p>
                      <div className="text-[11px] font-mono text-st-muted-fg/90 truncate">
                        {item.command_display}
                      </div>
                    </div>

                    <div className="flex items-center gap-1.5 shrink-0">
                      <button
                        type="button"
                        disabled={isSaving}
                        onClick={() => handleToggleEnabled(item.task_id, !tCfg.enabled)}
                        className={`text-[11px] font-mono px-2.5 py-1 rounded border transition-colors ${
                          tCfg.enabled
                            ? "border-emerald-500/40 bg-emerald-500/15 text-emerald-300 hover:bg-emerald-500/25"
                            : "border-st-border bg-st-bg text-st-muted-fg hover:text-st-fg"
                        }`}
                      >
                        {tCfg.enabled ? "Active" : "Dropped"}
                      </button>

                      <select
                        aria-label={`Frequency for ${item.title}`}
                        disabled={isSaving}
                        value={tCfg.frequency}
                        onChange={(e) =>
                          handleChangeFrequency(item.task_id, e.target.value as NightCrewFrequency)
                        }
                        className="text-[11px] font-mono px-2 py-1 rounded border border-st-border bg-st-bg text-st-stone"
                      >
                        {state.frequencies.map((freq) => (
                          <option key={freq} value={freq}>
                            {FREQUENCY_LABELS[freq]}
                          </option>
                        ))}
                      </select>

                      <button
                        type="button"
                        disabled={runningTaskId !== null}
                        onClick={() => handleRunNow([item.task_id])}
                        title={`Run ${item.title} now`}
                        className="inline-flex items-center gap-1 text-[11px] font-mono px-2 py-1 rounded border border-st-border bg-st-bg hover:border-st-copper-soft text-st-stone disabled:opacity-50"
                      >
                        {isRunning ? (
                          <RefreshCw className="w-3 h-3 animate-spin" />
                        ) : (
                          <Play className="w-3 h-3" />
                        )}
                        Run
                      </button>
                    </div>
                  </div>
                  <div className="mt-2.5 pt-2 border-t border-st-border/40 flex flex-wrap items-center justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-2">
                      <label className="inline-flex items-center gap-1.5 text-[11px] font-mono text-st-muted-fg">
                        <span>Time ({tzLabel})</span>
                        <input
                          type="time"
                          aria-label={`Preferred ${tzLabel} time for ${item.title}`}
                          disabled={isSaving}
                          value={tCfg.preferred_time || ""}
                          onChange={(e) =>
                            handleChangePreferredTime(item.task_id, e.target.value || null)
                          }
                          className="text-[11px] font-mono px-1.5 py-0.5 rounded border border-st-border bg-st-bg text-st-stone"
                        />
                      </label>
                      {tCfg.preferred_time && (
                        <button
                          type="button"
                          disabled={isSaving}
                          onClick={() => handleChangePreferredTime(item.task_id, null)}
                          className="text-[10px] font-mono px-1.5 py-0.5 rounded border border-st-border text-st-muted-fg hover:text-st-fg"
                        >
                          Clear
                        </button>
                      )}

                      <select
                        aria-label={`Execution lane for ${item.title}`}
                        disabled={isSaving}
                        value={tCfg.lane}
                        onChange={(e) =>
                          handleChangeLane(item.task_id, e.target.value as NightCrewLane)
                        }
                        className="text-[11px] font-mono px-1.5 py-0.5 rounded border border-st-border bg-st-bg text-st-stone"
                      >
                        {laneChoices.map((ln) => (
                          <option key={ln} value={ln}>
                            {LANE_LABELS[ln] || ln}
                          </option>
                        ))}
                      </select>

                      <span className="text-[10px] font-mono px-1.5 py-0.5 rounded border border-st-border/60 bg-st-bg text-st-muted-fg">
                        {tCfg.pool} · {tCfg.estimated_duration_min}m
                      </span>
                    </div>

                    <div className="flex items-center gap-1" role="group" aria-label={`Days for ${item.title}`}>
                      {WEEKDAYS.map((day) => {
                        const selected = activeDays.includes(day.id);
                        return (
                          <button
                            key={day.id}
                            type="button"
                            disabled={isSaving}
                            title={day.label}
                            aria-label={`${day.label} for ${item.title}`}
                            aria-pressed={selected}
                            onClick={() => handleToggleDay(item.task_id, activeDays, day.id)}
                            className={`w-5 h-5 rounded text-[10px] font-mono border transition-colors ${
                              selected
                                ? "border-st-copper/60 bg-st-copper/20 text-st-copper-soft"
                                : "border-st-border/60 bg-st-bg text-st-muted-fg/60 hover:text-st-fg"
                            }`}
                          >
                            {day.short}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                  {tCfg.last_run_at && (
                    <div className="mt-2 pt-2 border-t border-st-border/40 text-[11px] font-mono text-st-muted-fg">
                      Last run: {tCfg.last_run_at}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </section>

        {/* Right: Morning Brief & Run History (Read mode) */}
        <section className="xl:col-span-6 space-y-3">
          <div className="flex items-center justify-between gap-2">
            <div className="inline-flex rounded-md border border-st-border bg-st-bg p-0.5">
              <button
                type="button"
                onClick={() => setReportTab("brief")}
                className={`inline-flex items-center gap-1.5 text-xs font-mono px-2.5 py-1 rounded ${
                  reportTab === "brief"
                    ? "bg-st-card text-st-fg border border-st-border"
                    : "text-st-muted-fg hover:text-st-fg"
                }`}
              >
                <FileText className="w-3.5 h-3.5" />
                Latest Morning Brief
              </button>
              <button
                type="button"
                onClick={() => setReportTab("history")}
                className={`inline-flex items-center gap-1.5 text-xs font-mono px-2.5 py-1 rounded ${
                  reportTab === "history"
                    ? "bg-st-card text-st-fg border border-st-border"
                    : "text-st-muted-fg hover:text-st-fg"
                }`}
              >
                <History className="w-3.5 h-3.5" />
                Run History ({state.history.length}/14)
              </button>
            </div>
          </div>

          {reportTab === "brief" ? (
            <div className="rounded-lg border border-st-border bg-st-card/80 p-4 min-h-[320px]">
              {state.latest_run ? (
                <div className="space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-st-border/60">
                    <div className="space-y-0.5">
                      <h4 className="text-sm font-semibold text-st-fg">Morning Brief</h4>
                      <div className="text-[11px] font-mono text-st-muted-fg">
                        Run ID: <span className="text-st-stone">{state.latest_run.run_id}</span> ·{" "}
                        {state.latest_run.ran_at}
                      </div>
                    </div>
                    <StatusBadge status={state.latest_run.overall_status} />
                  </div>

                  <div className="overflow-x-auto rounded-md border border-st-border/70">
                    <table className="w-full text-left border-collapse text-xs">
                      <thead>
                        <tr className="border-b border-st-border/70 bg-st-bg/60 text-[11px] font-mono uppercase text-st-muted-fg">
                          <th className="py-2 px-3">Check</th>
                          <th className="py-2 px-3 w-24">Status</th>
                          <th className="py-2 px-3">Summary</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-st-border/50">
                        {state.latest_run.results.map((r) => (
                          <tr key={r.task_id} className="hover:bg-st-bg/30">
                            <td className="py-2 px-3 font-medium text-st-fg whitespace-nowrap">
                              {r.title}
                            </td>
                            <td className="py-2 px-3">
                              <StatusBadge status={r.status} />
                            </td>
                            <td className="py-2 px-3 font-mono text-[11px] text-st-stone">
                              {r.summary}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  <div className="space-y-1.5">
                    <h5 className="text-xs font-mono uppercase tracking-wider text-st-muted-fg">
                      Recommended Daytime Follow-ups
                    </h5>
                    {state.latest_run.results.some((r) => r.status === "WARN" || r.status === "FAIL") ? (
                      <ul className="list-disc pl-5 space-y-1 text-xs text-st-stone">
                        {state.latest_run.results
                          .filter((r) => r.status === "WARN" || r.status === "FAIL")
                          .map((r) => (
                            <li key={r.task_id}>
                              <span className="font-semibold text-st-fg">
                                {r.title} ({r.status}):
                              </span>{" "}
                              <span className="font-mono text-[11px]">{r.summary}</span>
                            </li>
                          ))}
                      </ul>
                    ) : (
                      <p className="text-xs text-st-muted-fg">
                        None — all executed checks passed cleanly.
                      </p>
                    )}
                  </div>
                </div>
              ) : state.latest_brief_markdown ? (
                <div className="prose prose-invert prose-sm max-w-none prose-headings:text-st-fg prose-p:text-st-stone prose-td:text-st-stone prose-th:text-st-muted-fg">
                  <ReactMarkdown>{state.latest_brief_markdown}</ReactMarkdown>
                </div>
              ) : (
                <div className="py-12 text-center text-xs font-mono text-st-muted-fg">
                  No <code>workbench/outputs/MORNING_BRIEF.md</code> yet. Click{" "}
                  <strong>Run Enabled Now</strong> to generate the first brief.
                </div>
              )}
            </div>
          ) : (
            <div className="space-y-3">
              {state.history.length === 0 ? (
                <div className="rounded-lg border border-st-border bg-st-card/80 p-6 text-center text-xs font-mono text-st-muted-fg">
                  No recorded Night Crew runs yet.
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-12 gap-3">
                  <div className="md:col-span-5 space-y-1.5">
                    {state.history.map((h) => {
                      const active = selectedRun?.run_id === h.run_id;
                      return (
                        <button
                          key={h.run_id}
                          type="button"
                          onClick={() => h.run_id && handleSelectHistory(h.run_id)}
                          className={`w-full text-left rounded-md border px-3 py-2 transition-colors ${
                            active
                              ? "border-st-copper/60 bg-st-copper/15"
                              : "border-st-border bg-st-card/80 hover:border-st-copper-soft"
                          }`}
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-xs font-mono text-st-fg">{h.run_id}</span>
                            <StatusBadge status={h.overall_status} />
                          </div>
                          <div className="mt-1 text-[11px] font-mono text-st-muted-fg">
                            {h.results_count} checks · {h.force ? "manual" : "scheduled"}
                          </div>
                        </button>
                      );
                    })}
                  </div>

                  <div className="md:col-span-7 rounded-lg border border-st-border bg-st-card/80 p-3.5 space-y-2.5">
                    {selectedRun ? (
                      <>
                        <div className="flex items-center justify-between gap-2 pb-2 border-b border-st-border/60">
                          <div>
                            <div className="text-xs font-mono text-st-fg">{selectedRun.run_id}</div>
                            <div className="text-[11px] font-mono text-st-muted-fg">
                              {selectedRun.ran_at}
                            </div>
                          </div>
                          <StatusBadge status={selectedRun.overall_status} />
                        </div>
                        <div className="space-y-2">
                          {selectedRun.results.map((r) => (
                            <div
                              key={r.task_id}
                              className="rounded border border-st-border/60 bg-st-bg/60 p-2.5 space-y-1"
                            >
                              <div className="flex items-center justify-between gap-2">
                                <span className="text-xs font-semibold text-st-fg">{r.title}</span>
                                <StatusBadge status={r.status} />
                              </div>
                              <div className="text-[11px] font-mono text-st-stone">{r.summary}</div>
                            </div>
                          ))}
                        </div>
                      </>
                    ) : (
                      <div className="text-xs font-mono text-st-muted-fg">
                        Select a run on the left to inspect its check results.
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
