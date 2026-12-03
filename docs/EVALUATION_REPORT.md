# Evaluation report

## Human read speech

80 distinct FLEURS test recordings, 965.64 seconds total. Intel Core i7-5600U @ 2.60 GHz, Linux x86-64, CPU INT8, four inference threads. Each recording was attempted once per candidate. Nine English inputs failed the RMS/duration gate and count as empty hypotheses. The remaining 71 supply per-inference timing. No data were discarded from quality scoring.

| Language | Clips | Greedy WER / CER | Beam 3 WER / CER | Beam 3 word S / I / D | Correct language ID | Empty |
|---|---:|---:|---:|---:|---:|---:|
| English | 20 | 54.77 / 51.52% | 54.77 / 51.18% | 18 / 8 / 215 | 11 | 9 |
| Hindi | 20 | 168.88 / 151.27% | 149.72 / 153.91% | 480 / 263 / 46 | 19 | 0 |
| Marathi | 20 | 275.74 / 146.66% | 136.39 / 112.76% | 320 / 135 / 51 | 12 | 2 |
| Tamil | 20 | 222.74 / 125.93% | 277.55 / 111.95% | 297 / 622 / 33 | 9 | 1 |
| **Pooled** | **80** | **173.59 / 119.95%** | **148.01 / 108.25%** | **1115 / 1028 / 345** | **51** | **12** |

Beam 3 met the selection rule. Its pooled WER improved by 25.58 percentage points, while Tamil WER increased by 54.81 points. Insertions explain the rates above 100%. Language ID accuracy was 63.75% across all attempted recordings. Beam 3 returned empty text on 15%. Independent source verification of every label and a native-speaker transliteration adjudication are outside this cycle.

| Configuration | Model load | Preprocess p50 / p95 | Inference p50 / p95 | RTF p50 / p95 |
|---|---:|---:|---:|---:|
| Greedy | 0.45 s | 89 / 180 ms | 4.578 / 11.619 s | 0.414 / 1.126 |
| Beam 3 | 1.42 s | 69 / 109 ms | 2.961 / 9.608 s | 0.283 / 0.648 |

Load was measured once per process. The inference distributions include the first inference. Other local build and QA jobs shared the CPU; this is a descriptive measurement and does not establish a general speed advantage. The interactive service reloads for each request. In a Playwright run the 10.56-second English file took 5.08 s after submission, including 3.55 s inference. A controlled 4.62-second browser recording took 6.99 s after capture including 4.79 s inference. Each is one observation. Browser startup events are observable for available voices; physical time to first audible sound was unmeasured.

## Errors worth inspecting

- English file 10344335557154974057.wav rendered “twelve” as “12”. File 1045619486290403122.wav split “35mm” into “35 mm”. The frozen rules penalize these representation differences.
- Marathi file 10029086309791186826.wav rendered a Devanagari personal name in Latin letters with substantial phonetic errors. Hindi file 10011266027513218401.wav also switched script. A script mismatch alone does not measure semantic loss.
- Tamil file 10015420708072669120.wav produced English text. Across Tamil, repeated output yielded 622 inserted words. Dates, places and negations need a separately annotated safety benchmark before automatic action.
- A paired 10 dB white-noise diagnostic on four accepted clips changed greedy word errors from 1 to 5 (English), 24 to 24 (Hindi), 15 to 15 (Marathi) and 117 to 16 (Tamil). Reducing a repeated hallucination can make a noisy sample score better. These four observations cannot establish noise robustness.

## Dialogue

Forty authored multilingual development/regression cases passed final-intent and response-fragment checks. Twelve additional frozen scripts were then scored separately. Final intent and grounded completion each passed 11/12 (91.7%). “How warm is Mumbai tomorrow” was classified as unsupported. The three final clarification/confirmation categories have small denominators. The checked negative and rejected requests executed zero simulations. No payment, transport or live weather service was called. These checks cover expected fragments, not full semantic equivalence, native fluency, or all entity slots. Local English response selection was used for these tests. No independent native-speaker score. No Hindi-English audio dataset was evaluated.

Files: beam-1.jsonl, beam-3.jsonl, metrics.json, noise.jsonl, dialogues.tsv, dialogue-final.tsv and dialogue-final.jsonl. See SPEECH_METHODOLOGY.md for scoring and DATASET_CARD.md for attribution.

The [independent audit](INDEPENDENT_AUDIT.md) documents the held-out manifest, waveform diagnosis and decoder model comparison. The original 80 recordings were used for model selection.

The [final release validation](FINAL_VALIDATION.md) completes all 28 reserved recordings and distinguishes them from the four earlier inspected clips.
