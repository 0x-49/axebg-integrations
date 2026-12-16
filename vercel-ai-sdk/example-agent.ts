/**
 * Vercel AI SDK agent example (plain Node script).
 *
 * npm install ai @ai-sdk/openai zod
 * export AXEBG_API_KEY=your_key_here
 * export OPENAI_API_KEY=your_key_here
 * npx tsx example-agent.ts https://example.com/product.jpg
 *
 * Note: the step limit helper is isStepCount in current AI SDK
 * versions and stepCountIs in AI SDK 5/6. Without a step limit,
 * generateText stops after one step and never feeds the tool
 * result back to the model.
 */
import { writeFile } from "node:fs/promises";

import { openai } from "@ai-sdk/openai";
import { generateText, isStepCount } from "ai";

import { removeBackgroundTool } from "./axebg-tool.js";

const imageUrl = process.argv[2] ?? "https://example.com/product.jpg";

const result = await generateText({
  model: openai(process.env.AI_MODEL ?? "gpt-4o-mini"),
  tools: { remove_background: removeBackgroundTool },
  stopWhen: isStepCount(5),
  prompt:
    `Remove the background from ${imageUrl} at full size ` +
    "and tell me the dimensions of the cutout.",
});

console.log(result.text);

// Save the cutout from the tool result, if the model called the tool.
for (const step of result.steps) {
  for (const toolResult of step.toolResults) {
    const output = toolResult.output as { result_b64?: string } | undefined;
    if (output?.result_b64) {
      await writeFile("cutout.png", Buffer.from(output.result_b64, "base64"));
      console.log("Saved cutout.png");
    }
  }
}
