import type { Provider } from "./base.js";

export * from "./base.js";

export async function getProvider(name?: string): Promise<Provider> {
  const choice = (name ?? process.env.LLM_PROVIDER ?? "anthropic").toLowerCase();
  if (choice === "anthropic") {
    const { AnthropicProvider } = await import("./anthropic.js");
    return new AnthropicProvider();
  }
  if (choice === "openai") {
    const { OpenAIProvider } = await import("./openai.js");
    return new OpenAIProvider();
  }
  throw new Error(`Unknown provider: ${choice} (use 'anthropic' or 'openai')`);
}
