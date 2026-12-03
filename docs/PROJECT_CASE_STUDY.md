# Project case study

The inherited application demonstrated browser speech and Convex orchestration, but its fallback could turn an arbitrary recording into a canned sentence. That made successful-looking tool calls a poor measure of speech quality. The upgrade removes that path and requires users to review actual local recognition output before sending a turn.

One checkpoint and two decoder settings kept the experiment small enough for a laptop CPU. Scoring all inputs, including energy-gate rejections, exposed much weaker accuracy than happy-path demos implied. On Tamil, repeated words contributed hundreds of insertions. Language IDs and conversation fixture success did not predict transcript accuracy.

The deployment change addresses a separate operational risk. Verification has no deployment credential and the manually dispatched workflow checks for approval rules. A local Convex simulator made ownership and duplicate-consumption checks possible without cloud access. The result is an inspectable engineering prototype with measured failure modes.

The [independent audit](INDEPENDENT_AUDIT.md) documents the held-out manifest, waveform diagnosis and decoder model comparison. The original 80 recordings were used for model selection.

The final reserved run and its limits are summarized in [final validation](FINAL_VALIDATION.md).
