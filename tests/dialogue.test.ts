import { test, expect } from "bun:test";
import { readFileSync } from "node:fs";
import { respond, type Dialogue } from "../src/lib/localDialogue";
const cases = readFileSync(
  new URL("../docs/dialogues.tsv", import.meta.url),
  "utf8",
)
  .trim()
  .split("\n");
for (const line of cases) {
  const [script, intent, grounding] = line.split("\t");
  test(script, () => {
    let state: Dialogue = {};
    const turns = script.split(" > ").map((input) => {
      const turn = respond(state, input);
      state = turn.state;
      return turn;
    });
    expect(turns.at(-1)?.intent).toBe(intent);
    expect(turns.at(-1)?.text).toContain(grounding);
  });
}
