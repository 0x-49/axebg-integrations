import { tool } from "@opencode-ai/plugin"
import { readFile, writeFile } from "node:fs/promises"
import { basename, dirname, extname, join } from "node:path"

// Custom tool alternative to the MCP server. It calls the AxeBG REST API
// directly, so it can read a local file path without base64 in the prompt.
// Place this file at .opencode/tools/axebg.ts in your project, or at
// ~/.config/opencode/tools/axebg.ts for every project. The filename becomes
// the tool name, so this creates an `axebg` tool.
export default tool({
  description:
    "Remove the background from a local image file with AxeBG and save the transparent cutout next to it. Returns the output path.",
  args: {
    image_path: tool.schema
      .string()
      .describe("Path to the source image, for example photo.jpg"),
    output_path: tool.schema
      .string()
      .optional()
      .describe("Where to save the cutout. Defaults to <name>-cutout.png beside the source."),
    size: tool.schema
      .enum(["preview", "small", "regular", "medium", "hd", "full", "4k", "auto", "50MP"])
      .optional()
      .describe("Output size class. Defaults to preview."),
    bg_color: tool.schema
      .string()
      .optional()
      .describe("Optional solid background colour as hex, for example FFFFFF. Omit for transparent."),
  },
  async execute(args, context) {
    const apiKey = process.env.AXEBG_API_KEY
    if (!apiKey) {
      return "AXEBG_API_KEY is not set. Create a key at https://axebg.com/api and export AXEBG_API_KEY, then restart OpenCode."
    }
    const source = join(context.worktree, args.image_path)
    const image = await readFile(source)
    const response = await fetch("https://axebg.com/v1/removebg", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Api-Key": apiKey,
      },
      body: JSON.stringify({
        image_file_b64: image.toString("base64"),
        size: args.size ?? "preview",
        format: "png",
        ...(args.bg_color ? { bg_color: args.bg_color } : {}),
      }),
    })
    if (!response.ok) {
      return `AxeBG request failed with HTTP ${response.status}: ${await response.text()}`
    }
    const cutout = Buffer.from(await response.arrayBuffer())
    const output =
      args.output_path ??
      join(dirname(source), `${basename(source, extname(source))}-cutout.png`)
    await writeFile(join(context.worktree, output), cutout)
    return `Background removed. Cutout saved to ${output}`
  },
})
