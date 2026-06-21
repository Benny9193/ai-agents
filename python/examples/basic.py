"""Minimal end-to-end run. Requires an API key in .env (see .env.example)."""
from dotenv import load_dotenv
load_dotenv()

from agent import Agent
from agent.tools import DEFAULT_TOOLS


def log(event, data):
    if event == "tool_call":
        print(f"  -> calling {data['name']}({data['args']})")
    elif event == "tool_result":
        print(f"  -> {data['name']} = {data['result']}")


def main() -> None:
    agent = Agent(tools=DEFAULT_TOOLS, on_event=log)
    prompt = "What is 1234 * 17, and what's the current time?"
    print(f"User: {prompt}\n")
    print(f"\nAgent: {agent.run(prompt)}")


if __name__ == "__main__":
    main()
