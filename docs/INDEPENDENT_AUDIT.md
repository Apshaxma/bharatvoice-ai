# Independent audit

The starting point is commit 8e6030d9002ac8e571fb0370bdefb094b9aba8be. The audit used a separate local branch and left deployment untouched.

| Category | Maximum | Submitted | Repaired | Rationale |
|---|---:|---:|---:|---|
| Core functionality | 15 | 10 | 11 | Real inference, transcript review and improved quiet capture. Reliability remains limited. |
| Architecture and code quality | 15 | 10 | 11 | Local service and Convex separation, clearer lifecycle and approval controls. |
| Technical depth and originality | 15 | 10 | 12 | Waveform comparison, controlled gain and a bounded model comparison. |
| Testing and reliability | 15 | 10 | 11 | Additional audio and ownership checking. Cloud remains unverified. |
| Evaluation and reproducibility | 10 | 6 | 7 | Original model selection reuse, followed by a disjoint but very small audit holdout. |
| Security and privacy | 10 | 5 | 6 | Narrow dependency patches, protected deployment and remaining critical hosted advisory. |
| Documentation | 10 | 8 | 9 | Reproducible provenance, methods, findings and explicit limits. |
| Deployment and CI/CD | 5 | 4 | 4 | Manual gated deployment and model-free CI. Hosted settings unverified. |
| User experience | 5 | 4 | 4 | Mobile and review workflow, with audible playback and physical capture unverified. |
| **Total** | **100** | **67** | **75** | **Local portfolio prototype.** |

## Reproduction

The candidate frozen install, type check, both builds, 139 Bun tests, 87.87% line coverage, 8 Python tests and ESLint with 19 warnings were reproduced. ESLint warnings concern Fast Refresh export boundaries and generated-file directives, with no reported hook-rule errors. A new Python environment installed the pinned requirements. Replayed 40 text regression fixtures and the 11/12 final text benchmark.

Independent edit distance reproduced all 160 stored word and character totals. Both runs use 1,681 reference words and 9,083 reference code points. Greedy WER/CER were 173.59%/119.95% and beam-three WER/CER were 148.01%/108.25%. Beam-three word substitutions, insertions and deletions were 1,115, 1,028 and 345. Language identification was 51/80, with the nine rejected clips included. The saved beam-three timing distribution recomputes to 2.961 s median, 9.608 s p95 and 0.283 median RTF. Those are candidate timings. Shared-host contention prevented a controlled full rerun. Fresh inference reproduced 23/23 greedy and 24/24 beam-three attempted transcripts and word counts before stopping the bulk runs. The partial reruns are in audit/.

## Safety

The local endpoint returned 403 for a foreign Origin and an invalid Host, and 200 for the permitted preflight. It processes buffered bytes in memory and binds only to loopback. A same-machine native process can forge browser headers. User cancellation discards the result and releases capture state. An admitted inference process can continue up to the configured deadline. The added explicit simulation button prevents a transcript containing an approval word from authorizing a simulation on its own. Convex simulator tests cover anonymous and cross-user read denial, ownership, immutable stored arguments, denial, concurrent claims, and linked deletion. No live auth claim is made.

The compatible dependency update reduced findings from 17 to seven. One critical Auth.js advisory and six high advisories remain. A redacted Gitleaks history scan covered 40 commits and reported zero findings. Artwork redistribution rights and hosted environment settings remain unverified. No deployment credentials were needed. Public release remains blocked.

## Controlled development comparison

Serial CPU INT8, one thread, Intel Core i7-5600U, same four recordings and beam width three. One clip per language, including a previously rejected English recording. Every configuration accepted all four and returned nonempty text.

| Setup | WER | CER | Correct automatic IDs | Inference p50 / p95 | RTF p50 / p95 | Load | Peak RSS |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tiny automatic | 191.76% | 84.98% | 2/4 | 12.139 / 15.016 s | 1.438 / 1.840 | 1.030 s | 281,940 KiB |
| Base automatic | 68.24% | 53.05% | 3/4 | 24.073 / 25.316 s | 2.848 / 3.140 | 2.875 s | 377,304 KiB |
| Tiny with known-language hints | 69.41% | 56.57% | — | 5.727 / 5.927 s | 0.562 / 0.760 | 1.148 s | 279,352 KiB |

Tiny remains the default because base exceeded the predeclared 1.5 median RTF ceiling. Known-language hints helped on this small set, including Marathi and Tamil. Hints use the supplied label and cannot receive credit for automatic language ID. In Marathi's automatic tiny result 110 edits for 15 words included heavy repetition. The quiet English file improved from an empty candidate result to seven errors for 33 words. Raw whitespace WER for tiny automatic was 81.18%, compared with 191.76% under the frozen punctuation-to-space rule. The tokenizer amplified punctuation-heavy repetition. The abnormal generated text remains a real decoding failure.

The benchmark loads the checkpoint once and times each inference separately, including first inference. No stable warm-up or balanced-order timing claim. The interactive worker uses four threads and loads per request. Playwright observed one 10.56-second file at 58.65 s post-submission and a controlled 4.68-second recording at 36.49 s after capture on the contended host. These are observations, not throughput estimates. Speech synthesis startup and physical audio output remain unmeasured.

## Frozen holdout

The 32-recording manifest remains frozen. The bounded run decoded its four prespecified members and leaves the other 28 unused. Each row represents one recording.

| Language | Clips | WER | CER | Correct automatic IDs |
|---|---:|---:|---:|---:|
| English | 1 | 12.50% | 4.17% | 1 |
| Hindi | 1 | 100.00% | 100.73% | 1 |
| Marathi | 1 | 106.06% | 100.00% | 1 |
| Tamil | 1 | 100.00% | 100.00% | 0 |
| Pooled | 4 | 88.79% | 88.19% | 3 |

No held-out rejection or empty transcript occurred. Of 107 words, the edit counts were 81 substitutions, two insertions and 12 deletions. Raw WER was 89.42%. Median/p95 inference was 7.112/10.774 seconds. Median/p95 RTF was 0.591/0.922, median/p95 preprocessing 0.276/0.385 seconds, model load 1.718 seconds and peak RSS 289,056 KiB. The four inputs were distinct from the original 80 and the development subsets. Speaker labels remain unavailable. Code-switching, useful speech recognition across Indic languages, and human spoken task completion remain unverified.

| Capability | English | Hindi | Marathi | Tamil | Hindi-English |
|---|---|---|---|---|---|
| Model supports language | Yes | Yes | Yes | Yes | Mixed speech unverified |
| Human audio evaluated | Yes | Yes | Yes | Yes | No |
| Evidence of useful output | Individual clips | Severe errors | Severe errors | Severe errors | No measurements |
| Browser recognition | Device dependent | Device dependent | Device dependent | Device dependent | Device dependent and unverified |

## Reproduce

Acquire pinned tiny, optional pinned base and both subsets with speech/acquire.py. Use the model and corpus arguments shown below. The JSONL outputs include each hypothesis and original recording hash.

```sh
python speech/acquire.py model .models/tiny
python speech/acquire.py model .models/base --base
python speech/acquire.py corpus .corpus/original
python speech/acquire.py corpus .corpus/holdout --holdout
python speech/audit_eval.py .models/tiny .corpus/original docs/audit/bounded-dev.jsonl --threads 1
python speech/audit_eval.py .models/base .corpus/original docs/audit/bounded-dev.jsonl --threads 1
python speech/audit_eval.py .models/tiny .corpus/original docs/audit/bounded-dev.jsonl --threads 1 --force
python speech/audit_eval.py .models/tiny .corpus/holdout docs/audit/bounded-final.jsonl --threads 1
python speech/rescore_audit.py
```

## Audio-to-dialogue smoke cases

Four English utterances were rendered with the Flite slt voice using FFmpeg. They are synthetic fixtures and contain no human voice recordings. Reference text yielded 4/4 expected intents and tracked entity checks. Tiny ASR yielded 3/4 intents and 3/4 entity checks. “Weather in Mumbai tomorrow” became “Whether in Mumbai tomorrow” and the deterministic parser returned unsupported. The remaining cases included route confirmation, missing destination and negation. Their responses met the authored expectations. No incorrect sensitive proposal or simulation execution occurred. The expected valid route stopped at approval. The browser confirmation test separately verifies explicit execution of the simulation. These cases did not assess native multilingual dialogue or physical microphones.

## Local verification

The repaired suite passed 139 Bun tests and nine Pytest cases. Final Bun coverage was 87.19% of instrumented lines. Playwright checked the offline fixture, real file and controlled microphone inference, cancellation, permission denial, provider failure, explicit approval and mobile navigation. Discarding a pending response was tested with an intercepted browser request. Playback acoustics and hosted CI remain unverified.
