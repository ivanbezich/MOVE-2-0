/**
 * MOVE Email Bridge — Two-Tier Read-Only Locked-SoT Loader
 * SPDX-License-Identifier: MIT
 *
 * Security invariant (Lock 1):
 * - External/unverified callers receive ONLY `external-sot.md` content.
 *   `owner-sot/` and `routes.json` are NEVER read into prompt context when
 *   `isOwnerVerified !== true`.
 * - Path traversal is rejected unconditionally.
 */
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { resolve, sep } from "node:path";

const DEFAULT_MAX_FILE_BYTES = 64 * 1024;
const ALLOWED_SOT_EXT_RE = /\.(md|txt|json)$/i;

function assertSafeChildPath(baseDir, targetPath) {
  const resolvedBase = resolve(baseDir);
  const resolvedTarget = resolve(targetPath);
  if (
    resolvedTarget !== resolvedBase &&
    !resolvedTarget.startsWith(resolvedBase + sep)
  ) {
    throw new Error("Unsafe path traversal detected in SoT loader");
  }
  return resolvedTarget;
}

function readBoundedText(filePath, maxBytes = DEFAULT_MAX_FILE_BYTES) {
  if (!existsSync(filePath)) return "";
  const raw = readFileSync(filePath, "utf8");
  return raw.length > maxBytes ? raw.slice(0, maxBytes) : raw;
}

export function loadRoutes(dataDir) {
  if (!dataDir) return [];
  const routesPath = assertSafeChildPath(dataDir, resolve(dataDir, "routes.json"));
  if (!existsSync(routesPath)) return [];

  try {
    const parsed = JSON.parse(readFileSync(routesPath, "utf8"));
    const list = Array.isArray(parsed) ? parsed : Array.isArray(parsed?.routes) ? parsed.routes : [];
    return list
      .filter((entry) => entry && typeof entry === "object" && entry.enabled !== false)
      .map((entry) => ({
        projectSlug: String(entry.projectSlug || entry.project_slug || "unassigned").trim() || "unassigned",
        senders: Array.isArray(entry.senders)
          ? entry.senders.map((s) => String(s || "").trim().toLowerCase()).filter(Boolean)
          : [],
        domains: Array.isArray(entry.domains)
          ? entry.domains.map((d) => String(d || "").trim().toLowerCase()).filter(Boolean)
          : [],
        keywords: Array.isArray(entry.keywords)
          ? entry.keywords.map((k) => String(k || "").trim().toLowerCase()).filter(Boolean)
          : [],
      }));
  } catch {
    return [];
  }
}

export function matchRoute({ from = "", subject = "", routes = [] } = {}) {
  const sender = String(from || "").trim().toLowerCase();
  const domain = sender.includes("@") ? sender.split("@").pop() : "";
  const subj = String(subject || "").toLowerCase();

  for (const route of Array.isArray(routes) ? routes : []) {
    if (route.senders.includes(sender)) return route.projectSlug;
    if (domain && route.domains.includes(domain)) return route.projectSlug;
    if (route.keywords.some((kw) => kw && subj.includes(kw))) return route.projectSlug;
  }
  return "unassigned";
}

function readOwnerSotDir(dataDir, maxTotalBytes = DEFAULT_MAX_FILE_BYTES) {
  const ownerDir = assertSafeChildPath(dataDir, resolve(dataDir, "owner-sot"));
  if (!existsSync(ownerDir)) return "";

  const entries = readdirSync(ownerDir, { withFileTypes: true })
    .filter((entry) => entry.isFile() && ALLOWED_SOT_EXT_RE.test(entry.name))
    .sort((a, b) => a.name.localeCompare(b.name));

  const chunks = [];
  let remaining = maxTotalBytes;
  for (const entry of entries) {
    if (remaining <= 0) break;
    const filePath = assertSafeChildPath(ownerDir, resolve(ownerDir, entry.name));
    const text = readBoundedText(filePath, remaining);
    if (text) {
      chunks.push(`### ${entry.name}\n${text.trim()}`);
      remaining -= text.length;
    }
  }
  return chunks.join("\n\n");
}

/**
 * Loads strictly the SoT slice permitted for the verified sender tier.
 * When `isOwnerVerified !== true`, `owner-sot/` and `routes.json` are NEVER accessed.
 */
export function loadSotForTier({ dataDir, isOwnerVerified = false } = {}) {
  if (!dataDir) {
    return { tier: isOwnerVerified ? "owner" : "external", externalSot: "", ownerSot: "", routes: [] };
  }

  const externalPath = assertSafeChildPath(dataDir, resolve(dataDir, "external-sot.md"));
  const externalSot = readBoundedText(externalPath).trim();

  if (isOwnerVerified !== true) {
    return {
      tier: "external",
      externalSot,
      ownerSot: "",
      routes: [],
    };
  }

  return {
    tier: "owner",
    externalSot,
    ownerSot: readOwnerSotDir(dataDir),
    routes: loadRoutes(dataDir),
  };
}
