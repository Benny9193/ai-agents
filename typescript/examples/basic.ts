import "dotenv/config";
import { Agent, DEFAULT_TOOLS } from "../src/index.js";

async function main() {
  const agent = new Agent({
    tools: DEFAULT_TOOLS,
    onEvent: (e) => {
      if (e.type === "tool_call") console.log(`  -> calling ${e.name}(${JSON.stringify(e.args)})`);
      else if (e.type === "tool_result") console.log(`  -> ${e.name} = ${e.result}`);
    },
  });
  const prompt = "What is 1234 * 17, and what's the current time?";
  console.log(`User: ${prompt}\n`);
  console.log(`\nAgent: ${await agent.run(prompt)}`);
}

main().catch(console.error);
