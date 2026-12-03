import { readFileSync } from "node:fs";
import { respond } from "../src/lib/localDialogue";

for (const line of readFileSync(process.argv[2], "utf8").trim().split("\n")) {
  const row = JSON.parse(line);
  const result = [row.reference, row.text].map((text) => {
    const turn = respond({}, text);
    const entity = turn.state.city ?? turn.state.destination ?? "";
    return {
      intent: turn.intent,
      entity,
      response: turn.text,
      correctIntent: turn.intent === row.intent,
      correctEntity: entity === row.entity,
      sensitiveExecuted: turn.intent === "simulate",
    };
  });
  console.log(
    JSON.stringify({ id: row.id, reference: result[0], asr: result[1] }),
  );
}
