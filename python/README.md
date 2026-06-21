# ai-agents - Python

Single-agent + tools loop, provider-agnostic (Anthropic or OpenAI).

## Setup
```bash
pip install -r requirements.txt
cp .env.example .env
```

## Run
```bash
python -m examples.basic
```

## Use in code
```python
from agent import Agent
from agent.tools import DEFAULT_TOOLS

agent = Agent(tools=DEFAULT_TOOLS)
print(agent.run("What is 19 * 23?"))
```

Adding a tool: see ../docs/adding-a-tool.md
