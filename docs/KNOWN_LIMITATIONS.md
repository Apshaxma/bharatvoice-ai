# Known limitations

- Tiny multilingual Whisper frequently emits the wrong script, misses names and repeats tokens. Tamil had particularly large insertion counts. The selected model is suitable for demonstrating measurement and transcript review.
- The convenience sample contains read speech. Prompt IDs do not identify speakers. Human code-switching, accents, telephony and natural microphone noise remain unbenchmarked.
- The RMS floor rejected nine English recordings. Failures count in the reported quality metrics. The four-clip noise diagnostic is too small for a robustness claim.
- The browser captures complete utterances. Manual interruption, keyboard fallback and editable text are available. No acoustic barge-in test, calibrated confidence or independently measured first audible response.
- The local parser covers a small city and phrase vocabulary. Published dialogue cases are authored regression fixtures. Their pass rate does not establish open-domain or native-speaker performance.
- Local server cancellation discards a response; a running worker can finish under its timeout. Cold loading per interactive request costs time. A browser-origin check cannot authenticate other processes on the same machine.
- Hosted weather, hosted LLM responses, protected-environment configuration, real transport, native audio-device compatibility and hosted CI were not verified live. Cloud quotas and recovery from a crash between claim and completion remain open.
- Existing artwork and repository source lack a verified redistribution grant. Public availability alone does not establish publication rights. No project software license was assigned.

The independent audit supersedes earlier dependency counts. See [dependency findings](DEPENDENCY_SECURITY.md). Hosted publication remains blocked. The local browser discards pending recognition when leaving the Assistant. A running worker can still finish under its deadline.

The final npm scan and held-out results are recorded in [final validation](FINAL_VALIDATION.md). The inherited rights confirmation is in [publication rights](PUBLICATION_RIGHTS.md).
