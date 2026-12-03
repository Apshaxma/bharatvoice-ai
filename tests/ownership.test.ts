import { test, expect } from "bun:test";
import { convexTest } from "convex-test";
import schema from "../src/convex/schema";
import { api, internal } from "../src/convex/_generated/api";
const modules = {
  "./_generated/server.js": () => import("../src/convex/_generated/server"),
  "./agentDb.ts": () => import("../src/convex/agentDb"),
  "./audio.ts": () => import("../src/convex/audio"),
};
test("approval ownership, concurrent consumption and session erasure", async () => {
  const t = convexTest(schema, modules);
  const { user, other, conv, run, id } = await t.run(async (ctx) => {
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
    return { user, other, conv, run, id };
  });
  const owner = t.withIdentity({ subject: user + "|session" }),
    stranger = t.withIdentity({ subject: other + "|session" });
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
  await owner.mutation(api.agentDb.decideApproval, decide);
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
