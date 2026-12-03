"use node";
import { action } from "./_generated/server";
import { getAuthUserId } from "@convex-dev/auth/server";

/** Authenticated configuration check. Never calls a model or reports a credential. */
export const healthCheck = action({
  args: {},
  handler: async (ctx) => {
    if (!(await getAuthUserId(ctx))) throw new Error("Authentication required");
    const demo = ["true", "1", "yes"].includes(
      (process.env.MOCK_MODE || "").toLowerCase(),
    );
    const ready =
      demo ||
      Boolean(process.env.LLM_API_KEY || process.env.VLY_INTEGRATION_KEY);
    const status = ready ? ("PASS" as const) : ("FAIL" as const);
    return {
      overall: status,
      checks: [
        {
          name: "Dialogue configuration",
          status,
          detail: demo
            ? "Explicit demonstration mode"
            : ready
              ? "Hosted provider configured"
              : "Hosted credentials missing",
        },
      ],
      timestamp: new Date().toISOString(),
    };
  },
});
