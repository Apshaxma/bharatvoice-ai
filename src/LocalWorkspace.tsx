import { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { Mic, Square, AudioLines } from "lucide-react";
import { startRecordingSession, type RecordingSession } from "./lib/voice";
import { respond, type Dialogue } from "./lib/localDialogue";
import { localize } from "./lib/responseLanguage";
import { Waveform } from "./Waveform";
import { Playback } from "./Playback";
import results from "./speechResults.json";
import "./local.css";

type State =
  | "Idle"
  | "Requesting microphone"
  | "Listening"
  | "Processing"
  | "Awaiting approval"
  | "Awaiting clarification"
  | "Cancelled"
  | "Error"
  | "Speaking";
function Workspace() {
  const [state, status] = useState<State>("Idle"),
    [mode, setMode] = useState("Offline dialogue");
  const [replyLanguage, setReplyLanguage] = useState("en"),
    [lastLanguage, setLastLanguage] = useState("en");
  const [hint, setHint] = useState("auto"),
    [input, setInput] = useState(""),
    [note, setNote] = useState("");
  const [history, log] = useState<string[]>([]),
    [tab, setTab] = useState("Assistant");
  const context = useRef<Dialogue>({}),
    generation = useRef(0),
    recorder = useRef<RecordingSession | null>(null);
  const [liveStream, setLiveStream] = useState<MediaStream | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined),
    controller = useRef<AbortController | null>(null);
  function cleanup() {
    window.speechSynthesis?.cancel();
    generation.current++;
    clearTimeout(timer.current);
    recorder.current?.cancel();
    recorder.current = null;
    controller.current?.abort();
    controller.current = null;
  }
  useEffect(() => cleanup, []);
  function cancel() {
    cleanup();
    status("Cancelled");
    setNote("");
  }
  function send() {
    if (!input.trim()) return;
    submit(input, false);
  }
  function submit(message: string, confirmed: boolean) {
    const turn = respond(context.current, message);
    if (turn.intent === "simulate" && !confirmed) {
      setNote("Review the route and use Confirm simulation.");
      return;
    }
    context.current = turn.state;
    setLastLanguage(replyLanguage);
    log((old) => [...old, message, localize(turn, replyLanguage)]);
    setInput("");
    setNote("");
    status(
      turn.intent === "approval"
        ? "Awaiting approval"
        : turn.intent === "clarify"
          ? "Awaiting clarification"
          : "Idle",
    );
  }
  async function transcribe(blob: Blob, id: number) {
    setNote("");
    status("Processing");
    const start = performance.now();
    const request = new AbortController();
    controller.current = request;
    try {
      const r = await fetch("http://127.0.0.1:8765/transcribe", {
        method: "POST",
        headers: {
          "Content-Type": blob.type === "audio/x-wav" ? "audio/wav" : blob.type,
          "X-Language": hint,
        },
        body: blob,
        signal: request.signal,
      });
      const data = await r.json();
      if (id !== generation.current) return;
      if (!r.ok || !data.text)
        throw Error(data.error || "No speech recognized.");
      setInput(data.text);
      setNote(
        "Transcript ready for review · " +
          (data.detected ? "Detected " + data.detected : "Hint " + hint) +
          " · " +
          data.duration_s.toFixed(2) +
          " s audio · " +
          data.inference_s.toFixed(2) +
          " s inference · " +
          ((performance.now() - start) / 1000).toFixed(2) +
          " s after capture",
      );
      status("Idle");
    } catch (e) {
      if (id === generation.current) {
        status("Error");
        setNote(
          e instanceof TypeError
            ? "Start the loopback speech service or enter text."
            : String(e),
        );
      }
    }
  }
  async function capture() {
    const id = generation.current;
    try {
      if (recorder.current) {
        clearTimeout(timer.current);
        const session = recorder.current;
        recorder.current = null;
        status("Processing");
        const { blob } = await session.stop();
        if (id === generation.current) await transcribe(blob, id);
        return;
      }
      window.speechSynthesis?.cancel();
      setNote("");
      status("Requesting microphone");
      const session = await startRecordingSession();
      if (id !== generation.current) {
        session.cancel();
        return;
      }
      recorder.current = session;
      setLiveStream(session.stream);
      status("Listening");
      timer.current = setTimeout(() => void capture(), 59000);
    } catch (e) {
      if (id === generation.current) {
        status("Error");
        setNote(String(e));
      }
    }
  }
  const busy = ["Listening", "Processing", "Requesting microphone"].includes(
    state,
  );
  return (
    <main>
      <header>
        <img src="/logo.svg" alt="" />
        <strong>BharatVoice AI</strong>
        <span>Speech workspace</span>
      </header>
      <nav aria-label="Workspace">
        {["Assistant", "History", "Evaluation"].map((t) => (
          <button
            key={t}
            aria-current={tab === t ? "page" : undefined}
            onClick={() => {
              if (t !== tab && busy) cancel();
              setTab(t);
            }}
          >
            {t}
          </button>
        ))}
      </nav>
      {tab === "Assistant" ? (
        <>
          <h1>Voice assistant</h1>
          <section>
            <div className="settings">
              <label>
                Execution mode
                <select
                  value={mode}
                  onChange={(e) => {
                    cancel();
                    setMode(e.target.value);
                    status("Idle");
                  }}
                >
                  <option>Offline dialogue</option>
                  <option>Local Whisper</option>
                </select>
              </label>
              <label>
                Response language
                <select
                  value={replyLanguage}
                  onChange={(e) => setReplyLanguage(e.target.value)}
                >
                  {Object.entries({
                    en: "English",
                    hi: "हिन्दी",
                    mr: "मराठी",
                    ta: "தமிழ்",
                  }).map(([k, v]) => (
                    <option key={k} value={k}>
                      {v}
                    </option>
                  ))}
                </select>
              </label>
              {mode === "Local Whisper" && (
                <label>
                  Recognition language
                  <select
                    disabled={busy}
                    value={hint}
                    onChange={(e) => setHint(e.target.value)}
                  >
                    {Object.entries({
                      auto: "Automatic detection",
                      en: "English",
                      hi: "Hindi",
                      mr: "Marathi",
                      ta: "Tamil",
                    }).map(([k, v]) => (
                      <option value={k} key={k}>
                        {v}
                      </option>
                    ))}
                  </select>
                  <small>Choose the spoken language when you know it.</small>
                </label>
              )}
            </div>
            <h2>
              <AudioLines />{" "}
              {mode === "Local Whisper"
                ? "Local speech recognition"
                : "Offline conversation"}
            </h2>
            <p>
              {mode === "Local Whisper"
                ? "Completed recordings go to Faster Whisper tiny on this computer. Review the transcript before sending."
                : "Type a weather question or a cab request. Weather and booking results are simulated."}
            </p>
            {mode === "Local Whisper" && (
              <div className="controls">
                <button
                  disabled={busy && state !== "Listening"}
                  onClick={() => void capture()}
                >
                  {state === "Listening" ? <Square /> : <Mic />}
                  {state === "Listening" ? "Stop recording" : "Record audio"}
                </button>
                <label>
                  Open audio file
                  <input
                    disabled={busy}
                    type="file"
                    accept=".wav,.webm,.ogg"
                    onChange={(e) => {
                      const f = e.target.files?.[0];
                      if (f) void transcribe(f, ++generation.current);
                      e.target.value = "";
                    }}
                  />
                </label>
                {busy && <button onClick={cancel}>Cancel</button>}
              </div>
            )}
            {state === "Listening" && liveStream && (
              <Waveform stream={liveStream} />
            )}
            <label>
              Your message
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="What is the weather in Mumbai?"
              />
            </label>
            <button
              className="primary"
              disabled={busy || !input.trim()}
              onClick={send}
            >
              Send message
            </button>
            {!busy && input.trim() && (
              <button type="button" onClick={() => { setInput(""); cancel(); }}>
                Discard draft
              </button>
            )}
            {!busy && context.current.pending && (
              <button type="button" onClick={() => submit("approve", true)}>
                Confirm simulation · {context.current.pickup} →{" "}
                {context.current.destination}
              </button>
            )}
            <p role="status">
              {state}
              {note && " · " + note}
            </p>
          </section>
          {history.length > 0 && (
            <section aria-live="polite">
              <h2>Latest response</h2>
              <p>{history[history.length - 1]}</p>
              <Playback
                language={lastLanguage}
                text={history[history.length - 1]}
                enabled={!busy && state !== "Speaking"}
                onState={(playing) =>
                  status((current) =>
                    playing
                      ? "Speaking"
                      : current === "Speaking"
                        ? "Idle"
                        : current,
                  )
                }
              />
            </section>
          )}
        </>
      ) : tab === "History" ? (
        <>
          <h1>Session history</h1>
          <section>
            {history.length ? (
              history.map((t, i) => (
                <p key={i}>
                  <b>{i % 2 ? "Assistant" : "You"}</b> {t}
                </p>
              ))
            ) : (
              <p>No turns in this session.</p>
            )}
            <button
              onClick={() => {
                cancel();
                context.current = {};
                log([]);
                setInput("");
                status("Idle");
              }}
            >
              Clear session
            </button>
          </section>
        </>
      ) : (
        <>
          <h1>Speech evaluation</h1>
          <section>
            <h2>FLEURS · Whisper tiny INT8</h2>
            <p>
              Human read speech, automatic language identification.
              Corpus-weighted error rates.
            </p>
            <table>
              <thead>
                <tr>
                  {["Language", "Clips", "WER", "CER"].map((x) => (
                    <th key={x}>{x}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {results.map((r) => (
                  <tr key={r.language}>
                    <td>{r.language}</td>
                    <td>{r.n}</td>
                    <td>{r.wer}%</td>
                    <td>{r.cer}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <h2>Decoder comparison</h2>
            <p>
              Beam 3 · pooled WER 148.01% · median inference 2.96 s · median RTF
              0.283. Greedy · WER 173.59% · median inference 4.58 s · median RTF
              0.414. Each configuration scored 80 clips; 71 reached inference.
            </p>
            <h2>Recognition limits</h2>
            <p>
              All four languages have 20 human read-speech samples. Nine quiet
              English recordings failed the energy gate. A Marathi name was
              rendered in Latin script, and Tamil outputs often repeated words.
              Browser voices depend on the device. Hindi-English code-switching
              remains unmeasured.
            </p>
          </section>
        </>
      )}
      <footer>Deterministic dialogue · Optional local browser voice</footer>
    </main>
  );
}
createRoot(document.getElementById("root")!).render(<Workspace />);
