/** Collect an ordered, metadata-only trace for one agent run. */
export class RunInspector {
  private events: Record<string, unknown>[] = [];

  reset(): void {
    this.events = [];
  }

  record(event: string, metadata: Record<string, unknown>): void {
    this.events.push({ event, ...metadata });
  }

  toJSON(): Record<string, unknown>[] {
    return structuredClone(this.events);
  }
}
