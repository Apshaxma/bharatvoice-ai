# Model card

Systran/faster-whisper-tiny at d90ca5fe260221311c53c58e660288d3deb8d356 is the CTranslate2 conversion of OpenAI's multilingual Whisper tiny. The publisher declares MIT. Model artifacts total 78,203,619 bytes across four files (see model.sha256). Use an unprivileged account with Python 3.14, FFmpeg and the pinned packages. Acquisition contacts the publisher. Subsequent inference uses a filesystem directory and local_files_only. [Pinned checkpoint](https://huggingface.co/Systran/faster-whisper-tiny/tree/d90ca5fe260221311c53c58e660288d3deb8d356) · [Upstream Whisper](https://github.com/openai/whisper)

Serve complete WAV, WebM or Ogg recordings, up to 8 MB and 60 seconds. FFmpeg decodes to mono signed 16-bit PCM at 16 kHz; the worker scales samples to float32. The provider returns text, time segments, actual language ID probability under automatic detection, timing and RTF. Explicit hints disable measured language detection. Language probability is not a calibrated transcript confidence. Silence gating cannot reject all background sounds. Hallucinated and repeated text occurred in evaluation.

English, Hindi, Marathi and Tamil are supported and tested. The local page restricts hints to these four. Automatic model identification can return a different language. Browser recognition and browser voices depend on browser, OS and installed services; neither has an accuracy benchmark here. No language-specific listening panel or MOS.

The four-clip noise diagnostic peaked at 287,096 KiB resident memory on the test host, including the Python process and inference runtime. This is an observed working set, not a guaranteed upper bound for concurrent applications. Beam 3 was selected by the predeclared rule and is the interactive worker default.

The [independent audit](INDEPENDENT_AUDIT.md) documents the held-out manifest, waveform diagnosis and decoder model comparison. The original 80 recordings were used for model selection.

The audit compared the MIT-labelled Systran base conversion at ebe41f70d5b6dfa9166e2c581c45c9c0cfc57b66, with 147,882,941 bytes in four acquired artifacts. Checksums are in speech/model-base.sha256. Base is an evaluation-only alternative. Tiny remained the interactive checkpoint under the audit RTF ceiling.

The [final release validation](FINAL_VALIDATION.md) completes all 28 reserved recordings and distinguishes them from the four earlier inspected clips.
