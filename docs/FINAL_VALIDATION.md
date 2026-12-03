# Final targeted validation

Reviewed base is ab9dfc363a0ccd6d64fa182e0a3e8154a2d9cb65. The prior independent score of 75/100 remains the reference assessment. The release pass closes the reserved evaluation and dependency findings. Severe recognition errors still restrict the application to a supervised local demonstration.

## Evaluation

The reserved run processed exactly the 28 previously uninspected recordings from the frozen FLEURS manifest. The four previously inspected clips remain separate and contribute to a qualified 32-clip aggregate. The input hashes, filenames, groups and references were checked against the frozen manifest. No checkpoint, audio gate, decoding setting, or scoring rule changed. Each run used CPU INT8, one inference thread, tiny, beam three and automatic language selection. See the [frozen protocol](audit/PROTOCOL.md) and [machine-readable results](audit/release-metrics.json).

| Language | Reserved clips | Reserved WER / CER | All clips | All WER / CER | All automatic IDs |
|---|---:|---:|---:|---:|---:|
| English | 7 | 17.24% / 8.60% | 8 | 16.84% / 8.24% | 8/8 |
| Hindi | 7 | 109.58% / 115.84% | 8 | 107.84% / 113.19% | 7/8 |
| Marathi | 7 | 344.44% / 197.90% | 8 | 304.10% / 180.05% | 6/8 |
| Tamil | 7 | 217.19% / 109.10% | 8 | 200.67% / 107.99% | 4/8 |
| **Pooled** | **28** | **166.24% / 111.99%** | **32** | **155.01% / 108.63%** | **25/32** |

| Run | Clips | WER / CER | Rejected | Empty | Automatic ID | Inference p50 / p95 | RTF p50 / p95 | Process peak RSS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Previously inspected | 4 | 88.79% / 88.19% | 0/4 | 0/4 | 3/4 | 7.112 / 10.774 s | 0.591 / 0.922 | 289,056 KiB |
| Reserved | 28 | 166.24% / 111.99% | 0/28 | 1/28 (3.57%) | 22/28 | 10.737 / 17.823 s | 0.833 / 1.808 | 289,616 KiB |
| Combined | 32 | 155.01% / 108.63% | 0/32 | 1/32 (3.13%) | 25/32 | 10.315 / 17.823 s | 0.823 / 1.808 | 289,616 KiB maximum seen |

The reserved process ran for 5m22.27s on the shared Intel Core i7-5600U host and used 174.14 s user CPU and 21.83 s system CPU. Model load was 0.712 s. Timings include the first inference and reflect the environment at evaluation time. The runs occurred separately with different host load. The combined distribution is descriptive. Peak RSS is measured per process, and the combined value is the maximum across the two runs. It does not predict memory under concurrent workloads. All attempted clips are included in recognition and language-ID denominators, including the empty Marathi transcript. WER and CER use corpus-weighted edit rates. Repeated insertions drive rates above 100%.

English performed materially better on this small read-speech sample. Hindi, Marathi and Tamil remain unreliable for unattended use even when the automatic language is correct. The previous four-clip development comparison justifies offering a known-language hint as the recommended user workflow. The 28 reserved recordings were processed in automatic mode only. No hinted holdout result or code-switching claim is available. Browser recognition remains device and vendor dependent for every language. The original 80 clips were reused for decoder selection and are separate from this holdout.

## Reproduce

Use the pinned model, then acquire the additional FLEURS archive members via speech/acquire.py with the corpus --holdout option. The pinned manifest and release results contain SHA-256 hashes, references, hypotheses and stage measurements. Machine-summarize with python speech/release_summary.py from the root. To generate a new reserved run, use python speech/audit_eval.py .models/tiny .corpus/holdout docs/audit/reserved-28.jsonl --threads 1 and capture the output to a separate file.

## Release boundary

The frozen Bun installation reports no registry advisories after two compatible package pins. This is scoped to the registry scan, not live hosted auth verification. The deploy workflow has no deployment step, secret or write permission. The loopback service checks Host, Origin, body size and decoded duration. A single inference slot admits work, processing is buffered in memory, and cloud audio upload remains disabled. Cancelling discards the browser response while a worker may continue until its deadline. The Convex simulator verifies owner checks, immutable stored inputs, single claims and linked deletion. Both speech input paths require explicit transcript submission, and the local simulation requires route confirmation.

The owner confirmed inherited asset redistribution rights. Keep model and corpus downloads separate. Public publication still requires approval of the exact candidate. Live cloud auth, hosted CI, and production environment controls remain unverified. See [publication rights](PUBLICATION_RIGHTS.md), [dependency remediation](DEPENDENCY_SECURITY.md) and the [demo guide](DEMO_GUIDE.md).
