# Speech error analysis

The submitted beam choice used the same 80 clips reported as final. Its WER is a model-selection result. The audit froze hashes for 32 further clips before inference. Speaker identities are unavailable.

All 80 original WAVs matched checksums, language directories, TSV prompt IDs and references. Each was mono at 16 kHz. Faster Whisper file decoding raised a PyAV metadata_errors API mismatch. Independent PyAV frame decoding and resampling preserved the duration of all files and agreed with the repaired FFmpeg waveform at a minimum correlation above 0.99999999. This rules out gross waveform corruption for this corpus. Some inputs already touch full scale.

The nine rejected English files were valid recordings lasting 4.32–11.46 seconds with RMS about 0.00048–0.00086. The original gate required 0.001. The repair keeps float samples, lowers the gate to 0.0001 and applies bounded gain that avoids additional clipping. The gate still rejects all-zero audio and enforces length limits. It is an energy check.

Many Indic outputs contained substantial repeated insertions and Latin-script or English text. Correct automatic language ID did not always preserve output script. The repair explicitly requests transcription, which was already the model default. The primary scoring rules remain identical, including number spelling and script penalties. Raw word scoring is a secondary diagnostic.

The repaired tiny path recovered the preselected quiet English clip, scoring 7 errors for 33 reference words. On the four development recordings tiny automatic reported 191.76% WER, tiny hinted reported 69.41%, and base automatic reported 68.24%. The contrast implicates language selection and model capacity or decoder behaviour. The experiment changes checkpoint size, so capacity and other learned checkpoint properties cannot be individually isolated. Raw whitespace WER of 81.18% for tiny automatic demonstrates that splitting a punctuation-heavy repetition also amplifies the normalized insertion count. Keep the primary metric for reproducibility.
