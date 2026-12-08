# Join Domain

An independent geometry audit and interactive evidence bench after [Prompt2Box](https://aclanthology.org/2026.emnlp-main.2495/), by Harsh Kashyap.

[Open the application](https://harsh23kashyap.github.io/join-domain/) · [Findings](FINDINGS.md) · [Frozen protocol](PROTOCOL.md) · [Reading ledger](READING.md)

On 72 authored five-box contexts in two dtypes on macOS, all 144 native runs contain an unsupported active candidate; 112 select an unsupported merge. Dtype changes 15 of 72 trees. The conservative gate switches to a distinct exact hard kernel at stage 1 throughout this cohort, so no retained-native-prefix or semantic-quality improvement is demonstrated. This is a small CPU implementation stress test, not encoder training or a reproduction of the source's learned-prompt benchmark.

Inspect case 13's native NaN merges, case 1's dtype-dependent tree, or case 27's finite-active ordering anomaly after a NaN has entered the heap. Compare six saved traces, step through four stages, inspect exact corners and native primitive logs, examine each node's weakness contribution, filter all 72 cases, and download the complete scientific record or all selected-method trace rows. No native code/model/scientific scoring runs in the browser.

## Reproduce

Python 3.12 and CPU only. The isolated loader executes unchanged reviewed Apache source definitions without importing model, dataset, UI or pickle-loading entry points.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock.txt
.venv/bin/python research/check.py --report analysis/recheck.json
.venv/bin/python research/controls.py
.venv/bin/python research/fresh_check.py
.venv/bin/python build.py
.venv/bin/python -m http.server 8000 --directory website
```

For a separate study: `.venv/bin/python research/study.py --output /tmp/join-domain-results`, then `.venv/bin/python research/check.py --output /tmp/join-domain-results --report /tmp/join-domain-check.json`. Preserve the original results. Scientific invocations have a prospective 300-second budget. Linux CI uses the official CPU wheel index; it does not use CUDA/MPS.

The prospective root commit seals the protocol and all 72 concrete contexts before native execution. `inputs/seal.json` includes exact source-file hashes and historical `native_executed=false`/`evaluation_scored=false` flags from that sealing stage. Those fields do not describe the later completed study. Native nonfinite values remain labeled strings in valid JSON. The checker verifies exact fields and reports 480 finite final-priority numerical disagreements and 14 active-priority ordering anomalies; these comparisons are retained findings, not passing numerical claims.

Independent code/input/site artifacts are MIT. Unmodified vendored source remains Apache 2.0 with its full license and pin; see NOTICE.md. Acquired paper figures, source dataset ZIP, project-site prompt records, personal contact notes and machine metadata are excluded. QA.md states checks and manual gaps.

## Cross-platform finding

The first Linux strict native reproduction failed (float32 input-order groups18 versus17). Original Mac results remain unchanged. PORTABILITY_AMENDMENT.md defines two separately preserved diagnostic Linux runs, all-field differences and exact hard/Ward control comparisons. CI uploads the complete outputs even on failure. A completed portability diagnostic is not a passing native cross-platform reproduction. The website serves the original Mac traces.
