# Security review

The local speech API binds only to 127.0.0.1:8765, validates Host and exact browser Origin and accepts no caller-controlled model paths. Port 5173 on loopback is trusted; keep the local frontend and machine under one user's control. Host and Origin checks constrain browsers, not other native processes running on the computer. One inference slot, bounded input, a 10-second decode deadline and a 75-second subprocess deadline limit work. FFmpeg receives fixed arguments, stdin bytes and a pipe-only protocol list. A request can still consume a connection thread before inference admission. No public-service capacity claim.

Hosted agent and manual judge use Convex Auth user IDs. Public audio endpoints are disabled. Approval decisions happen under owner checks; an internal transaction claims each approved or denied record for its run at most once, within 15 minutes of creation. The owner, run and arguments come from persisted state. Legacy approvals without a run binding cannot be resumed. Simulated execution has no external transport side effects.

In-memory Convex tests exercise unauthenticated and foreign decisions, foreign deletion, duplicate concurrent claims and record deletion. Production isolation, rate limiting, large-session deletion limits, identity migration and recovery after claim remain release gates. Local dialogue is a single-user UI simulation with no authentication or persistence. Protected deployment requires a manual dispatch on main, a production environment with required reviewers and self-review disabled, plus a new environment-scoped secret. Repository settings and cloud credentials were outside this cycle.

The independent audit supersedes earlier dependency counts. See [dependency findings](DEPENDENCY_SECURITY.md). Hosted publication remains blocked. The local browser discards pending recognition when leaving the Assistant. A running worker can still finish under its deadline.

The release branch disables hosted deployment and verifies loopback preflight, body size, duration and busy-slot rejection in local tests. The previous hosted deployment instructions are historical. [Final validation](FINAL_VALIDATION.md)
