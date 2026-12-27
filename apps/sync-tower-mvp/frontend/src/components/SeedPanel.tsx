import { useEffect, useState } from "react";
import { Check, Copy, Sprout } from "lucide-react";
import { api } from "../api/client";
import type { SeedOverlayResponse } from "../types/mvp";

type ModeFilter = "all" | "project" | "ops" | "governance";

interface SeedPanelProps {
  refreshNonce: number;
}

export function SeedPanel({ refreshNonce }: SeedPanelProps) {
  const [overlay, setOverlay] = useState<SeedOverlayResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [modeFilter, setModeFilter] = useState<ModeFilter>("all");
  const [copiedId, setCopiedId] = useState<string | null>(null);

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

  const handleCopy = (id: string) => {
    navigator.clipboard?.writeText(id).catch(() => undefined);
    setCopiedId(id);
    setTimeout(() => setCopiedId((prev) => (prev === id ? null : prev)), 1500);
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

  const visibleItems = overlay.items.filter(
    (item) => modeFilter === "all" || (item.work_mode || "project") === modeFilter
  );

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Sprout className="w-5 h-5 text-st-mission" />
          <div>
            <h1 className="st-heading text-lg text-st-fg">S.E.E.D. Incubator</h1>
            <p className="text-xs font-mono text-st-muted-fg">
              Read-only local frontmatter overlay · never written to Git or snapshots
            </p>
          </div>
        </div>

        <div className="flex items-center gap-1 bg-st-surface border border-st-border rounded-lg p-1">
          {(["all", "project", "ops", "governance"] as const).map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => setModeFilter(m)}
              className={`px-2.5 py-1 rounded text-[11px] font-mono capitalize transition-colors ${
                modeFilter === m
                  ? "bg-st-copper text-st-fg font-semibold"
                  : "text-st-muted-fg hover:text-st-fg"
              }`}
            >
              {m}
            </button>
          ))}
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
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
            {(
              [
                ["raw", overlay.counts.raw],
                ["brainstormed", overlay.counts.brainstormed],
                ["concept", overlay.counts.concept],
                ["ready", overlay.counts.ready],
                ["promoted", overlay.counts.promoted],
              ] as const
            ).map(([label, count]) => (
              <div
                key={label}
                className="rounded-lg border border-st-border bg-st-surface px-3 py-2 flex items-center justify-between"
              >
                <span className="text-[11px] font-mono uppercase text-st-muted-fg">{label}</span>
                <span className="text-sm font-mono font-semibold text-st-fg">{count}</span>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
            {visibleItems.map((item) => (
              <article
                key={item.id}
                className="rounded-lg border border-st-border bg-st-card p-3 space-y-2 hover:border-st-copper-soft transition-colors"
              >
                <div className="flex items-start justify-between gap-2">
                  <button
                    type="button"
                    onClick={() => handleCopy(item.id)}
                    title="Copy SEED ID"
                    className="inline-flex items-center gap-1 text-[11px] font-mono text-st-copper-soft hover:text-st-fg"
                  >
                    {item.id}
                    {copiedId === item.id ? (
                      <Check className="w-3 h-3 text-st-mission" />
                    ) : (
                      <Copy className="w-3 h-3 opacity-60" />
                    )}
                  </button>
                  <span className="text-[10px] font-mono px-1.5 py-0.5 rounded border border-st-border bg-st-bg text-st-stone uppercase">
                    {item.stage}
                  </span>
                </div>
                <h2 className="text-sm font-medium text-st-fg leading-snug">{item.title}</h2>
                <div className="flex flex-wrap items-center gap-1.5 text-[10px] font-mono text-st-muted-fg">
                  <span>{item.work_mode || "project"}</span>
                  <span>·</span>
                  <span>{item.priority}</span>
                  {item.roadmap_ref && (
                    <>
                      <span>·</span>
                      <span className="text-st-mission">{item.roadmap_ref}</span>
                    </>
                  )}
                  {item.promoted_to && (
                    <>
                      <span>·</span>
                      <span className="text-st-fg">→ {item.promoted_to}</span>
                    </>
                  )}
                </div>
              </article>
            ))}
          </div>
          {visibleItems.length === 0 && (
            <div className="py-8 text-center text-xs font-mono text-st-muted-fg">
              No S.E.E.D. items match filter "{modeFilter}".
            </div>
          )}
        </>
      )}
    </section>
  );
}
