/**
 * AxeBG background removal as a LangChain.js tool.
 *
 * Install: npm install @langchain/core zod
 * Set AXEBG_API_KEY in the environment. Get a key at https://axebg.com/api
 *
 * LangChain.js tool form: tool(fn, { name, description, schema })
 * where schema is a zod object. Bind it with model.bindTools([...])
 * or pass it to an agent.
 */
import { tool } from "@langchain/core/tools";
import { z } from "zod";

import { AxeBGClient } from "./axebg-client.js";

export const removeBackgroundSchema = z.object({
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

export type RemoveBackgroundArgs = z.infer<typeof removeBackgroundSchema>;

export function makeRemoveBackgroundTool(client: AxeBGClient = new AxeBGClient()) {
  return tool(
    async (args: RemoveBackgroundArgs) => {
      const result = await client.removeBackground(args);
      // Tools return text to the model. Return metadata plus the
      // base64 cutout as JSON; save result_b64 to disk in your app
      // if the agent only needs a path or URL back.
      return JSON.stringify(result);
    },
    {
      name: "remove_background",
      description:
        "Remove the background from an image with AxeBG and return the cutout as result_b64 JSON. " +
        "Provide exactly one of image_url or image_file_b64. size defaults to preview (0.25MP); " +
        "use size full for full resolution. Set bg_color to FFFFFF for white, omit for transparent.",
      schema: removeBackgroundSchema,
    },
  );
}

export const removeBackgroundTool = makeRemoveBackgroundTool();
