# Audio privacy

Offline typed turns and local transcripts live in tab memory until clear or reload. The default workspace has no cloud SDK, hosted font or automatic telemetry. Local inference sends bytes only after a user selects a file or stops a recording. The loopback worker decodes in memory; audio and transcripts are absent from service access logs. Cancelling a fetch discards late results in the UI. A worker already executing can continue until completion or the 75-second limit.

The optional hosted workspace uses Convex to retain conversation text and tool metadata. Browser SpeechRecognition may use a browser vendor service. Browser TTS voices may use online services in the hosted workspace; the local selector filters on the browser's localService flag. This is a browser-reported capability. No physical voice recordings were collected. Microphone permissions require a secure context, including loopback.

The cloud upload and transcription compatibility endpoints reject requests before touching storage. Existing deployed objects and records were not inspected or erased. Hosted deletion cascades through messages, runs and approvals associated with a conversation. Operator policies still need to cover historical orphaned objects, backups and legacy records. Optional monitoring emits coarse exception categories; the local entry does not mount platform instrumentation.

The independent audit supersedes earlier dependency counts. See [dependency findings](DEPENDENCY_SECURITY.md). Hosted publication remains blocked. The local browser discards pending recognition when leaving the Assistant. A running worker can still finish under its deadline.

The release validation also keeps the optional browser-recognition transcript in an editable draft until explicit submission. [Final validation](FINAL_VALIDATION.md)
