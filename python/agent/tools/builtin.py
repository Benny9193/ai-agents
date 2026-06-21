"""Two small example tools. Replace or extend with your own."""
from __future__ import annotations

import ast
import operator

from ..tool import Tool

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
        ast.USub: operator.neg, ast.UAdd: operator.pos}


def _eval(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("only numbers allowed")
    if isinstance(node, ast.BinOp):
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp):
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("unsupported expression")


def calculate(expression: str) -> str:
    return str(_eval(ast.parse(expression, mode="eval").body))


calculator_tool = Tool(
    name="calculator",
    description="Evaluate a basic arithmetic expression, e.g. '2 * (3 + 4)'.",
    parameters={"type": "object",
                "properties": {"expression": {"type": "string",
                                              "description": "Arithmetic expression to evaluate."}},
                "required": ["expression"]},
    handler=calculate)


def current_time(timezone: str = "UTC") -> str:
    from datetime import datetime, timezone as tz
    return datetime.now(tz.utc).isoformat() + (f" ({timezone})" if timezone else "")


time_tool = Tool(
    name="current_time",
    description="Return the current UTC timestamp.",
    parameters={"type": "object",
                "properties": {"timezone": {"type": "string", "description": "Label only; output is UTC."}},
                "required": []},
    handler=current_time)

DEFAULT_TOOLS = [calculator_tool, time_tool]
