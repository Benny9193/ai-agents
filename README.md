# ai-agents

A provider-agnostic, single-agent + tools starter. Two parallel implementations
(Python and TypeScript) share the same architecture: a small agent loop that
calls an LLM, lets it invoke tools, feeds results back, and repeats until the
model returns a final answer.

## Architecture

```
        +-------------+
 user ->|    Agent    |---- prompt + tool specs ---> Provider (Claude/OpenAI/...)
        |   (loop)    |<--- text | tool calls -------
        +-----+-------+
              | tool call
              v
        +-------------+
        |    Tool     |  (calculator, current_time, ... register your own)
        +-------------+
```

- **Provider** - thin adapter over an LLM API. Swap providers without touching agent logic.
- **Tool** - a name, JSON-schema parameters, and a function. Register and go.
- **Agent** - runs the call/observe/act loop with a max-iteration guard.

## Layout

```
python/        # Python implementation (3.10+)
typescript/    # TypeScript implementation (Node 18+)
docs/          # architecture & how-to-add-a-tool
```

## Quick start

**Python**
```bash
cd python
pip install -r requirements.txt
cp .env.example .env
python -m examples.basic
```

**TypeScript**
```bash
cd typescript
npm install
cp .env.example .env
npm run example
```

## Inspect a run offline

Run the same four scenarios in Python and TypeScript: a successful tool call,
invalid arguments, a tool failure, and an iteration-limit stop. The mock provider
uses scripted replies and requires no API key.

- Python: from `python/`, run `python -m examples.inspect_mock`.
- TypeScript: from `typescript/`, run `npm install`, then `npm run inspect:mock`.

Pass a fresh `RunInspector` to `agent.run(prompt, inspector=inspector)` in Python
or `agent.run(prompt, inspector)` in TypeScript. Each trace records model and
tool steps, timings, tool status, reported token counts, and the stop reason.
Traces contain metadata only. Prompts, arguments, results, answer text, and
exception messages stay out of the trace. Python exposes `inspector.to_json()`.
In TypeScript, use `JSON.stringify(inspector, null, 2)`.

Inject a `MockProvider` with a sequence of provider responses or exceptions to
script your own runs. Each new agent run starts at the first response. An
exhausted script raises an error with the step number.

## Adding a tool

See [docs/adding-a-tool.md](docs/adding-a-tool.md).

## Providers

Set `LLM_PROVIDER` to `anthropic` or `openai` in `.env`.

## License

MIT

