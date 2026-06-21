import { Tool } from "./tool.js";

function calculate(args: Record<string, any>): string {
  const expression: string = args.expression;
  const tokens = expression.match(/\d+\.?\d*|[()+\-*/%]/g) ?? [];
  let pos = 0;
  const peek = () => tokens[pos];
  const next = () => tokens[pos++];

  function parseExpr(): number {
    let v = parseTerm();
    while (peek() === "+" || peek() === "-") {
      const op = next();
      const r = parseTerm();
      v = op === "+" ? v + r : v - r;
    }
    return v;
  }
  function parseTerm(): number {
    let v = parseFactor();
    while (peek() === "*" || peek() === "/" || peek() === "%") {
      const op = next();
      const r = parseFactor();
      v = op === "*" ? v * r : op === "/" ? v / r : v % r;
    }
    return v;
  }
  function parseFactor(): number {
    if (peek() === "(") {
      next();
      const v = parseExpr();
      if (next() !== ")") throw new Error("missing )");
      return v;
    }
    if (peek() === "-") {
      next();
      return -parseFactor();
    }
    const t = next();
    if (t === undefined || isNaN(Number(t))) throw new Error("unexpected token");
    return Number(t);
  }

  const result = parseExpr();
  if (pos !== tokens.length) throw new Error("trailing tokens");
  return String(result);
}

export const calculatorTool = new Tool(
  "calculator",
  "Evaluate a basic arithmetic expression, e.g. '2 * (3 + 4)'.",
  {
    type: "object",
    properties: { expression: { type: "string", description: "Arithmetic expression to evaluate." } },
    required: ["expression"],
  },
  calculate,
);

export const timeTool = new Tool(
  "current_time",
  "Return the current UTC timestamp.",
  {
    type: "object",
    properties: { timezone: { type: "string", description: "Label only; output is UTC." } },
    required: [],
  },
  () => new Date().toISOString(),
);

export const DEFAULT_TOOLS = [calculatorTool, timeTool];
