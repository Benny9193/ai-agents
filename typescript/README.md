# ai-agents - TypeScript

Single-agent + tools loop, provider-agnostic (Anthropic or OpenAI). Node 18+, ESM.

## Setup
```bash
npm install
cp .env.example .env
```

## Run
```bash
npm run example
npm run typecheck
npm run build
```

## Use in code
```ts
import { Agent, DEFAULT_TOOLS } from "../src/index.js";

const agent = new Agent({ tools: DEFAULT_TOOLS });
console.log(await agent.run("What is 19 * 23?"));
```

Adding a tool: see ../docs/adding-a-tool.md
