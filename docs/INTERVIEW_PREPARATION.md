# Interview preparation

Use the five-minute walkthrough in DEMO_GUIDE.md. Answer each question first from memory, then locate a result, implementation or test that supports the answer.

| Audio and recognition | Evaluation and interpretation |
|---|---|
| 1. What determines a PCM buffer's size? | 21. When can WER exceed 100%? |
| 2. Why resample to 16 kHz? | 22. Why pool counts across clips? |
| 3. What causes aliasing? | 23. What does a CER code point represent? |
| 4. How can channels cancel during downmixing? | 24. How does NFC affect Indic scripts? |
| 5. How do MIME validation and successful decoding differ? | 25. How does transliteration affect WER? |
| 6. How does a windowed FFT yield a spectrogram? | 26. Why preserve numbers and negation? |
| 7. What does a log-mel filterbank preserve? | 27. What is a recording-group ID? |
| 8. Why does an energy gate reject quiet speech? | 28. How could duplicated speakers bias a comparison? |
| 9. What additional evidence would justify VAD? | 29. Which experimental variables were held fixed? |
| 10. Why can an encoder-decoder hallucinate? | 30. How would you design a code-switching benchmark? |
| 11. What does cross-attention connect? | 31. How do model loading and warm inference differ? |
| 12. Why does beam width change latency? | 32. What does p95 tell you with 20 samples? |
| 13. How does INT8 affect memory bandwidth? | 33. How is RTF different from user-perceived latency? |
| 14. What does the language ID probability measure? | 34. Why might adding noise appear to improve WER? |
| 15. What is a provisional transcript? | 35. What actually occurred during the browser media test? |
| 16. Which browser speech path can send audio externally? | 36. Why check owner and run inside a mutation? |
| 17. What happens if permission resolves after cancellation? | 37. How does claiming an approval prevent duplicate effects? |
| 18. What does stopping a MediaRecorder leave to clean up? | 38. Where can an interrupted approval remain incomplete? |
| 19. What evidence supports a voice-language match? | 39. What does a passing dialogue case establish about ASR? |
| 20. How would you measure acoustic barge-in? | 40. What additional evidence would change the release decision? |

The [independent audit](INDEPENDENT_AUDIT.md) documents the held-out manifest, waveform diagnosis and decoder model comparison. The original 80 recordings were used for model selection.

45. How do you report a 32-clip result when four clips were inspected before the reserved 28?
