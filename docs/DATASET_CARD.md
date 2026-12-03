# Dataset card

Google FLEURS, revision 70bb2e84b976b7e960aa89f1c648e09c59f894dd. Attribution to the FLEURS authors (Conneau et al.) and upstream FLORES text contributors. The publisher lists CC BY 4.0. Reference strings reproduced in the result manifests are from the test TSV; normalized scores, hypotheses and measurements are derived here. Raw recordings are acquired separately. [Dataset and terms](https://huggingface.co/datasets/google/fleurs/tree/70bb2e84b976b7e960aa89f1c648e09c59f894dd) · [License](https://creativecommons.org/licenses/by/4.0/)

The corpus contains human read speech. Take the first 20 WAV members from each published English-US, Hindi, Marathi and Tamil test archive and evaluate them in filename order. The manifests include filename, prompt group, SHA-256, reference and duration. A repeated prompt can have multiple recordings. TSV group IDs identify texts and cannot establish speaker identity. No ASR development set or speaker-disjoint generalization claim. Individual consent forms were unavailable for independent inspection. Keep redistribution scoped to the attributed manifests; no private voices were collected.

Mozilla Common Voice and AI4Bharat were alternatives. Neither supplied inputs to this cycle. We did not establish the rights and paired Hindi-English references for a separate spontaneous code-switching subset. The four monolingual partitions do not measure code-switching. [Common Voice catalogue](https://commonvoice.mozilla.org/lss/datasets) · [AI4Bharat](https://ai4bharat.iitm.ac.in/)

The [independent audit](INDEPENDENT_AUDIT.md) documents the held-out manifest, waveform diagnosis and decoder model comparison. The original 80 recordings were used for model selection.

The [final release validation](FINAL_VALIDATION.md) completes all 28 reserved recordings and distinguishes them from the four earlier inspected clips.
