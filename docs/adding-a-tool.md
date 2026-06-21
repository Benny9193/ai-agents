# Adding a tool

A tool is a name, a JSON-Schema for its parameters, and a function. Define it,
register it, done - the agent advertises it to the model automatically.

## Python
```python
from agent import Agent, Tool
from agent.tools import DEFAULT_TOOLS

def get_weather(city: str) -> str:
    return f"It's 72F and sunny in {city}."

weather_tool = Tool(
    name="get_weather",
    description="Get the current weather for a city.",
    parameters={
        "type": "object",
        "properties": {"city": {"type": "string", "description": "City name."}},
        "required": ["city"],
    },
    handler=get_weather,
)

agent = Agent(tools=[*DEFAULT_TOOLS, weather_tool])
print(agent.run("What's the weather in Tallahassee?"))
```
Or register after construction: `agent.register(weather_tool)`.

## TypeScript
```ts
import { Agent, Tool, DEFAULT_TOOLS } from "../src/index.js";

const weatherTool = new Tool(
  "get_weather",
  "Get the current weather for a city.",
  {
    type: "object",
    properties: { city: { type: "string", description: "City name." } },
    required: ["city"],
  },
  async ({ city }) => `It's 72F and sunny in ${city}.`,
);

const agent = new Agent({ tools: [...DEFAULT_TOOLS, weatherTool] });
console.log(await agent.run("What's the weather in Tallahassee?"));
```

## Guidelines
- **Description matters.** The model decides whether to call your tool from its name and description.
- **Schema is the contract.** List `required` fields; give each property a clear `description`.
- **Return a string** (or JSON-serializable value - it'll be stringified). Keep results concise.
- **Handlers can be async** (TS) and may hit APIs, databases, etc.
- **Errors are safe.** Thrown errors become a text result the model can read and react to.
