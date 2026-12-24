# House quality battery, 2026-12-23

Harness: the private house suite (`core` 36 cases, `deep` 22, `agentic` 3, and the `perf` speed battery 19). It is not shipped in this repo; the per-case raw JSON is under `quality-core.json`, `quality-deep.json`, `quality-agentic.json` and `quality-perf.json`.

| Group | Passed | Missed |
|---|---|---|
| core | 32/36 | `structured_invoice`, `if_lipogram`, `if_word_count`, `if_forbidden_words` |
| deep | 18/22 | `needle_200k`, `needle_250k`, `long_table_qa`, `robust_nonexistent_api` |
| agentic | 2/3 | `agent_billing` (`Decimal('0.03')` vs float); `agent_bugfix_repo` and `agent_analysis` pass |
| perf | 19/19 | none |

Notes:

- `needle_200k` and `needle_250k` ask for prompts beyond the served 131,072-token window; `needle_32k` and `needle_100k` passed.
- `long_table_qa` returned SKU-0195 3.9% instead of SKU-0033 2.9%; `robust_nonexistent_api` asserted an API existed (hallucinated a method description).
- Deep vision (OCR, chart, shapes, table, UI), synthesis, multilingual, agent-memory, prompt-injection and false-premise cases passed.

## Speed battery (perf, pass 1 / pass 2)

| Probe | Result |
|---|---|
| Decode, short / 1000-token essay / 800-token code | 107.5/103.4, 112.8/112.5, 111.3/110.9 t/s |
| Prefill, 7.9K / 31.3K / 62.4K prompts | 5,252 / 5,365 / 5,245 t/s |
| Decode and prefill at 97.7K-token context | 102.4 t/s decode, 5,050 t/s prefill |
| Cache reuse, 8K-token prompt | 1,480 ms first read, 12.1 ms repeat |
| Concurrency, 2 / 4 / 8 streams total | 96.7 / 105.9 / 102.6 t/s |
| Soak, 16 short replies median | 204.3 t/s |
| Vision latency (CPU sidecar) | 6.56 s |
| Determinism (date, arithmetic, format, 5 runs each) | 5/5 identical each |
