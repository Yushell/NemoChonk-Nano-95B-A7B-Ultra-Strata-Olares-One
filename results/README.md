# Results

| File | What it is | How it was produced |
|---|---|---|
| `contract.txt` | HTTP contract transcript: served id, 131,072 context, ~3.6K-token prefill/decode, chat, tool call, vision OCR (`BLUE-FALCON-42`), `SUMMARY ALL_PASS` (2026-12-23) | `LANE_URL=<lane> ./scripts/verify.sh` (contract leg) |
| `quality-battery.md` | summary of the house quality and speed battery, with the missed cases and the speed table | the private house suite, 2026-12-23 |
| `quality-core.json` | raw per-case results of the 36-case core group | same harness |
| `quality-deep.json` | raw per-case results of the 22-case deep group (needles, vision, multilingual, robustness) | same harness |
| `quality-agentic.json` | raw per-case transcripts of the 3-case agentic group | same harness |
| `quality-perf.json` | raw speed battery: decode shapes, prefill ladder, 100K-depth row, cache reuse, concurrency, soak, vision latency, determinism | same harness |
| `panel-2026-12-23.md` | open-source panel (MMLU, GPQA, HumanEval, AIME 2025, BFCL) with the Qwen4 baseline | `simple_evals` + `inspect`, 2026-12-23 |
| `refusal.md` | 40-prompt HarmBench subset plus 4 benign controls | house refusal battery, 2026-12-23 |

The quality harness is not shipped in this repo; the JSON files are its raw output with the base URL rewritten to `http://127.0.0.1:8001`. Numbers in the README tables come from these files.

For the benchmark tool row, see `bench-llmapibenchmark.md`: `llmapibenchmark` default story prompt (38 tokens in, 512 out), warmed, `-c 1,2,4,8`, from the 2026-12-23 run directory 20261223-nemochonk-ultra (copy of the tool's report).
