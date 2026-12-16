/**
 * LangChain.js example.
 *
 * npm install @langchain/core @langchain/openai zod
 * export AXEBG_API_KEY=your_key_here
 * export OPENAI_API_KEY=your_key_here   // only for the agent part
 * npx tsx example.ts https://example.com/product.jpg
 */
import { writeFile } from "node:fs/promises";

import { removeBackgroundTool } from "./axebg-tool.js";

async function directCall(imageUrl: string): Promise<void> {
  const json = await removeBackgroundTool.invoke({
    image_url: imageUrl,
    size: "full",
  });
  const result = JSON.parse(json as string) as {
    result_b64: string;
    width: number | null;
    height: number | null;
  };
  await writeFile("cutout.png", Buffer.from(result.result_b64, "base64"));
  console.log(`Saved cutout.png (${result.width}x${result.height})`);
}

async function agentCall(imageUrl: string): Promise<void> {
  // Any chat model with tool calling works; swap the provider freely.
  const { ChatOpenAI } = await import("@langchain/openai");
  const model = new ChatOpenAI({ model: process.env.AI_MODEL ?? "gpt-4o-mini" });
  const modelWithTools = model.bindTools([removeBackgroundTool]);
  const response = await modelWithTools.invoke(
    `Remove the background from ${imageUrl} at full size and tell me the dimensions.`,
  );
  console.log(response.tool_calls);
  // In a full agent loop (for example LangGraph) the framework
  // executes the tool call and feeds the result back to the model.
}

const url = process.argv[2] ?? "https://example.com/product.jpg";
await directCall(url);
// await agentCall(url);
