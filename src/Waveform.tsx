import { useRef, useEffect } from "react";
export function Waveform({ stream }: { stream: MediaStream }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const target = canvas.current,
      ctx = target?.getContext("2d");
    if (!ctx || !target || !window.AudioContext) return;
    const audio = new AudioContext(),
      source = audio.createMediaStreamSource(stream),
      analyser = audio.createAnalyser();
    source.connect(analyser);
    analyser.fftSize = 512;
    const samples = new Uint8Array(analyser.fftSize);
    let frame = 0;
    function draw() {
      if (!target || !ctx) return;
      analyser.getByteTimeDomainData(samples);
      ctx.clearRect(0, 0, target.width, target.height);
      ctx.beginPath();
      ctx.strokeStyle = "#8ce2b9";
      samples.forEach((v, i) => {
        const x = (i * target.width) / (samples.length - 1),
          y = (v * target.height) / 256;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.stroke();
      frame = requestAnimationFrame(draw);
    }
    draw();
    return () => {
      cancelAnimationFrame(frame);
      source.disconnect();
      void audio.close();
    };
  }, [stream]);
  return (
    <canvas
      aria-label="Live microphone waveform"
      ref={canvas}
      width={600}
      height={58}
      style={{ width: "100%" }}
    />
  );
}
