![BharatVoice AI banner](docs/banner.svg)

# BharatVoice AI · Multilingual conversational intelligence

BharatVoice AI — a supervised multilingual speech engineering prototype featuring local Whisper inference, transcript review, conversational tool use, transactional approvals and reproducible ASR evaluation.

**Submitted model-selection benchmark on 80 human recordings:** Whisper tiny INT8 with beam width three scored **148.01% pooled WER**, **108.25% CER** and **0.283 median inference RTF**. Insertion-heavy output and quiet-audio failures make transcript review essential. The independent audit confirmed that the original energy gate rejected nine valid English recordings. The repair uses float PCM and bounded gain. The project remains a supervised local speech engineering prototype.

![Assistant workspace showing a labelled Mumbai weather fixture](docs/audit/screenshots/assistant.png)

## Try the credential-free demo

Use Bun 1.3.3. Dependency installation downloads packages; the running text demo uses loopback and requires no Convex account, credentials, model or external font.

```sh
bun install --frozen-lockfile
bun run dev --strictPort
```

Visit **http://127.0.0.1:5173**. Ask “weather in Mumbai”, then “what about Delhi?”. Enter “cab from Mumbai”, supply “Pune”, review the route, then choose Confirm simulation or type reject. History and Clear session only affect this browser tab.

## Run real speech inference

Use Python 3.14, FFmpeg on PATH, and the same Bun frontend. Acquire the pinned public model once. Run the service in a second terminal as an ordinary user.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r speech/requirements.txt
python speech/acquire.py model .models/tiny
python speech/server.py .models/tiny
```

Select **Local Whisper**, then choose the spoken language when known. Use automatic detection when the language is unknown. A language hint supplies the locale and cannot establish language-ID accuracy. Record a short utterance or open a WAV, WebM or Ogg file. The local worker transcribes the completed recording. It returns timestamped segments and measured timings. Review or edit the transcript before sending. Confirm the displayed route with the dedicated button to run a cab simulation. If the model or microphone is unavailable, type the turn. Local playback requires a matching installed browser voice.

![Local transcription with a reviewed speech fixture](docs/audit/screenshots/transcript.png)

| Mode | Speech and dialogue | Data flow |
|---|---|---|
| Default offline | Keyboard, deterministic rules, labelled weather and cab simulations | Tab memory; no external runtime requests observed in the tested path |
| Local speech | Faster Whisper tiny INT8 with automatic detection or a hint; same dialogue rules | Browser → loopback worker → editable transcript |
| Optional hosted workspace | Configured browser recognition, Convex history, optional configured LLM, live weather or an unavailable status | Browser recognition may use vendor services; transcript may reach Convex and the selected model |
| Legacy mock STT | Explicit unit-test or demonstration provider | Cloud audio uploads and stored-audio transcription are disabled |

## What the measurements show

| Language | Human clips | Selected model WER | CER | Correct automatic language IDs |
|---|---:|---:|---:|---:|
| English | 20 | 54.77% | 51.18% | 11/20 |
| Hindi | 20 | 149.72% | 153.91% | 19/20 |
| Marathi | 20 | 136.39% | 112.76% | 12/20 |
| Tamil | 20 | 277.55% | 111.95% | 9/20 |

All four have actual local speech tests. Browser support and voices vary by installation. The local model processes completed utterances. Streaming, physical microphone performance and audible playback timing are unverified. No human Hindi-English code-switching result is available. Median/p95 model inference was 2.96/9.61 seconds over 71 decoded recordings. Rejected inputs still count toward recognition errors. The separate text benchmark passed 11 of 12 final scripts for expected intent and grounded completion. This measures text dialogue only. The synthetic English smoke cases provide limited audio-to-tool evidence, with human multilingual voice task completion unverified.

## Reproduce the evaluation

```sh
python speech/acquire.py corpus .corpus
python speech/evaluate.py .models/tiny .corpus /tmp/bharatvoice-beam1.jsonl --beam 1
python speech/evaluate.py .models/tiny .corpus /tmp/bharatvoice-beam3.jsonl --beam 3
bun scripts/dialogue-eval.ts
bun test --coverage
python -m pytest speech
bun tsc -b --noEmit
bun run lint
bun run build
```

The evaluator requires a fresh output filename. Compare recording SHA-256 values and edit counts with the checked-in JSONL files. Hardware and scheduling affect timings. The default frontend build is static; the inference service must stay bound to loopback. For browser QA install Playwright for Python and Chromium, run both local processes, then run `python speech/browser_check.py PATH_TO_ENGLISH_FIXTURE.wav docs/screenshots`.

## Hosted workspace and deployment

Set `VITE_ENABLE_HOSTED=true` and `VITE_CONVEX_URL` only for an intentionally configured backend. The original Assistant, Approvals, History and Insights remain available there. `/local` opens the local adapter even in this configuration. Hosted weather calls Open-Meteo. Hosted LLMs need explicit provider credentials; `MOCK_MODE=true` selects the demonstration LLM. Judging requires separate operator opt-in. Review vendor processing terms before sending user content.

Pushes and pull requests run verification. The hosted deployment workflow only reports a release hold. Public deployment remains unapproved, and hosted production auth and environment controls require independent verification.

## Final holdout and release status

Tiny INT8 with automatic language selection processed all 28 reserved human recordings. The earlier four inspected clips remain identified separately.

| Language | Reserved clips | Reserved WER | Reserved CER |
|---|---:|---:|---:|
| English | 7 | 17.24% | 8.60% |
| Hindi | 7 | 109.58% | 115.84% |
| Marathi | 7 | 344.44% | 197.90% |
| Tamil | 7 | 217.19% | 109.10% |
| **Pooled** | **28** | **166.24%** | **111.99%** |

The four earlier clips scored 88.79% WER and 88.19% CER. Across all 32, WER was 155.01% and CER was 108.63%. The reserved run measured 10.74 s median and 17.82 s p95 inference, 0.833 median real-time factor and 289,616 KiB peak process RSS. Explicit spoken-language selection is recommended when known based on the earlier development comparison. The reserved run used automatic language selection exclusively. All four languages are model-supported and evaluated. English yielded useful transcripts on individual clips. Indic output still requires close manual review.

The final frozen npm scan reports zero advisories. Hosted deployment remains disabled, and publication requires exact-candidate approval. [Final validation](docs/FINAL_VALIDATION.md) · [ASR error analysis](docs/ASR_ERROR_ANALYSIS.md) · [Dependency security](docs/DEPENDENCY_SECURITY.md)

## Technical documentation

| To inspect | Read |
|---|---|
| Audio data flow, interaction states and approval lifecycle | [Architecture](docs/ARCHITECTURE.md) · [Privacy](docs/PRIVACY_REVIEW.md) · [Security](docs/SECURITY_REVIEW.md) |
| Inputs, rights and scoring | [FLEURS data card](docs/DATASET_CARD.md) · [Model card](docs/MODEL_CARD.md) · [Methodology](docs/SPEECH_METHODOLOGY.md) |
| Raw evidence and trade-offs | [Evaluation report](docs/EVALUATION_REPORT.md) · [Metrics](docs/metrics.json) · [Mobile screenshot](docs/audit/screenshots/evaluation-mobile.png) |
| Engineering decisions | [Initial audit](docs/INITIAL_AUDIT.md) · [Upgrade plan](docs/UPGRADE_PLAN.md) · [Final audit](docs/FINAL_AUDIT.md) · [Case study](docs/PROJECT_CASE_STUDY.md) |
| Rehearse the project | [Demo](docs/DEMO_GUIDE.md) · [Learning guide](docs/LEARNING_GUIDE.md) · [40 interview questions](docs/INTERVIEW_PREPARATION.md) |
| Publication decision | [Limitations](docs/KNOWN_LIMITATIONS.md) · [Release readiness](docs/RELEASE_READINESS.md) · [AI assistance](docs/AI_ASSISTANCE.md) |

The results use Google FLEURS under CC BY 4.0 and Systran's MIT-licensed conversion of OpenAI Whisper tiny. The repository owner confirmed redistribution rights for inherited branding and template material. Corpus audio and model weights are acquired separately. Software licensing remains unassigned. [Publication rights](docs/PUBLICATION_RIGHTS.md)

[Final mobile confirmation screenshot](docs/release-screenshots/confirmed-simulation.png)
