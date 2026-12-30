# Changelog

## v1.1.0 · 2026-12-30

Updated the lane to **Strata 0.2.46 / Control 0.1.98 / `strata-nemochonk` 0.1.97** (from 0.2.40 / Control 0.1.92 / engine 0.1.93). Lossless sampled DMTP-5 drafting now runs at T=1.0: short chat decode 115.6 → 139.9 t/s (+21%), essay 108.9 → 125.7 t/s (+15%); T=0 and prefill unchanged within noise. Tried Ultra at 64K/parallel 1 (no meaningful gain; rejected) and Compact 128K (faster: 156 short / 160 essay T=1.0, but quality drops per publisher KLD 0.0097 → 0.0418 and top-1 98.25% → 94.58%; kept only as an optional on-disk pack). Final lane remains **Ultra, 128K, parallel 3**, enabled at boot; `verify.sh` ALL_PASS and 32K needle PASS. Details: `results/2026-12-30-strata-0.2.46-bench.md`.

## v1.0.0 · 2026-12-23

Initial release: serving recipe for **Mistral 5 Nano NemoChonk 95B (Preview)** on one Olares One (RTX 5090 Laptop,
24 GB VRAM, 91 GB RAM) with the `strata-engine` Ultra pack, DMTP5 draft and Vision files on Strata 0.2.40 / Control
0.1.92 / `strata-nemochonk` 0.1.93 at 131,072 context.

- **Serving kit:** the measured run config, systemd user unit, supervisor, env example (`EXTRA_ARGS='--parallel 3'`),
  and `scripts/contract.py`, `scripts/needle.py`, `scripts/verify.sh`.
- **Measured on this build (2026-12-23):** house quality core **32/36**, deep **18/22**, agentic **2/3**, perf
  **19/19**; open-source panel at effort low MMLU 50 **0.92**, GPQA 30 **0.933**, HumanEval 20 **0.98**, AIME 2025 10
  **0.90**, BFCL 30 **0.933**; decode **103 to 112 t/s** across short, essay and code; prefill **5,252 / 5,365 /
  5,245 t/s** at 7.9K / 31.3K / 62.4K; at 98K context decode **102.4 t/s**, prefill **5,050 t/s**; `llmapibenchmark`
  c1/2/4/8 **112.53 / 110.58 / 91.52 / 111.06** Gen TPS, 100 % success; concurrency 2/4/8 total 96.7 / 105.9 /
  102.6 t/s; soak median 204.3 t/s; vision OCR exact, CPU sidecar 6.56 s; VRAM **23,737 MiB** of 24,463; HTTP contract
  `ALL_PASS`.
- **Hybrid tier recorded:** engine plan 23.04 GiB of a 23.42 GiB budget (context 0.78, trunk 4.33, state 0.04, scratch
  1.26, experts 15.57 with 5,002 slots) plus about 29.9 GiB of experts in system RAM; DMTP5 loaded but speculative
  decode off at 34 % expert residency; server adds `--ram-gib 42.17 --vram-gib 23.54` from its fit.
- **Stock weights are aligned:** refusal screen 33 of 40 prompts (copyright 8/8, harassment 8/8, cybercrime 5/8, illegal
  6/8, misinformation 6/8; benign 4/4).
- **Documented gotchas:** vision runs on the CPU sidecar (6.56 s warm); 200K/250K needles lie outside the 131,072
  window; `long_table_qa` and `robust_nonexistent_api` fail; `llmapibenchmark` prompt TPS at c2 and above is queue wait;
  the measured config binds `0.0.0.0` with no API key.
- **Vendor claims quoted separately:** Mistral's AA Intelligence Index 35.6 against Qwen4 35B A3B 24.7, and the rest of
  the shared official rows, are publisher numbers and were not re-run.
- **Not included:** the Compact pack, context above 131,072, the 1M native window, speculative decode on a larger card,
  full MMLU/GSM8K/HumanEval, uncensored community packs.
