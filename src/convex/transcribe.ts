import { action } from "./_generated/server";
import { v } from "convex/values";

/** Retired compatibility endpoint. Never reads caller-supplied storage IDs. */
export const transcribeAudio = action({
  args: {
    storageId: v.id("_storage"),
    mimeType: v.string(),
    languageCode: v.optional(v.string()),
    mode: v.optional(v.string()),
    audioDurationMs: v.optional(v.number()),
    recordedAt: v.optional(v.number()),
  },
  handler: async () => {
    throw new Error(
      "Cloud recording transcription is disabled. Open the local workspace.",
    );
  },
});
export const getRuntimeInfo = action({
  args: {},
  handler: async () => ({
    mode: "disabled",
    provider: "none",
    model: "none",
    languages: [],
    modes: [],
  }),
});
