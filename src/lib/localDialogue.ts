export type Dialogue = {
  topic?: "weather" | "cab";
  city?: string;
  date?: string;
  pickup?: string;
  destination?: string;
  pending?: boolean;
};
export type Turn = { intent: string; text: string; state: Dialogue };
const cities = [
  ["Mumbai", "mumbai", "मुंबई", "மும்பை"],
  ["Pune", "pune", "पुणे", "पुणे", "புனே"],
  ["Delhi", "delhi", "दिल्ली", "டெல்லி"],
  ["Chennai", "chennai", "चेन्नई", "சென்னை"],
];
export function respond(previous: Dialogue, input: string): Turn {
  const q = input.normalize("NFC").trim().toLowerCase();
  const found = cities
    .map(([name, ...aliases]) => ({
      name,
      index: Math.min(
        ...aliases.map((a) => q.indexOf(a)).filter((i) => i >= 0),
      ),
    }))
    .filter((c) => Number.isFinite(c.index))
    .sort((a, b) => a.index - b.index)
    .map((c) => c.name);
  const finish = (
    intent: string,
    text: string,
    state: Dialogue = {},
  ): Turn => ({ intent, text, state });
  if (/cancel|reject|don't|do not|नहीं|नको|रद्द|வேண்டாம்/.test(q))
    return finish("cancel", "Cancelled. No booking was made.");
  if (/^(approve|yes|स्वीकार|हो|ஆம்)$/.test(q)) {
    return previous.pending
      ? finish(
          "simulate",
          "Simulation approved for " +
            previous.pickup +
            " → " +
            previous.destination +
            ". No real cab was booked.",
        )
      : finish(
          "clarify",
          "There is no pending simulation to approve.",
          previous,
        );
  }
  if (
    /cab|taxi|कैब|कॅब|टैक्सी|டாக்ஸி/.test(q) ||
    previous.topic === "cab" ||
    previous.pickup ||
    previous.pending
  ) {
    const onlyDestination =
      !previous.pickup && /(?:^| )to /.test(q) && found.length === 1;
    const pickup = onlyDestination
      ? undefined
      : found.length > 1
        ? found[0]
        : previous.pickup || found[0];
    const destination = onlyDestination
      ? found[0]
      : previous.destination && !previous.pickup
        ? previous.destination
        : found.length > 1
          ? found[1]
          : previous.pickup && found.length
            ? found[0]
            : undefined;
    if (!pickup || !destination || pickup === destination)
      return finish(
        "clarify",
        pickup ? "Which destination?" : "Which pickup and destination?",
        { topic: "cab", pickup, destination },
      );
    return finish(
      "approval",
      "Simulate a cab from " +
        pickup +
        " to " +
        destination +
        "? Enter approve or reject.",
      { pickup, destination, pending: true },
    );
  }
  if (
    /weather|forecast|मौसम|हवामान|வானிலை/.test(q) ||
    (previous.topic === "weather" &&
      (found.length || /tomorrow|कल|उद्या|நாளை/.test(q)))
  ) {
    const city = found[0] || previous.city;
    if (!city || found.length > 1)
      return finish(
        "clarify",
        "Which city? Choose Mumbai, Pune, Delhi or Chennai.",
        { topic: "weather" },
      );
    const date = /tomorrow|कल|उद्या|நாளை/.test(q)
      ? "tomorrow"
      : previous.date || "today";
    return finish(
      "weather",
      "Weather fixture · " + city + " · " + date + " · 26 °C",
      { topic: "weather", city, date },
    );
  }
  return finish(
    "unsupported",
    "This offline assistant supports weather fixtures and cab simulations.",
  );
}
