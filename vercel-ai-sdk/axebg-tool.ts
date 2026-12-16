/**
 * AxeBG background removal as a Vercel AI SDK tool.
 *
 * Install: npm install ai zod
 * Set AXEBG_API_KEY in the environment. Get a key at https://axebg.com/api
 *
 * AI SDK tool form: tool({ description, inputSchema, execute })
 * where inputSchema is a zod object. Note the key is inputSchema in
 * current AI SDK versions; older 4.x releases called it parameters.
 * Pass it as tools: { remove_background: removeBackgroundTool } to
 * generateText / streamText, with a step limit such as
 * stopWhen: isStepCount(5) (stepCountIs in AI SDK 5/6) so the model can use the tool result.
 */
import { tool } from "ai";
import { z } from "zod";

import { AxeBGClient } from "./axebg-client.js";

export const removeBackgroundInputSchema = z.object({
  image_url: z
    .string()
    .optional()
    .describe("Public http(s) URL of the source image."),
  image_file_b64: z
    .string()
    .optional()
    .describe("Base64 encoded source image."),
  size: z
    .enum(["preview", "small", "regular", "medium", "hd", "full", "4k", "auto", "50MP"])
    .default("preview")
    .describe("preview is 0.25MP; use full for full resolution."),
  format: z.enum(["png", "jpg", "webp", "auto"]).default("png"),
  bg_color: z
    .string()
    .optional()
    .describe("Hex colour such as FFFFFF for white. Omit for transparent."),
  type: z.enum(["auto", "person", "product", "car"]).default("auto"),
});

export function makeRemoveBackgroundTool(client: AxeBGClient = new AxeBGClient()) {
  return tool({
    description:
      "Remove the background from an image with AxeBG and return the cutout as result_b64. " +
      "Provide exactly one of image_url or image_file_b64. size defaults to preview (0.25MP); " +
      "use size full for full resolution. Set bg_color to FFFFFF for white, omit for transparent. " +
      "The result includes width, height and size. Save result_b64 promptly; do not treat " +
      "result_url as storage.",
    inputSchema: removeBackgroundInputSchema,
    execute: async (args) => client.removeBackground(args),
  });
}

export const removeBackgroundTool = makeRemoveBackgroundTool();
