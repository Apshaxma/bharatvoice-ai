# Architecture

The default React entry loads a local speech workspace. A separate lazy entry preserves the authenticated Convex dashboard. Vite eliminates the hosted application from the default production bundle. This keeps the offline demonstration usable without login, a Convex deployment, an API key or a microphone.

```mermaid
flowchart LR
  Mic --> Recorder[MediaRecorder + live waveform]
  File --> Review
  Recorder --> Review[Loopback POST]
  Review --> Decode[Bounded FFmpeg decode to mono 16 kHz]
  Decode --> ASR[Whisper tiny INT8]
  ASR --> Editor[Editable final transcript]
  Keyboard --> Editor
  Editor --> Dialogue[Deterministic dialogue state]
  Dialogue --> Weather[Labelled fixture]
  Dialogue --> Approval[Confirm simulated route]
  Dialogue --> Display[Visible response]
  Display --> Voice[Optional matching local browser voice]
```

```mermaid
stateDiagram-v2
  Idle --> Requesting: Record
  Requesting --> Listening: permission granted
  Listening --> Processing: stop or time limit
  Processing --> Idle: transcript available
  Idle --> Clarification: missing route
  Clarification --> Approval: route supplied
  Approval --> Idle: approve or reject
  Idle --> Speaking: read aloud
  Speaking --> Idle: ended or stopped
  Processing --> Cancelled: discard turn
  Listening --> Cancelled: stop tracks
  Processing --> Error: service or decode failure
  Error --> Idle: retry or type
```

The local dialogue state lives in the browser tab. Hosted approval decisions and claims run in Convex mutations. The claim verifies owner, run, decision, expiry and prior use before simulation. A crash after claim can leave a decided approval without a completion record. It cannot execute that claim a second time.
