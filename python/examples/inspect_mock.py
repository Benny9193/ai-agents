"""Run the shared offline scenarios and print each trace."""
import json
from pathlib import Path

from agent import Agent, RunInspector
from agent.providers import MockProvider, ProviderResponse, ToolCall
from agent.tools import calculator_tool


def main() -> None:
    fixtures = Path(__file__).resolve().parents[2] / "examples" / "mock-scenarios.json"
    for case in json.loads(fixtures.read_text(encoding="utf-8")):
        # Capture what the tool actually returned before the mock's canned final turn.
        results = []

        def collect(event, data):
            if event == "tool_result":
                results.append(data["result"])

        provider = MockProvider([
            ProviderResponse(tool_calls=[ToolCall("calc", "calculator", case["args"])]),
            ProviderResponse(text=case["answer"]),
        ])
        agent = Agent(tools=[calculator_tool], provider=provider, on_event=collect,
                      max_iterations=case["max_iterations"])
        inspector = RunInspector()
        answer = agent.run("Run the calculator example.", inspector=inspector)
        events = json.loads(inspector.to_json())
        assert answer == case["answer"]
        assert events[-1] == {"event": "run_finished", "reason": case["reason"]}
        assert [event["status"] for event in events if event["event"] == "tool_result"] == [case["status"]]
        if case["name"] == "success":
            assert results == ["20978"]
        print(case["name"], answer)
        print(inspector.to_json())


if __name__ == "__main__":
    main()
