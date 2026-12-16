// Test-only module loader. Mocks the "ai" and "zod" packages
// (labelled mock) so the tool can be tested without installing them,
// and maps "./axebg-client.js" to the TypeScript source, which Node
// loads with its built-in type stripping.
// Run: node --experimental-loader ./mock-loader.mjs test_axebg_tool.mjs

const AI_MOCK = `
export function tool(config) { return config; }
export async function generateText() { return { text: "mocked model reply", steps: [] }; }
export function isStepCount(n) { return { stepCount: n }; }
export const stepCountIs = isStepCount;
`;

const ZOD_MOCK = `
function chain(kind, values) {
  const self = {
    kind,
    values,
    describe() { return self; },
    optional() { return self; },
    default() { return self; },
    min() { return self; },
    max() { return self; },
  };
  return self;
}
export const z = {
  object: (shape) => ({ kind: "object", shape, safeParse: (v) => ({ success: true, data: v }) }),
  string: () => chain("string"),
  enum: (values) => chain("enum", values),
};
`;

const OPENAI_MOCK = `
export function openai(model) { return { model }; }
`;

function dataUrl(source) {
  return "data:text/javascript," + encodeURIComponent(source);
}

export async function resolve(specifier, context, nextResolve) {
  if (specifier === "ai") {
    return { url: dataUrl(AI_MOCK), shortCircuit: true };
  }
  if (specifier === "zod") {
    return { url: dataUrl(ZOD_MOCK), shortCircuit: true };
  }
  if (specifier === "@ai-sdk/openai") {
    return { url: dataUrl(OPENAI_MOCK), shortCircuit: true };
  }
  if (specifier.endsWith("axebg-client.js") && context.parentURL) {
    const url = new URL("./axebg-client.ts", context.parentURL).href;
    return { url, shortCircuit: true };
  }
  if (specifier.endsWith("axebg-tool.js") && context.parentURL) {
    const url = new URL("./axebg-tool.ts", context.parentURL).href;
    return { url, shortCircuit: true };
  }
  return nextResolve(specifier, context);
}
