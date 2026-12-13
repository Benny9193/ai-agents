import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { Agent, RunInspector, MockProvider, calculatorTool } from "../src/index.js";

const cases: {
  name: string;
  args: Record<string, unknown>;
  max_iterations: number;
  reason: string;
  answer: string;
  status: string;
}[] = JSON.parse(await readFile(new URL("../../examples/mock-scenarios.json", import.meta.url), "utf8"));

for (const scenario of cases) {
  const results: string[] = [];
  const provider = new MockProvider([
    { text: "", toolCalls: [{ id: "calc", name: "calculator", arguments: scenario.args }] },
    { text: scenario.answer, toolCalls: [] },
  ]);
  const agent = new Agent({
    tools: [calculatorTool],
    provider,
    maxIterations: scenario.max_iterations,
    onEvent: (event) => {
      if (event.type === "tool_result") results.push(event.result);
    },
  });
  const inspector = new RunInspector();
  const answer = await agent.run("Run the calculator example.", inspector);
  const events = inspector.toJSON();
  assert.equal(answer, scenario.answer);
  assert.deepEqual(events.at(-1), { event: "run_finished", reason: scenario.reason });
  assert.deepEqual(events.filter((event) => event.event === "tool_result").map((event) => event.status),
    [scenario.status]);
  if (scenario.name === "success") assert.deepEqual(results, ["20978"]);
  console.log(scenario.name, answer);
  console.log(JSON.stringify(inspector, null, 2));
}
