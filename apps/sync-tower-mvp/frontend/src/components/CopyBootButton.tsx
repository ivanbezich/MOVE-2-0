import { useState, type MouseEvent } from "react";
import { AlertCircle, Check, Copy, Loader2 } from "lucide-react";
import { api } from "../api/client";

export async function copyTextToClipboard(text: string): Promise<boolean> {
  if (navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // Fall through to execCommand fallback (handles expired gesture after async fetch)
    }
  }
  const textarea = document.createElement("textarea");
  textarea.value = text;
  textarea.readOnly = true;
  textarea.style.position = "fixed";
  textarea.style.top = "0";
  textarea.style.left = "0";
  textarea.style.opacity = "0";
  textarea.style.pointerEvents = "none";
  document.body.appendChild(textarea);
  try {
    textarea.focus();
    textarea.select();
    textarea.setSelectionRange(0, text.length);
    return document.execCommand("copy");
  } catch {
    return false;
  } finally {
    document.body.removeChild(textarea);
  }
}

interface Props {
  itemId: string;
  compact?: boolean;
  label?: string;
  className?: string;
}

export function CopyBootButton({ itemId, compact = false, label, className = "" }: Props) {
  const [status, setStatus] = useState<"idle" | "loading" | "copied" | "error">("idle");

  const handleCopy = async (e: MouseEvent<HTMLButtonElement>) => {
    e.stopPropagation();
    e.preventDefault();
    if (status === "loading") return;
    setStatus("loading");
    try {
      const res = await api.getItemBoot(itemId);
      const ok = await copyTextToClipboard(res.markdown);
      setStatus(ok ? "copied" : "error");
    } catch {
      setStatus("error");
    }
    window.setTimeout(() => {
      setStatus("idle");
    }, 1800);
  };

  const title =
    status === "copied"
      ? `Copied boot prompt for ${itemId}`
      : status === "error"
        ? `Failed to copy boot prompt for ${itemId}`
        : `Copy boot prompt for ${itemId} to drop in chat`;

  const stateClass =
    status === "copied"
      ? "border-emerald-500/50 bg-emerald-500/15 text-emerald-300"
      : status === "error"
        ? "border-rose-500/50 bg-rose-500/15 text-rose-300"
        : "border-st-border bg-st-surface/80 text-st-muted-fg hover:border-st-mission hover:text-st-mission";

  const icon =
    status === "loading" ? (
      <Loader2 className="w-3 h-3 animate-spin shrink-0" />
    ) : status === "copied" ? (
      <Check className="w-3 h-3 shrink-0" />
    ) : status === "error" ? (
      <AlertCircle className="w-3 h-3 shrink-0" />
    ) : (
      <Copy className="w-3 h-3 shrink-0" />
    );

  return (
    <button
      type="button"
      onClick={handleCopy}
      disabled={status === "loading"}
      title={title}
      aria-label={title}
      className={`inline-flex items-center gap-1 font-mono rounded border transition-colors shrink-0 disabled:opacity-60 ${
        compact ? "p-1 text-[10px]" : "px-2 py-0.5 text-[10px]"
      } ${stateClass} ${className}`}
    >
      {icon}
      {!compact && (
        <span>
          {status === "copied"
            ? "Copied"
            : status === "error"
              ? "Error"
              : label || "Copy"}
        </span>
      )}
    </button>
  );
}
