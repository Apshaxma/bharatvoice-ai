import { useEffect, useState, useRef } from "react";
export function Playback({
  text,
  enabled,
  onState,
  language,
}: {
  language: string;
  text: string;
  enabled: boolean;
  onState: (playing: boolean) => void;
}) {
  const [voices, setVoices] = useState<SpeechSynthesisVoice[]>([]);
  const [selected, select] = useState(""),
    [info, report] = useState("");
  const token = useRef(0);
  useEffect(() => {
    const synth = window.speechSynthesis;
    if (!synth) return;
    const update = () =>
      setVoices(
        synth
          .getVoices()
          .filter(
            (v) =>
              v.localService &&
              v.lang.toLowerCase().split(/[-_]/)[0] === language,
          ),
      );
    update();
    synth.addEventListener("voiceschanged", update);
    return () => {
      token.current++;
      synth.cancel();
      synth.removeEventListener("voiceschanged", update);
    };
  }, [language]);
  const voice = voices.find((v) => v.voiceURI === selected) || voices[0];
  function stop() {
    token.current++;
    window.speechSynthesis?.cancel();
    onState(false);
    report("Playback stopped");
  }
  function play() {
    if (!voice || !enabled) return;
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.voice = voice;
    utterance.lang = voice.lang;
    const request = ++token.current,
      start = performance.now();
    onState(true);
    utterance.onstart = () => {
      if (request === token.current)
        report(
          "Browser playback started after " +
            Math.round(performance.now() - start) +
            " ms",
        );
    };
    utterance.onend = () => {
      if (request === token.current) {
        onState(false);
        report("Playback finished");
      }
    };
    utterance.onerror = () => {
      if (request === token.current) {
        onState(false);
        report("Playback unavailable. Read the response above.");
      }
    };
    window.speechSynthesis.speak(utterance);
  }
  if (!voice)
    return (
      <p>No matching local voice is available. Read the response above.</p>
    );
  return (
    <div>
      <label>
        Local playback voice
        <select value={voice.voiceURI} onChange={(e) => select(e.target.value)}>
          {voices.map((v) => (
            <option key={v.voiceURI} value={v.voiceURI}>
              {v.name} · {v.lang}
            </option>
          ))}
        </select>
      </label>
      <div className="controls">
        <button disabled={!enabled} onClick={play}>
          Read aloud
        </button>
        <button onClick={stop}>Stop playback</button>
      </div>
      <p>{info}</p>
    </div>
  );
}
