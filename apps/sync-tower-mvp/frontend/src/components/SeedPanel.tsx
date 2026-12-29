import { useEffect, useMemo, useState } from "react";
import {
  ArrowUpDown,
  Check,
  Copy,
  Eye,
  EyeOff,
  Search,
  Sparkles,
  Sprout,
  X,
} from "lucide-react";
import { api } from "../api/client";
import type { SeedOverlayItem, SeedOverlayResponse } from "../types/mvp";

type ModeFilter = "all" | "project" | "continuous";
type StageFilter =
  | "all"
  | "raw"
  | "brainstormed"
  | "concept"
  | "ready"
  | "promoted"
  | "closed";
type SortKey = "priority" | "newest" | "id";

interface SeedPanelProps {
  refreshNonce: number;
}

const PRIORITY_RANK: Record<string, number> = {
  high: 0,
  medium: 1,
  low: 2,
};

function normalizeWorkMode(raw: string | undefined): "project" | "continuous" {
  const val = (raw || "project").toLowerCase();
  if (val === "continuous" || val === "ops") return "continuous";
  return "project";
}

function isClosedItem(item: SeedOverlayItem): boolean {
  return (
    item.stage === "closed" ||
    item.resolution === "discarded" ||
    item.resolution === "promoted" ||
    Boolean(item.promoted_to)
  );
}

function getStageBadgeClass(item: SeedOverlayItem): string {
  if (item.promoted_to || item.resolution === "promoted") {
    return "border-st-mission/50 bg-st-mission/10 text-st-mission";
  }
  if (item.stage === "ready") {
    return "border-st-mission/40 bg-st-mission/15 text-st-fg";
  }
  if (item.stage === "closed" || item.resolution === "discarded") {
    return "border-st-border bg-st-bg text-st-muted-fg";
  }
  if (item.stage === "concept" || item.stage === "brainstormed") {
    return "border-st-copper-soft/50 bg-st-copper/15 text-st-fg";
  }
  return "border-st-copper-soft/40 bg-st-bg text-st-copper-soft";
}

function getPriorityBadgeClass(priority: string): string {
  const p = (priority || "medium").toLowerCase();
  if (p === "high") {
    return "border-st-copper/60 bg-st-copper/20 text-st-fg font-semibold";
  }
  if (p === "low") {
    return "border-st-border bg-st-bg text-st-muted-fg";
  }
  return "border-st-border bg-st-surface text-st-stone";
}

export function SeedPanel({ refreshNonce }: SeedPanelProps) {
  const [overlay, setOverlay] = useState<SeedOverlayResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [modeFilter, setModeFilter] = useState<ModeFilter>("all");
  const [stageFilter, setStageFilter] = useState<StageFilter>("all");
  const [showClosed, setShowClosed] = useState<boolean>(false);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [sortBy, setSortBy] = useState<SortKey>("priority");
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const [selectedSeed, setSelectedSeed] = useState<SeedOverlayItem | null>(null);

  useEffect(() => {
    if (!selectedSeed) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setSelectedSeed(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [selectedSeed]);

  useEffect(() => {
    let cancelled = false;
    api
      .getSeedOverlay()
      .then((res) => {
        if (!cancelled) {
          setOverlay(res);
          setError(null);
        }
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof Error ? err.message : String(err));
      });
    return () => {
      cancelled = true;
    };
  }, [refreshNonce]);

  const copyText = (key: string, value: string) => {
    navigator.clipboard?.writeText(value).catch(() => undefined);
    setCopiedKey(key);
    setTimeout(() => setCopiedKey((prev) => (prev === key ? null : prev)), 1500);
  };

  const stats = useMemo(() => {
    const items = overlay?.items ?? [];
    let projectCount = 0;
    let continuousCount = 0;
    let closedCount = 0;
    let activeCount = 0;

    for (const item of items) {
      if (normalizeWorkMode(item.work_mode) === "continuous") {
        continuousCount += 1;
      } else {
        projectCount += 1;
      }
      if (isClosedItem(item)) {
        closedCount += 1;
      } else {
        activeCount += 1;
      }
    }

    return {
      total: items.length,
      projectCount,
      continuousCount,
      closedCount,
      activeCount,
    };
  }, [overlay]);

  const visibleItems = useMemo(() => {
    const items = overlay?.items ?? [];
    const q = searchQuery.trim().toLowerCase();

    const filtered = items.filter((item) => {
      if (modeFilter !== "all" && normalizeWorkMode(item.work_mode) !== modeFilter) {
        return false;
      }

      const closed = isClosedItem(item);
      if (stageFilter === "all") {
        if (!showClosed && closed) return false;
      } else if (stageFilter === "promoted") {
        if (!item.promoted_to && item.resolution !== "promoted") return false;
      } else if (stageFilter === "closed") {
        if (item.stage !== "closed" && item.resolution !== "discarded") return false;
      } else {
        if (item.stage !== stageFilter) return false;
      }

      if (q) {
        const haystack = [
          item.id,
          item.title,
          item.kind,
          item.target_holon,
          item.roadmap_ref,
          item.promoted_to,
          item.horizon,
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        if (!haystack.includes(q)) return false;
      }

      return true;
    });

    return [...filtered].sort((a, b) => {
      if (sortBy === "priority") {
        const pa = PRIORITY_RANK[(a.priority || "medium").toLowerCase()] ?? 1;
        const pb = PRIORITY_RANK[(b.priority || "medium").toLowerCase()] ?? 1;
        if (pa !== pb) return pa - pb;
        const ua = a.updated || "";
        const ub = b.updated || "";
        if (ua !== ub) return ub.localeCompare(ua);
        return b.id.localeCompare(a.id);
      }
      if (sortBy === "newest") {
        const ua = a.updated || "";
        const ub = b.updated || "";
        if (ua !== ub) return ub.localeCompare(ua);
        return b.id.localeCompare(a.id);
      }
      return a.id.localeCompare(b.id);
    });
  }, [overlay, modeFilter, stageFilter, showClosed, searchQuery, sortBy]);

  const handleStageClick = (next: StageFilter) => {
    const toggled = stageFilter === next ? "all" : next;
    setStageFilter(toggled);
    if (toggled === "closed" || toggled === "promoted") {
      setShowClosed(true);
    }
  };

  const resetFilters = () => {
    setModeFilter("all");
    setStageFilter("all");
    setShowClosed(false);
    setSearchQuery("");
    setSortBy("priority");
  };

  if (error) {
    return (
      <div className="rounded-lg border border-st-danger/50 bg-st-danger/10 p-4 text-xs font-mono text-st-danger">
        Failed to load S.E.E.D. overlay: {error}
      </div>
    );
  }

  if (!overlay) {
    return (
      <div className="py-12 text-center text-xs font-mono text-st-muted-fg">
        Loading local S.E.E.D. vault overlay…
      </div>
    );
  }

  const stageTiles: Array<{ key: StageFilter; label: string; count: number }> = [
    { key: "all", label: "active", count: stats.activeCount },
    { key: "raw", label: "raw", count: overlay.counts.raw },
    { key: "brainstormed", label: "brainstormed", count: overlay.counts.brainstormed },
    { key: "concept", label: "concept", count: overlay.counts.concept },
    { key: "ready", label: "ready", count: overlay.counts.ready },
    { key: "promoted", label: "promoted", count: overlay.counts.promoted },
    { key: "closed", label: "closed", count: stats.closedCount },
  ];

  const hasActiveFilters =
    modeFilter !== "all" || stageFilter !== "all" || searchQuery.trim() !== "" || showClosed;

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <Sprout className="w-5 h-5 text-st-mission shrink-0" />
          <div>
            <h1 className="st-heading text-lg text-st-fg">S.E.E.D. Incubator</h1>
            <p className="text-xs font-mono text-st-muted-fg">
              Read-only local frontmatter overlay · {stats.activeCount} active · {stats.closedCount}{" "}
              closed · never written to Git
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div
            className="flex items-center gap-1 bg-st-surface border border-st-border rounded-lg p-1"
            role="group"
            aria-label="Filter by work mode"
          >
            {(
              [
                ["all", "All", stats.total],
                ["project", "Project", stats.projectCount],
                ["continuous", "Continuous", stats.continuousCount],
              ] as const
            ).map(([key, label, count]) => (
              <button
                key={key}
                type="button"
                aria-pressed={modeFilter === key}
                onClick={() => setModeFilter(key)}
                className={`px-2.5 py-1 rounded text-[11px] font-mono transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission ${
                  modeFilter === key
                    ? "bg-st-copper text-st-fg font-semibold"
                    : "text-st-muted-fg hover:text-st-fg"
                }`}
              >
                {label} <span className="opacity-75">({count})</span>
              </button>
            ))}
          </div>

          <button
            type="button"
            aria-pressed={showClosed}
            onClick={() => setShowClosed((prev) => !prev)}
            className={`inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border text-[11px] font-mono transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission ${
              showClosed
                ? "border-st-copper-soft bg-st-copper/15 text-st-fg"
                : "border-st-border bg-st-surface text-st-muted-fg hover:text-st-fg"
            }`}
          >
            {showClosed ? <Eye className="w-3.5 h-3.5" /> : <EyeOff className="w-3.5 h-3.5" />}
            <span>Show closed ({stats.closedCount})</span>
          </button>
        </div>
      </div>

      {!overlay.configured ? (
        <div className="rounded-lg border border-st-border bg-st-surface p-6 text-sm text-st-stone space-y-2">
          <p className="font-semibold text-st-fg">Local S.E.E.D. vault not configured</p>
          <p className="text-xs font-mono text-st-muted-fg">
            Restart Sync-Tower with <code className="text-st-fg">$env:SEED_VAULT="C:\src\seed-vault"</code> (or{" "}
            <code className="text-st-fg">SEED_VAULT_PATH</code>) to inspect incubating ideas read-only.
          </p>
        </div>
      ) : (
        <>
          <div
            className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2"
            role="group"
            aria-label="Filter by lifecycle stage"
          >
            {stageTiles.map(({ key, label, count }) => {
              const active = stageFilter === key;
              return (
                <button
                  key={key}
                  type="button"
                  aria-pressed={active}
                  onClick={() => handleStageClick(key)}
                  className={`rounded-lg border px-3 py-2 flex items-center justify-between transition-colors text-left focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission ${
                    active
                      ? "border-st-mission bg-st-mission/10 text-st-fg"
                      : "border-st-border bg-st-surface text-st-muted-fg hover:border-st-copper-soft hover:text-st-fg"
                  }`}
                >
                  <span className="text-[11px] font-mono uppercase">{label}</span>
                  <span
                    className={`text-sm font-mono font-semibold ${
                      active ? "text-st-mission" : "text-st-fg"
                    }`}
                  >
                    {count}
                  </span>
                </button>
              );
            })}
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="relative flex-1 min-w-[220px]">
              <Search className="w-3.5 h-3.5 text-st-muted-fg absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="search"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search ID, title, kind, holon, or roadmap ref…"
                aria-label="Search S.E.E.D. ideas"
                className="w-full rounded-lg border border-st-border bg-st-surface pl-8 pr-8 py-1.5 text-xs font-mono text-st-fg placeholder:text-st-muted-fg focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission"
              />
              {searchQuery && (
                <button
                  type="button"
                  onClick={() => setSearchQuery("")}
                  aria-label="Clear search"
                  className="absolute right-2.5 top-1/2 -translate-y-1/2 text-st-muted-fg hover:text-st-fg"
                >
                  <X className="w-3.5 h-3.5" />
                </button>
              )}
            </div>

            <div className="flex items-center gap-2">
              <div className="inline-flex items-center gap-1.5 rounded-lg border border-st-border bg-st-surface px-2.5 py-1 text-[11px] font-mono text-st-muted-fg">
                <ArrowUpDown className="w-3.5 h-3.5" />
                <label htmlFor="seed-sort-select" className="sr-only">
                  Sort S.E.E.D. items
                </label>
                <select
                  id="seed-sort-select"
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value as SortKey)}
                  className="bg-transparent text-st-fg focus:outline-none cursor-pointer"
                >
                  <option value="priority" className="bg-st-surface">
                    Sort: Priority
                  </option>
                  <option value="newest" className="bg-st-surface">
                    Sort: Newest
                  </option>
                  <option value="id" className="bg-st-surface">
                    Sort: ID
                  </option>
                </select>
              </div>

              <span className="text-[11px] font-mono text-st-muted-fg px-1">
                {visibleItems.length} shown
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
            {visibleItems.map((item) => {
              const modeLabel = normalizeWorkMode(item.work_mode);
              const stageLabel =
                item.promoted_to || item.resolution === "promoted"
                  ? "promoted"
                  : item.resolution === "discarded"
                  ? "discarded"
                  : item.stage;
              const idCopyKey = `id:${item.id}`;
              const promptCopyKey = `prompt:${item.id}`;
              const shapePrompt = `Shape ${item.id} (${item.title}) in S.E.E.D.`;

              return (
                <article
                  key={item.id}
                  onClick={() => setSelectedSeed(item)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      setSelectedSeed(item);
                    }
                  }}
                  className="cursor-pointer rounded-lg border border-st-border bg-st-card p-3.5 flex flex-col justify-between gap-2.5 hover:border-st-copper-soft transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission"
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-1.5 min-w-0">
                        <button
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation();
                            copyText(idCopyKey, item.id);
                          }}
                          aria-label={`Copy ${item.id}`}
                          title="Copy SEED ID"
                          className="inline-flex items-center gap-1 text-[11px] font-mono text-st-copper-soft hover:text-st-fg focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission rounded"
                        >
                          {item.id}
                          {copiedKey === idCopyKey ? (
                            <Check className="w-3 h-3 text-st-mission" />
                          ) : (
                            <Copy className="w-3 h-3 opacity-60" />
                          )}
                        </button>

                        <span
                          className={`text-[10px] font-mono px-1.5 py-0.5 rounded border uppercase ${getPriorityBadgeClass(
                            item.priority
                          )}`}
                        >
                          {item.priority || "medium"}
                        </span>
                      </div>

                      <span
                        className={`text-[10px] font-mono px-1.5 py-0.5 rounded border uppercase shrink-0 ${getStageBadgeClass(
                          item
                        )}`}
                      >
                        {stageLabel}
                      </span>
                    </div>

                    <h2 className="text-sm font-medium text-st-fg leading-snug">{item.title}</h2>
                    {item.summary && (
                      <p className="text-xs text-st-muted-fg line-clamp-2 leading-snug">
                        {item.summary}
                      </p>
                    )}
                  </div>

                  <div className="pt-2 border-t border-st-border/60 flex items-end justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-1.5 text-[10px] font-mono text-st-muted-fg">
                      <span className="px-1.5 py-0.5 rounded bg-st-surface border border-st-border text-st-stone">
                        {modeLabel}
                      </span>
                      {item.kind && (
                        <span className="px-1.5 py-0.5 rounded bg-st-surface border border-st-border">
                          {item.kind}
                        </span>
                      )}
                      {item.target_holon && (
                        <span className="px-1.5 py-0.5 rounded bg-st-surface border border-st-border">
                          @{item.target_holon}
                        </span>
                      )}
                      {item.horizon && (
                        <span className="px-1.5 py-0.5 rounded bg-st-surface border border-st-border">
                          {item.horizon}
                        </span>
                      )}
                      {item.appetite && (
                        <span className="px-1.5 py-0.5 rounded bg-st-surface border border-st-border">
                          appetite:{item.appetite}
                        </span>
                      )}
                      {item.roadmap_ref && (
                        <span className="px-1.5 py-0.5 rounded bg-st-mission/10 border border-st-mission/30 text-st-mission">
                          {item.roadmap_ref}
                        </span>
                      )}
                      {item.promoted_to && (
                        <span className="px-1.5 py-0.5 rounded bg-st-mission/10 border border-st-mission/30 text-st-fg">
                          → {item.promoted_to}
                        </span>
                      )}
                      {item.updated && <span className="opacity-75">{item.updated}</span>}
                    </div>

                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        copyText(promptCopyKey, shapePrompt);
                      }}
                      aria-label={`Copy shape prompt for ${item.id}`}
                      title="Copy prompt to shape this idea in chat"
                      className="shrink-0 inline-flex items-center gap-1 px-2 py-1 rounded border border-st-border bg-st-surface text-[10px] font-mono text-st-stone hover:border-st-copper-soft hover:text-st-fg focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-st-mission"
                    >
                      {copiedKey === promptCopyKey ? (
                        <>
                          <Check className="w-3 h-3 text-st-mission" />
                          <span>Copied</span>
                        </>
                      ) : (
                        <>
                          <Sparkles className="w-3 h-3 text-st-copper-soft" />
                          <span>Shape</span>
                        </>
                      )}
                    </button>
                  </div>
                </article>
              );
            })}
          </div>

          {visibleItems.length === 0 && (
            <div className="rounded-lg border border-dashed border-st-border py-8 px-4 text-center space-y-2">
              <p className="text-xs font-mono text-st-muted-fg">
                No S.E.E.D. items match the current filters.
              </p>
              {hasActiveFilters && (
                <button
                  type="button"
                  onClick={resetFilters}
                  className="inline-flex items-center gap-1 px-3 py-1 rounded border border-st-border bg-st-surface text-xs font-mono text-st-fg hover:border-st-copper-soft"
                >
                  Reset filters
                </button>
              )}
            </div>
          )}
        </>
      )}

      {selectedSeed && (() => {
        const modeLabel = normalizeWorkMode(selectedSeed.work_mode);
        const stageLabel =
          selectedSeed.promoted_to || selectedSeed.resolution === "promoted"
            ? "promoted"
            : selectedSeed.resolution === "discarded"
            ? "discarded"
            : selectedSeed.stage;
        const shapePrompt = `Shape ${selectedSeed.id} (${selectedSeed.title}) in S.E.E.D.`;
        const cliCmd = `py -3 -B C:/src/seed-pipeline/scripts/seed.py --vault $env:SEED_VAULT show ${selectedSeed.id}`;
        const metaRows: Array<[string, string]> = [
          ["Stage", stageLabel || "—"],
          ["Priority", selectedSeed.priority || "medium"],
          ["Work Mode", modeLabel],
          ["Spark", selectedSeed.spark || "—"],
          ["Kind", selectedSeed.kind || "—"],
          ["Target Holon", selectedSeed.target_holon || "—"],
          ["Horizon", selectedSeed.horizon || "—"],
          ["Appetite", selectedSeed.appetite || "—"],
          ["Roadmap Ref", selectedSeed.roadmap_ref || "—"],
          ["Resolution", selectedSeed.resolution || "—"],
          ["Promoted To", selectedSeed.promoted_to || "—"],
          ["Privacy Tier", selectedSeed.privacy_tier || "tier-1-personal-private"],
          ["Updated", selectedSeed.updated || "—"],
        ];

        return (
          <div
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/65 backdrop-blur-xs p-3 sm:p-6"
            role="dialog"
            aria-modal="true"
            aria-label={`S.E.E.D. details for ${selectedSeed.id}`}
            onClick={(e) => {
              if (e.target === e.currentTarget) setSelectedSeed(null);
            }}
          >
            <div className="w-full max-w-3xl max-h-[90vh] bg-st-surface border border-st-border rounded-2xl shadow-2xl flex flex-col overflow-hidden">
              <div className="px-5 py-3.5 border-b border-st-border flex items-start justify-between gap-4 shrink-0">
                <div className="min-w-0 space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono text-xs font-bold text-st-copper-soft">
                      {selectedSeed.id}
                    </span>
                    <span
                      className={`text-[10px] font-mono px-1.5 py-0.5 rounded border uppercase ${getPriorityBadgeClass(
                        selectedSeed.priority
                      )}`}
                    >
                      {selectedSeed.priority || "medium"}
                    </span>
                    <span
                      className={`text-[10px] font-mono px-1.5 py-0.5 rounded border uppercase ${getStageBadgeClass(
                        selectedSeed
                      )}`}
                    >
                      {stageLabel}
                    </span>
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-st-card border border-st-border text-st-muted-fg">
                      {selectedSeed.privacy_tier || "tier-1-personal-private"}
                    </span>
                  </div>
                  <h2 className="text-lg font-semibold text-st-fg leading-snug">
                    {selectedSeed.title}
                  </h2>
                </div>
                <button
                  type="button"
                  onClick={() => setSelectedSeed(null)}
                  aria-label="Close S.E.E.D. detail view"
                  className="p-1.5 rounded-lg text-st-muted-fg hover:text-st-fg hover:bg-st-muted"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="p-5 overflow-y-auto flex-1 space-y-4 text-xs">
                <div className="rounded-xl border border-st-border bg-st-card p-4 space-y-1.5">
                  <div className="font-mono uppercase tracking-wider text-st-muted-fg text-[10px]">
                    Summary (Frontmatter)
                  </div>
                  <p className="text-sm text-st-fg/95 leading-relaxed whitespace-pre-wrap">
                    {selectedSeed.summary || "No summary recorded in frontmatter."}
                  </p>
                </div>

                <div className="rounded-xl border border-st-border bg-st-card p-4 space-y-2.5">
                  <div className="font-mono uppercase tracking-wider text-st-muted-fg text-[10px]">
                    Metadata Fields
                  </div>
                  <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                    {metaRows.map(([label, val]) => (
                      <div
                        key={label}
                        className="rounded-lg border border-st-border/70 bg-st-surface p-2"
                      >
                        <div className="text-[10px] font-mono text-st-muted-fg">{label}</div>
                        <div className="mt-0.5 font-mono text-st-fg break-all">{val}</div>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="rounded-lg border border-dashed border-st-border bg-st-bg/60 px-3 py-2 text-[11px] font-mono text-st-muted-fg">
                  Frontmatter-only view — Markdown body prose stays strictly local in seed-vault.
                </div>
              </div>

              <div className="px-5 py-3 border-t border-st-border flex flex-wrap items-center gap-2 shrink-0">
                <button
                  type="button"
                  onClick={() => copyText(`modal-shape:${selectedSeed.id}`, shapePrompt)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-st-copper/60 bg-st-copper/15 hover:bg-st-copper/25 text-xs font-mono text-st-fg"
                >
                  {copiedKey === `modal-shape:${selectedSeed.id}` ? (
                    <>
                      <Check className="w-3.5 h-3.5 text-st-mission" />
                      Copied Shape Prompt
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-3.5 h-3.5 text-st-copper-soft" />
                      Copy Shape Prompt
                    </>
                  )}
                </button>
                <button
                  type="button"
                  onClick={() => copyText(`modal-cli:${selectedSeed.id}`, cliCmd)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-st-border bg-st-card hover:border-st-mission text-xs font-mono text-st-stone"
                >
                  {copiedKey === `modal-cli:${selectedSeed.id}` ? (
                    <>
                      <Check className="w-3.5 h-3.5 text-st-mission" />
                      Copied CLI Command
                    </>
                  ) : (
                    <>
                      <Copy className="w-3.5 h-3.5" />
                      Copy seed.py Command
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        );
      })()}
    </section>
  );
}
