/** Cloud audio uploads retired. Old clients fail closed. */
import { mutation } from "./_generated/server";
export const generateUploadUrl = mutation({
  args: {},
  handler: async (): Promise<string> => {
    throw new Error(
      "Audio uploads are disabled. Use the local speech workspace.",
    );
  },
});
