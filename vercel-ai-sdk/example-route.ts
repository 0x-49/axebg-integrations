/**
 * Vercel AI SDK example: Next.js route handler.
 * Drop this file at app/api/remove-background/route.ts in a Next.js
 * app, with axebg-tool.ts and axebg-client.ts beside it (adjust the
 * import path). Keep AXEBG_API_KEY server-side only; never expose it
 * to the browser.
 *
 * npm install ai @ai-sdk/openai zod
 * POST { "prompt": "Remove the background from https://.../product.jpg" }
 */
import { openai } from "@ai-sdk/openai";
import { generateText, isStepCount } from "ai";
import { z } from "zod";

import { removeBackgroundTool } from "./axebg-tool.js";

const requestSchema = z.object({
  prompt: z.string().min(1).max(2000),
});

export async function POST(request: Request): Promise<Response> {
  const body = await request.json().catch(() => null);
  const parsed = requestSchema.safeParse(body);
  if (!parsed.success) {
    return Response.json({ error: "Expected { prompt: string }" }, { status: 400 });
  }

  const result = await generateText({
    model: openai(process.env.AI_MODEL ?? "gpt-4o-mini"),
    tools: { remove_background: removeBackgroundTool },
    stopWhen: isStepCount(5),
    prompt: parsed.data.prompt,
  });

  // Collect cutouts from tool results. In production, upload
  // result_b64 to your own storage and return that URL instead of
  // sending base64 to the browser.
  const cutouts: Array<{ width: number | null; height: number | null }> = [];
  for (const step of result.steps) {
    for (const toolResult of step.toolResults) {
      const output = toolResult.output as
        | { width?: number | null; height?: number | null }
        | undefined;
      if (output) {
        cutouts.push({ width: output.width ?? null, height: output.height ?? null });
      }
    }
  }

  return Response.json({ text: result.text, cutouts });
}
