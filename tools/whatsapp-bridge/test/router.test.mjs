import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import {
  buildHermesAuthHeaders,
  buildIntakeSummary,
  canInvokeTarget,
  enqueueAuthorizedDispatch,
  extractDraftPendings,
  forwardDispatchToHermes,
  parseTargetPrefix,
  readJsonlTail,
  recordProjectInboxDrop,
  resolveGroupRoute,
  resolveSenderPolicy,
  transitionPickupItem,
  validateAndSanitizeContactPolicies,
  validateAndSanitizeGroupRoutes,
} from "../src/router.mjs";

test("Silent-by-default sender privilege engine blocks third parties and allows configured owner", () => {
  const settings = {
    contactPolicies: [
      { id: "+1 555 010 0001", label: "Owner Test", role: "full_command" },
      { id: "+1 555 010 0002", label: "Sister Test", role: "capture_only_silent" },
      { id: "+1 555 010 0003", label: "Reader Test", role: "read_fetch" },
    ],
  };

  // Unknown sender -> silent, zero tools
  const unknown = resolveSenderPolicy({
    senderJid: "15559999999@s.whatsapp.net",
    fromMe: false,
    selfJids: ["15550000000@s.whatsapp.net"],
    settings,
  });
  assert.equal(unknown.role, "capture_only_silent");
  assert.equal(unknown.replyAllowed, false);
  assert.equal(canInvokeTarget(unknown, "hermes"), false);
  assert.equal(canInvokeTarget(unknown, "agy"), false);
  assert.equal(canInvokeTarget(unknown, "davinci"), false);

  // Explicitly capture-only contact
  const sister = resolveSenderPolicy({
    senderJid: "15550100002@s.whatsapp.net",
    fromMe: false,
    settings,
  });
  assert.equal(sister.replyAllowed, false);
  assert.equal(canInvokeTarget(sister, "agy"), false);

  // Read/fetch only
  const reader = resolveSenderPolicy({
    senderJid: "15550100003@s.whatsapp.net",
    fromMe: false,
    settings,
  });
  assert.equal(reader.replyAllowed, true);
  assert.equal(reader.readFetch, true);
  assert.equal(canInvokeTarget(reader, "hermes"), false);

  // Configured owner -> full command
  const owner = resolveSenderPolicy({
    senderJid: "15550100001@s.whatsapp.net",
    fromMe: false,
    settings,
  });
  assert.equal(owner.replyAllowed, true);
  assert.equal(canInvokeTarget(owner, "hermes"), true);
  assert.equal(canInvokeTarget(owner, "agy"), true);
  assert.equal(canInvokeTarget(owner, "davinci"), true);
});

test("Target prefix parser handles @hermes, @agy, /agy, and @davinci cleanly", () => {
  assert.deepEqual(parseTargetPrefix("@hermes summarize today"), {
    target: "hermes",
    prefixUsed: "@HERMES",
    instruction: "summarize today",
  });
  assert.deepEqual(parseTargetPrefix("@davinci: triage Bahia docs"), {
    target: "davinci",
    prefixUsed: "@DAVINCI",
    instruction: "triage Bahia docs",
  });
  assert.deepEqual(parseTargetPrefix("/agy status"), {
    target: "agy",
    prefixUsed: "/AGY",
    instruction: "status",
  });
  assert.equal(parseTargetPrefix("Hey can @davinci look later?"), null);
});

test("Group-to-project router drops untrusted file + draft pendings into project inbox", () => {
  const dir = mkdtempSync(join(tmpdir(), "move-router-test-"));
  try {
    const settings = {
      groupRoutes: [
        {
          groupJid: "120363000000000001@g.us",
          groupName: "Sample Project Group",
          projectSlug: "sample-project",
          captureFiles: true,
          extractPendings: true,
        },
      ],
    };

    const route = resolveGroupRoute({
      chatJid: "120363000000000001@g.us",
      chatName: "Sample Project Group",
      settings,
    });
    assert.equal(route.mapped, true);
    assert.equal(route.projectSlug, "sample-project");

    const drop = recordProjectInboxDrop({
      dataDir: dir,
      route,
      chatName: "Sample Project Group",
      parsedMsg: {
        id: "msg-1",
        chatJid: "120363000000000001@g.us",
        senderJid: "15550100002@s.whatsapp.net",
        senderName: "Collaborator",
        timestamp: 1735300000,
        text: "Sharing the floorplan.\nPendiente: revisar presupuesto el viernes",
      },
      localMediaPath: "/tmp/floorplan.pdf",
    });

    assert.equal(drop.untrustedData, true);
    assert.deepEqual(drop.draftPendings, ["Pendiente: revisar presupuesto el viernes"]);

    const inboxDir = join(dir, "project-inboxes", "sample-project");
    assert.equal(existsSync(join(inboxDir, "INBOX.md")), true);
    assert.equal(existsSync(join(inboxDir, "DRAFT_PENDINGS.md")), true);
    assert.match(readFileSync(join(inboxDir, "INBOX.md"), "utf8"), /floorplan\.pdf/);
    assert.match(readFileSync(join(inboxDir, "DRAFT_PENDINGS.md"), "utf8"), /revisar presupuesto/);

    // Verify dispatch queue append/read
    const item = enqueueAuthorizedDispatch({
      dataDir: dir,
      target: "davinci",
      prefixUsed: "@DAVINCI",
      instruction: "review floorplan",
      parsedMsg: { id: "msg-2", chatJid: "120363000000000001@g.us", senderJid: "15550100001@s.whatsapp.net" },
      chatName: "Sample Project Group",
      route,
      policy: { role: "full_command" },
    });
    assert.equal(item.target, "davinci");
    const tail = readJsonlTail(join(dir, "dispatch-queue.jsonl"), 5);
    assert.equal(tail.length, 1);
    assert.equal(tail[0].projectSlug, "sample-project");

    // Draft pending extraction check
    assert.equal(extractDraftPendings("Just saying hi!").length, 0);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("Hermes dispatch forwarder posts authorized events and fails soft when unset/offline", async () => {
  const sampleItem = {
    id: "dsp-test-1",
    target: "hermes",
    instruction: "summarize status",
    projectSlug: "sample-project",
  };

  // Unconfigured -> skips cleanly
  const skipped = await forwardDispatchToHermes(sampleItem, { hermesUrl: "" });
  assert.equal(skipped.forwarded, false);
  assert.equal(skipped.reason, "not_configured");

  // Configured -> sends JSON with Bearer token
  let captured = null;
  const okRes = await forwardDispatchToHermes(sampleItem, {
    hermesUrl: "http://127.0.0.1:9119/api/comms-hub/dispatch",
    hermesToken: "test-token",
    fetchImpl: async (url, init) => {
      captured = { url, init, body: JSON.parse(init.body) };
      return { ok: true, status: 202 };
    },
  });
  assert.equal(okRes.forwarded, true);
  assert.equal(okRes.status, 202);
  assert.equal(captured.url, "http://127.0.0.1:9119/api/comms-hub/dispatch");
  assert.equal(captured.init.headers.Authorization, "Bearer test-token");
  assert.equal(captured.body.source, "move-comms-hub");
  assert.equal(captured.body.target, "hermes");

  // Network failure -> fails soft without throwing
  const failRes = await forwardDispatchToHermes(sampleItem, {
    hermesUrl: "http://127.0.0.1:9119/api/comms-hub/dispatch",
    fetchImpl: async () => {
      throw new Error("ECONNREFUSED");
    },
  });
  assert.equal(failRes.forwarded, false);
  assert.match(failRes.error, /ECONNREFUSED/);
});

test("Hermes dispatch forwarder supports generic V2 and github HMAC webhook signatures", async () => {
  const sampleItem = {
    id: "dsp-hmac-1",
    target: "hermes",
    instruction: "check status",
    projectSlug: "move-common",
  };
  const secret = "whsec_test_secret_123";
  const nowMs = 1798500000123;
  const expectedTs = "1798500000";

  // Default when secret is provided -> Hermes generic V2 (X-Webhook-Timestamp + X-Webhook-Signature-V2)
  let capturedV2 = null;
  const v2Res = await forwardDispatchToHermes(sampleItem, {
    hermesUrl: "http://127.0.0.1:9119/webhooks/move-comms-hub",
    hermesSecret: secret,
    hermesToken: "ignored-bearer-token",
    nowMs,
    fetchImpl: async (url, init) => {
      capturedV2 = { url, headers: init.headers, body: init.body };
      return { ok: true, status: 200 };
    },
  });
  assert.equal(v2Res.forwarded, true);
  assert.equal(v2Res.status, 200);
  assert.equal(capturedV2.headers["X-Webhook-Timestamp"], expectedTs);
  const expectedV2Sig = createHmac("sha256", secret)
    .update(`${expectedTs}.${capturedV2.body}`, "utf8")
    .digest("hex");
  assert.equal(capturedV2.headers["X-Webhook-Signature-V2"], expectedV2Sig);
  assert.equal(capturedV2.headers["X-Hub-Signature-256"], undefined);
  assert.equal(capturedV2.headers.Authorization, undefined);

  // Explicit github mode -> X-Hub-Signature-256 only
  const rawBody = JSON.stringify({
    source: "move-comms-hub",
    event: "authorized_dispatch",
    ...sampleItem,
  });
  const ghHeaders = buildHermesAuthHeaders({
    rawBody,
    hermesSecret: secret,
    signatureMode: "github",
    nowMs,
  });
  const expectedGhSig =
    "sha256=" + createHmac("sha256", secret).update(rawBody, "utf8").digest("hex");
  assert.equal(ghHeaders["X-Hub-Signature-256"], expectedGhSig);
  assert.equal(ghHeaders["X-Webhook-Signature-V2"], undefined);
  assert.equal(ghHeaders["X-Webhook-Timestamp"], undefined);
  assert.equal(ghHeaders.Authorization, undefined);
});

test("Sender privilege engine resolves WhatsApp @lid senders via Baileys reverse map", () => {
  const dir = mkdtempSync(join(tmpdir(), "move-lid-test-"));
  try {
    mkdirSync(join(dir, "session"), { recursive: true });
    writeFileSync(
      join(dir, "session", "lid-mapping-999000111222_reverse.json"),
      JSON.stringify("15550100001"),
      "utf8"
    );
    const settings = {
      contactPolicies: [{ id: "+1 555 010 0001", label: "Owner Test", role: "full_command" }],
    };
    const policy = resolveSenderPolicy({
      senderJid: "999000111222@lid",
      fromMe: false,
      settings,
      dataDir: dir,
    });
    assert.equal(policy.role, "full_command");
    assert.equal(canInvokeTarget(policy, "davinci"), true);
    assert.equal(canInvokeTarget(policy, "hermes"), true);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("validateAndSanitizeGroupRoutes normalizes valid entries and rejects invalid ones", () => {
  const valid = validateAndSanitizeGroupRoutes([
    {
      groupJid: "120363000000000099@g.us",
      groupName: " Bahia Solar Ops! ",
      projectSlug: " Bahia Solar Ops! ",
      dropTarget: " C:\\tmp\\inbox ",
    },
    {
      groupName: "Design Crew",
      enabled: false,
      captureFiles: false,
    },
  ]);

  assert.equal(valid.ok, true);
  assert.equal(valid.routes.length, 2);
  assert.equal(valid.routes[0].projectSlug, "bahia-solar-ops");
  assert.equal(valid.routes[0].enabled, true);
  assert.equal(valid.routes[0].captureFiles, true);
  assert.equal(valid.routes[0].extractPendings, true);
  assert.equal(valid.routes[0].mode, "capture_only_silent");
  assert.equal(valid.routes[0].dropTarget, "C:\\tmp\\inbox");
  assert.equal(valid.routes[1].projectSlug, "design-crew");
  assert.equal(valid.routes[1].enabled, false);
  assert.equal(valid.routes[1].captureFiles, false);

  const emptyEntry = validateAndSanitizeGroupRoutes([{ groupJid: "   ", groupName: "" }]);
  assert.equal(emptyEntry.ok, false);
  assert.match(emptyEntry.error, /groupJid or groupName/i);

  const nonArray = validateAndSanitizeGroupRoutes("not-an-array");
  assert.equal(nonArray.ok, false);

  const nullByte = validateAndSanitizeGroupRoutes([
    { groupName: "Null Test", dropTarget: "project-inboxes/bad\0path" },
  ]);
  assert.equal(nullByte.ok, false);
  assert.match(nullByte.error, /dropTarget/i);

  const traversalPosix = validateAndSanitizeGroupRoutes([
    { groupName: "Traversal Posix", dropTarget: "../escape" },
  ]);
  assert.equal(traversalPosix.ok, false);
  assert.match(traversalPosix.error, /dropTarget/i);

  const traversalWin = validateAndSanitizeGroupRoutes([
    { groupName: "Traversal Win", dropTarget: "foo\\..\\bar" },
  ]);
  assert.equal(traversalWin.ok, false);
  assert.match(traversalWin.error, /dropTarget/i);
});

test("validateAndSanitizeContactPolicies validates roles, ids, and optional boolean overrides", () => {
  const valid = validateAndSanitizeContactPolicies([
    {
      id: "+1 555 010 0042",
      label: "Test Owner",
      role: "full_command",
      allowHermes: true,
      allowAgy: false,
      ignoredField: "drop-me",
    },
    {
      jid: "15550100043@s.whatsapp.net",
      role: "read_fetch",
    },
  ]);

  assert.equal(valid.ok, true);
  assert.equal(valid.policies.length, 2);
  assert.deepEqual(valid.policies[0], {
    id: "+1 555 010 0042",
    label: "Test Owner",
    role: "full_command",
    allowHermes: true,
    allowAgy: false,
  });
  assert.deepEqual(valid.policies[1], {
    id: "15550100043@s.whatsapp.net",
    label: "",
    role: "read_fetch",
  });

  const badRole = validateAndSanitizeContactPolicies([
    { id: "+1 555 010 0042", role: "super_admin_invalid" },
  ]);
  assert.equal(badRole.ok, false);
  assert.match(badRole.error, /Invalid privilege role/i);

  const missingId = validateAndSanitizeContactPolicies([{ label: "No ID", role: "capture_only_silent" }]);
  assert.equal(missingId.ok, false);

  const shortDigits = validateAndSanitizeContactPolicies([{ id: "123", role: "capture_only_silent" }]);
  assert.equal(shortDigits.ok, false);
});

test("group-scoped trustedSenders grants authority only in that group and supports domain/folder hints", () => {
  const validated = validateAndSanitizeGroupRoutes([
    {
      groupJid: "120363000000000055@g.us",
      groupName: "Ops Channel",
      domain: "operations",
      projectFolder: "ops/runbooks",
      autoMarkRead: true,
      checkInOnStart: true,
      trustedSenders: ["+1 555 010 0077"],
    },
  ]);
  assert.equal(validated.ok, true);
  const route = validated.routes[0];
  assert.equal(route.domain, "operations");
  assert.equal(route.projectFolder, "ops/runbooks");
  assert.equal(route.autoMarkRead, true);
  assert.equal(route.checkInOnStart, true);

  const badFolder = validateAndSanitizeGroupRoutes([
    { groupName: "Bad Folder", projectFolder: "../secrets" },
  ]);
  assert.equal(badFolder.ok, false);

  const resolvedRoute = resolveGroupRoute({
    chatJid: "120363000000000055@g.us",
    settings: { groupRoutes: validated.routes },
  });
  assert.equal(resolvedRoute.mapped, true);
  assert.equal(resolvedRoute.domain, "operations");

  // Allowed INSIDE the mapped group
  const inGroup = resolveSenderPolicy({
    senderJid: "15550100077@s.whatsapp.net",
    settings: {},
    groupRoute: resolvedRoute,
  });
  assert.equal(inGroup.role, "full_command");
  assert.equal(inGroup.scope, "group_trusted");

  // BLOCKED outside the group (DM or unmapped group)
  const outsideGroup = resolveSenderPolicy({
    senderJid: "15550100077@s.whatsapp.net",
    settings: {},
    groupRoute: { mapped: false },
  });
  assert.equal(outsideGroup.role, "capture_only_silent");
});

test("buildIntakeSummary merges redacted email/WA summaries and transitionPickupItem enforces single-writer lifecycle", () => {
  const waDir = mkdtempSync(join(tmpdir(), "move-wa-intake-"));
  const emailDir = mkdtempSync(join(tmpdir(), "move-email-intake-"));
  try {
    writeFileSync(
      join(waDir, "dispatch-queue.jsonl"),
      JSON.stringify({
        id: "dsp-101",
        createdAt: "2026-12-28T18:00:00Z",
        status: "queued",
        prefixUsed: "@DAVINCI",
        instruction: "Check 15551234567@s.whatsapp.net and bob@example.com",
        chatName: "Core Ops",
        projectSlug: "ops",
      }) + "\n",
      "utf8"
    );
    writeFileSync(
      join(emailDir, "dispatch-queue.jsonl"),
      JSON.stringify({
        id: "eml-42-abcd1234",
        created_at: "2026-12-28T18:05:00Z",
        status: "queued",
        command: "@hermes",
        subject: "Update for +1-555-999-8888",
        summary: "Summarize thread",
        project_slug: "alpha",
      }) + "\n",
      "utf8"
    );
    writeFileSync(
      join(emailDir, "triage-summary.jsonl"),
      JSON.stringify({
        id: "eml-42-abcd1234",
        timestamp: "2026-12-28T18:05:00Z",
        category: "actionable",
        project_slug: "alpha",
        sender_domain: "client.org",
        subject_redacted: "Subject",
        summary: "Summary",
        draft_ready: true,
        owner_verified: true,
      }) + "\n",
      "utf8"
    );

    const summary = buildIntakeSummary({
      waDataDir: waDir,
      emailDataDir: emailDir,
      connectionState: "connected",
      staleCommandCount: 0,
    });
    assert.equal(summary.ok, true);
    assert.equal(summary.email_bridge.status, "ok");
    assert.equal(summary.email_bridge.actionable_count, 1);
    assert.equal(summary.pickup_tray.queued_count, 2);
    const waItem = summary.pickup_tray.items.find((i) => i.pickup_id === "dsp-101");
    assert.equal(waItem.instruction_preview.includes("15551234567"), false);
    assert.equal(waItem.instruction_preview.includes("bob@example.com"), false);

    // Claim + idempotent replay + conflict
    const claimed = transitionPickupItem({
      waDataDir: waDir,
      emailDataDir: emailDir,
      pickupId: "eml-42-abcd1234",
      expectedStatus: "queued",
      nextStatus: "claimed",
      actor: "ivan",
      idempotencyKey: "key-1",
    });
    assert.equal(claimed.ok, true);
    assert.equal(claimed.item.status, "claimed");

    const replay = transitionPickupItem({
      waDataDir: waDir,
      emailDataDir: emailDir,
      pickupId: "eml-42-abcd1234",
      expectedStatus: "queued",
      nextStatus: "claimed",
      actor: "ivan",
      idempotencyKey: "key-1",
    });
    assert.equal(replay.ok, true);
    assert.equal(replay.idempotentReplay, true);

    const conflict = transitionPickupItem({
      waDataDir: waDir,
      emailDataDir: emailDir,
      pickupId: "eml-42-abcd1234",
      expectedStatus: "queued",
      nextStatus: "claimed",
      actor: "other",
      idempotencyKey: "key-2",
    });
    assert.equal(conflict.ok, false);
    assert.equal(conflict.httpStatus, 409);

    const handled = transitionPickupItem({
      waDataDir: waDir,
      emailDataDir: emailDir,
      pickupId: "eml-42-abcd1234",
      expectedStatus: "claimed",
      nextStatus: "handled",
      actor: "ivan",
      resolutionNote: "Done",
    });
    assert.equal(handled.ok, true);
    assert.equal(handled.item.status, "handled");
  } finally {
    rmSync(waDir, { recursive: true, force: true });
    rmSync(emailDir, { recursive: true, force: true });
  }
});
