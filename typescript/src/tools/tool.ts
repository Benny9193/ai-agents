import type { ToolSpec } from "../providers/base.js";

export type ToolHandler = (args: Record<string, any>) => unknown | Promise<unknown>;

export class Tool {
  constructor(
    public name: string,
    public description: string,
    public parameters: Record<string, unknown>,
    public handler: ToolHandler,
  ) {}

  spec(): ToolSpec {
    return { name: this.name, description: this.description, parameters: this.parameters };
  }

  async run(args: Record<string, any>): Promise<string> {
    try {
      const result = await this.handler(args);
      return typeof result === "string" ? result : JSON.stringify(result);
    } catch (err) {
      return `Error running ${this.name}: ${(err as Error).message}`;
    }
  }
}
