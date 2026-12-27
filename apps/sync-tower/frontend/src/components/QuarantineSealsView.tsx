import { useEffect, useState } from "react";
import type { QuarantineResponse, QuarantineSeal } from "../types/visualizer";

interface QuarantineSealsViewProps {
  quarantine: QuarantineResponse | null;
}

export function QuarantineSealsView({ quarantine }: QuarantineSealsViewProps) {
  const [selectedSeal, setSelectedSeal] = useState<QuarantineSeal | null>(
    quarantine?.seals[0] ?? null
  );

  useEffect(() => {
    setSelectedSeal((prev) => {
      if (!quarantine || quarantine.seals.length === 0) return null;
      if (prev && quarantine.seals.some((s) => s.session_id === prev.session_id)) return prev;
      return quarantine.seals[0] ?? null;
    });
  }, [quarantine]);

  return (
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
      <div className="rounded-lg border border-slate-800 bg-slate-900/70 p-3 lg:col-span-4">
        <h2 className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-300">
          Stage 3.5 Session Seals ({quarantine?.total_seals ?? 0})
        </h2>
        <div className="max-h-[540px] space-y-1.5 overflow-y-auto">
          {!quarantine || quarantine.seals.length === 0 ? (
            <p className="py-6 text-center text-xs text-slate-500">
              No quarantine seals recorded yet.
            </p>
          ) : (
            quarantine.seals.map((seal) => (
              <button
                key={seal.session_id}
                type="button"
                onClick={() => setSelectedSeal(seal)}
                className={`flex w-full items-center justify-between gap-2 rounded-md px-2.5 py-2 text-left text-xs transition ${
                  selectedSeal?.session_id === seal.session_id
                    ? "bg-amber-500/20 text-amber-200 ring-1 ring-amber-500/40"
                    : "text-slate-300 hover:bg-slate-800/70"
                }`}
              >
                <div>
                  <p className="font-mono font-semibold">{seal.session_id}</p>
                  <p className="font-mono text-[10px] text-slate-400">
                    {seal.start_sha}..{seal.end_sha} · {seal.execution_mode}
                  </p>
                </div>
                <span
                  className={`rounded px-1.5 py-0.5 text-[10px] font-medium ${
                    seal.harvest_status === "pending_audit"
                      ? "bg-amber-500/25 text-amber-200"
                      : seal.harvest_status === "harvested"
                        ? "bg-emerald-500/20 text-emerald-300"
                        : "bg-slate-800 text-slate-400"
                  }`}
                >
                  {seal.harvest_status}
                </span>
              </button>
            ))
          )}
        </div>
      </div>

      <div className="min-h-[540px] rounded-lg border border-slate-800 bg-slate-900/70 p-4 lg:col-span-8">
        {selectedSeal ? (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-2.5">
              <div>
                <h3 className="font-mono text-sm font-semibold text-slate-100">
                  {selectedSeal.session_id} ({selectedSeal.harness})
                </h3>
                <p className="font-mono text-[11px] text-slate-400">
                  {selectedSeal.start_sha}..{selectedSeal.end_sha} · created{" "}
                  {selectedSeal.created_at}
                </p>
              </div>
              <span className="rounded bg-slate-800 px-2 py-1 font-mono text-xs text-slate-200">
                {selectedSeal.harvest_status}
              </span>
            </div>

            <div>
              <h4 className="mb-1.5 text-xs font-semibold uppercase tracking-wider text-slate-400">
                Touched Paths ({selectedSeal.touched_paths.length})
              </h4>
              {selectedSeal.touched_paths.length === 0 ? (
                <p className="text-xs italic text-slate-500">No tracked file changes.</p>
              ) : (
                <ul className="space-y-1 rounded border border-slate-800 bg-slate-950 p-2.5 font-mono text-xs text-slate-300">
                  {selectedSeal.touched_paths.map((p) => (
                    <li key={p}>{p}</li>
                  ))}
                </ul>
              )}
            </div>

            <div>
              <h4 className="mb-1.5 text-xs font-semibold uppercase tracking-wider text-slate-400">
                Staged Candidate Paths ({selectedSeal.candidate_paths.length})
              </h4>
              {selectedSeal.candidate_paths.length === 0 ? (
                <p className="text-xs italic text-slate-500">None staged.</p>
              ) : (
                <ul className="space-y-1 rounded border border-slate-800 bg-slate-950 p-2.5 font-mono text-xs text-amber-200">
                  {selectedSeal.candidate_paths.map((p) => (
                    <li key={p}>{p}</li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        ) : (
          <p className="py-12 text-center text-xs text-slate-500">
            Select a quarantine seal to inspect its diff range and candidate paths.
          </p>
        )}
      </div>
    </div>
  );
}
