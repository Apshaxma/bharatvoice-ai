import { test, expect } from "bun:test";
import { convexTest } from "convex-test";
import schema from "../src/convex/schema";
import { api, internal } from "../src/convex/_generated/api";
const modules = {
  "./_generated/server.js": () => import("../src/convex/_generated/server"),
  "./agentDb.ts": () => import("../src/convex/agentDb"),
  "./transcriptions.ts": () => import("../src/convex/transcriptions"),
  "./audio.ts": () => import("../src/convex/audio"),
};
test("approval ownership, concurrent consumption and session erasure", async () => {
  const t = convexTest(schema, modules);
  const { user, other, conv, run, id, denied } = await t.run(async (ctx) => {
    const user = await ctx.db.insert("users", {}),
      other = await ctx.db.insert("users", {});
    const conv = await ctx.db.insert("conversations", {
      userId: user,
      title: "fixture",
      source: "text",
      messageCount: 0,
    });
    const run = await ctx.db.insert("agentRuns", {
      userId: user,
      conversationId: conv,
      requestId: "fixture",
      inputType: "text",
      status: "pending_approval",
      totalLatencyMs: 1,
    });
    const id = await ctx.db.insert("approvals", {
      userId: user,
      conversationId: conv,
      runId: run,
      status: "pending",
      summary: "Simulated route",
      args: { from: "Mumbai", to: "Pune" },
      toolName: "bookCab",
    });
    await ctx.db.insert("agentMessages", {
      conversationId: conv,
      userId: user,
      role: "user",
      content: "private fixture",
    });
    await ctx.db.insert("transcriptions", {
      userId: user,
      transcript: "private fixture",
      mode: "test",
      provider: "fixture",
      model: "fixture",
      status: "success",
      requestId: "fixture",
      sttLatencyMs: 1,
      totalLatencyMs: 1,
    });
    const denied = await ctx.db.insert("approvals", {
      userId: user,
      conversationId: conv,
      runId: run,
      status: "pending",
      summary: "Simulated alternative",
      args: { from: "Delhi", to: "Chennai" },
      toolName: "bookCab",
    });
    return { user, other, conv, run, id, denied };
  });
  const owner = t.withIdentity({ subject: user + "|session" }),
    stranger = t.withIdentity({ subject: other + "|session" });
  expect(
    await owner.query(api.agentDb.listMessages, { conversationId: conv }),
  ).toHaveLength(1);
  expect(
    await stranger.query(api.agentDb.listMessages, { conversationId: conv }),
  ).toEqual([]);
  expect(
    await t.query(api.agentDb.listMessages, { conversationId: conv }),
  ).toEqual([]);
  expect(await owner.query(api.transcriptions.listRecent, {})).toHaveLength(1);
  expect(await stranger.query(api.transcriptions.listRecent, {})).toEqual([]);
  expect(await t.query(api.transcriptions.listRecent, {})).toEqual([]);
  const decide = { approvalId: id, decision: "approved" as const };
  await expect(t.mutation(api.audio.generateUploadUrl, {})).rejects.toThrow();
  await expect(
    t.mutation(api.agentDb.decideApproval, decide),
  ).rejects.toThrow();
  await expect(
    stranger.mutation(api.agentDb.decideApproval, decide),
  ).rejects.toThrow();
  await expect(
    stranger.mutation(api.agentDb.deleteConversation, { conversationId: conv }),
  ).rejects.toThrow();
  await expect(
    t.mutation(internal.agentDb.claimApprovals, {
      ids: [id],
      userId: user,
      runId: run,
    }),
  ).rejects.toThrow();
  await expect(
    owner.mutation(api.agentDb.decideApproval, {
      ...decide,
      args: { from: "Delhi", to: "Chennai" },
    } as typeof decide),
  ).rejects.toThrow();
  await owner.mutation(api.agentDb.decideApproval, decide);
  expect((await t.run((ctx) => ctx.db.get(id)))?.args).toEqual({
    from: "Mumbai",
    to: "Pune",
  });
  await owner.mutation(api.agentDb.decideApproval, {
    approvalId: denied,
    decision: "denied",
  });
  const claimed = await t.mutation(internal.agentDb.claimApprovals, {
    ids: [denied],
    userId: user,
    runId: run,
  });
  expect(claimed[0].status).toBe("denied");
  const claim = () =>
    t.mutation(internal.agentDb.claimApprovals, {
      ids: [id],
      userId: user,
      runId: run,
    });
  expect(
    (await Promise.allSettled([claim(), claim()])).filter(
      (r) => r.status === "fulfilled",
    ),
  ).toHaveLength(1);
  await owner.mutation(api.agentDb.deleteConversation, {
    conversationId: conv,
  });
  expect(await t.run((ctx) => ctx.db.get(id))).toBe(null);
  expect(await t.run((ctx) => ctx.db.get(run))).toBe(null);
});
