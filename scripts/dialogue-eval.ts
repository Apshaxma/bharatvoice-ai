import { readFileSync } from "node:fs";
import { performance } from "node:perf_hooks";
import { respond, type Dialogue } from "../src/lib/localDialogue";
const rows = readFileSync(
  new URL("../docs/dialogue-final.tsv", import.meta.url),
  "utf8",
)
  .trim()
  .split("\n");
for (const line of rows) {
  const [dialogue, intent, grounding] = line.split("\t");
  let state: Dialogue = {};
  const start = performance.now();
  const turns = dialogue.split(" > ").map((input) => {
    const t = respond(state, input);
    state = t.state;
    return t;
  });
  const last = turns[turns.length - 1];
  console.log(
    JSON.stringify({
      dialogue,
      intent,
      grounding,
      actual: last.intent,
      response: last.text,
      intent_ok: last.intent === intent,
      grounding_ok: last.text.includes(grounding),
      elapsed_ms: performance.now() - start,
    }),
  );
}
