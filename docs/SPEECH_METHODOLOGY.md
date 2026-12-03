# Speech methodology

The candidate family is the same multilingual tiny checkpoint with greedy decoding or beam width three. Both use CPU INT8, four threads, temperature zero, automatic language identification, no previous-segment conditioning and complete recordings. The RMS floor is a silence gate, not frame-level VAD. Scoring rules and the selection threshold are in UPGRADE_PLAN.md.

For English, apply NFC, Unicode case folding, punctuation-to-space and whitespace collapsing. For Hindi and Marathi apply the same rules to Devanagari, preserving vowel signs and the script of digits; the danda is punctuation. For Tamil preserve combining signs and native digits. No spelling correction, transliteration, number expansion or translation is applied. WER uses whitespace words. CER uses Unicode code points after removing spaces. A visually single grapheme can therefore incur several errors. A Latin rendering of an Indic name may be intelligible yet score as an error.

Aggregate edit counts before dividing by aggregate reference length. The dynamic program tracks substitutions, insertions and deletions; ties use tuple ordering documented in evaluate.py. WER above 100% is valid when insertions outnumber correctly recognised reference words. Empty or rejected clips count toward WER, CER, language identification and empty rate. Inference latency excludes rejected inputs. The output manifest includes probability only when the model actually detects language.

The two configurations see the same 80 unique audio hashes. No final recording was used to adjust model parameters. The initial run stopped at the first silence rejection; the evaluator was corrected to count it as an empty result, then restarted. Sorted archive-member samples form a convenience subset. Do not extrapolate these measurements to spontaneous speech, telephone audio, accents or intent accuracy.

The [independent audit](INDEPENDENT_AUDIT.md) documents the held-out manifest, waveform diagnosis and decoder model comparison. The original 80 recordings were used for model selection.

The audit reports the fixed normalizer and raw whitespace WER separately. The audit inference comparison used a serial, fixed shuffled order and one CPU thread after the contended full rerun was stopped. The service remains configured for four threads. Audio task smoke cases are synthetic and separate from FLEURS human read speech.
