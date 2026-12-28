/**
 * MOVE Email Bridge — Deterministic Owner Sender & SPF/DKIM Verification
 * SPDX-License-Identifier: MIT
 *
 * OWASP ASI01 Lock 1 Guard:
 * Owner privileges and owner-sot/ retrieval are unlocked ONLY when BOTH:
 *   1. Exact parsed From address matches an entry in ownerAllowlist
 *   2. Authentication-Results reports BOTH spf=pass AND dkim=pass
 * Any missing, ambiguous, fail, softfail, none, temperror, or permerror header
 * downgrades the sender to the untrusted external tier.
 */

const ANGLE_ADDR_RE = /<([^<>]+)>/;
const BARE_EMAIL_RE = /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/;

export function extractEmailAddress(raw) {
  if (!raw) return "";
  const input = Array.isArray(raw) ? String(raw[0] || "") : String(raw);
  const trimmed = input.trim();
  if (!trimmed) return "";

  const angleMatch = trimmed.match(ANGLE_ADDR_RE);
  const candidate = (angleMatch ? angleMatch[1] : trimmed).trim().toLowerCase();
  if (!BARE_EMAIL_RE.test(candidate)) return "";
  return candidate;
}

function normalizeHeaderValues(headerValue) {
  if (!headerValue) return [];
  if (Array.isArray(headerValue)) {
    return headerValue.map((v) => String(v || "").trim()).filter(Boolean);
  }
  const text = String(headerValue).trim();
  return text ? [text] : [];
}

function parseMechanismResult(authHeaderText, mechanism) {
  // Match tokens like `spf=pass`, `dkim=fail`, `spf=softfail`, ignoring substrings.
  const re = new RegExp(`(?:^|[;\\s])${mechanism}=([a-z]+)(?=$|[;\\s(])`, "gi");
  const matches = [];
  let match;
  while ((match = re.exec(authHeaderText)) !== null) {
    matches.push(match[1].toLowerCase());
  }
  if (matches.length === 0) return "missing";
  // Fail-closed: if any occurrence is not `pass`, treat the mechanism as failing.
  const nonPass = matches.find((status) => status !== "pass");
  return nonPass || "pass";
}

export function verifyOwnerSender({
  fromAddress,
  authenticationResults,
  ownerAllowlist = [],
} = {}) {
  const email = extractEmailAddress(fromAddress);
  const allowSet = new Set(
    (Array.isArray(ownerAllowlist) ? ownerAllowlist : [])
      .map((a) => extractEmailAddress(a))
      .filter(Boolean)
  );

  if (!email) {
    return {
      isOwnerVerified: false,
      email: "",
      spf: "unknown",
      dkim: "unknown",
      reason: "invalid_or_missing_from",
    };
  }

  if (!allowSet.has(email)) {
    return {
      isOwnerVerified: false,
      email,
      spf: "skipped",
      dkim: "skipped",
      reason: "not_in_owner_allowlist",
    };
  }

  const headers = normalizeHeaderValues(authenticationResults);
  if (headers.length === 0) {
    return {
      isOwnerVerified: false,
      email,
      spf: "missing",
      dkim: "missing",
      reason: "missing_authentication_results",
    };
  }

  const combined = headers.join(" ; ");
  const spf = parseMechanismResult(combined, "spf");
  const dkim = parseMechanismResult(combined, "dkim");

  if (spf !== "pass" || dkim !== "pass") {
    return {
      isOwnerVerified: false,
      email,
      spf,
      dkim,
      reason: `auth_check_failed(spf=${spf},dkim=${dkim})`,
    };
  }

  return {
    isOwnerVerified: true,
    email,
    spf,
    dkim,
    reason: "verified_owner_spf_dkim_pass",
  };
}
