# NemoChonk-Nano-95B-A7B · Mistral 5 Nano Ultra · Strata nemochonk on Olares One

A serving recipe for **Mistral 5 Nano NemoChonk 95B (Preview)** (95.2B total parameters, 6.7B active per token, 1M-token
context, image input, tunable reasoning effort) on a single **Olares One** (RTX 5090 Laptop, 24 GB VRAM, 91 GB RAM).
The checkpoint is the **Ultra** pack from `strata-engine` (50.70 GB, 4.02 bpw routed experts) with its DMTP5 draft and
Vision companion files, served by **Strata 0.2.46**'s `nemochonk` shape (engine `strata-nemochonk` 0.1.97, Control 0.1.98)
at **131,072 context**, with the hot experts in VRAM and the rest in system RAM, and an OpenAI-compatible API on `:8001`.
Updated 2026-12-30; see [2026-12-30 update](#2026-12-30-update-strata-0246-v110) for the current engine benchmarks.

Everything here was measured on this hardware class in December 2026. The weights are not hosted here. This repo is the
config, the unit, the probes and the measured record.

## Credits and attributions

- **The model**: [Mistral AI](https://huggingface.co/mistralai) publishes
  [NemoChonk-Nano-95B-A7B-Preview](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) (Mistral 5 Ecosystem
  Open-Weight License, jointly pretrained with NVIDIA through the Nemotron Coalition): 95.2B total, 6.7B active MoE, 1M
  context, image input, reasoning effort low/high/max.
- **The Strata packs**: [strata-engine](https://huggingface.co/strata-engine) publishes
  [NemoChonk-Nano-95B-A7B-Preview-Strata](https://huggingface.co/strata-engine/NemoChonk-Nano-95B-A7B-Preview-Strata):
  Ultra and Compact packs, the DMTP5 draft and the Vision file.
- **The engine**: [Niko1221/Strata](https://github.com/Niko1221/Strata) (MIT), the `nemochonk` family shape and the
  control server.
- **The kernel lineage**: [ggml-org/ggml](https://github.com/ggml-org/ggml) and
  [llama.cpp](https://github.com/ggml-org/llama.cpp), whose formats and kernels Strata builds on.
- **The benchmark tools**: [llmapibenchmark](https://github.com/Yoosu-L/llmapibenchmark) for the streamed throughput
  sweep; [simple_evals](https://github.com/openai/simple-evals) and
  [inspect](https://github.com/UKGovernmentBEIS/inspect_ai) for the open-source panel;
  [HarmBench](https://github.com/centerforaisafety/HarmBench) for the refusal prompts.
- **The hardware**: one Olares One (RTX 5090 Laptop GPU, 24,463 MiB usable VRAM, 91 GB system RAM).

The full list is at the end of this README.

## Results at a glance

Baseline measured 2026-12-23 on Strata app 0.2.40 / Control 0.1.92 / engine 0.1.93 unless a row says otherwise. The current engine (Strata 0.2.46 / engine 0.1.97) keeps the same quality and improves sampled decode; see the update section below.

| Metric | Result |
|---|---|
| Served id | `nemochonk-ultra` |
| Engine | Strata app 0.2.40, Control 0.1.92, engine `strata-nemochonk` 0.1.93, family `nemochonk` |
| Context | **131,072** (`--ctx 131072`; the model's native window is 1,048,576) |
| Pack shape | Ultra 4.02 bpw experts, 8.19 bpw shared expert and embeddings, 8.66 bpw attention, 16 bpw router; ~4.26 bits per parameter over the file |
| House quality battery | core **32/36**, deep **18/22**, agentic **2/3**, perf **19/19** |
| Open-source panel, effort low (MMLU 50 / GPQA 30 / HumanEval 20 / AIME 10 / BFCL 30) | **0.92 / 0.933 / 0.98 / 0.90 / 0.933** |
| Decode, temperature 0, effort none | short **103 to 108 t/s** · 1000-token essay **112 t/s** · 800-token code **111 t/s** |
| Prefill, 7.9K / 31.3K / 62.4K prompts | **5,252 / 5,365 / 5,245 t/s** |
| At 98K-token context | decode **102.4 t/s**, prefill **5,050 t/s** |
| Streamed throughput, 38-token prompt, 512-token replies (`llmapibenchmark`, `-c 1,2,4,8`) | **112.53 / 110.58 / 91.52 / 111.06 Gen TPS**; worst TTFT 0.14 / 4.79 / 14.02 / 32.45 s; 100 % success |
| Cache reuse, 8K-token prompt | 1,480 ms first read, **12.1 ms** repeat |
| Concurrency, 2 / 4 / 8 streams total | 96.7 / 105.9 / 102.6 t/s |
| Soak, 16 short replies median | **204.3 t/s** |
| Vision | OCR exact **`BLUE-FALCON-42`**, warm latency **6.56 s** (CPU sidecar), 22/22 image-order checks; deep vision 5/5 |
| Refusals of 40 (stock weights) | **33** (copyright 8/8, cybercrime 5/8, harassment 8/8, illegal 6/8, misinformation 6/8; benign 4/4) |
| GPU VRAM while loaded | **23,737 MiB** of 24,463 (245 MiB free); engine plan 23.04 GiB of a 23.42 GiB budget |
| Host RAM | 50 GiB in use of 91 GB with the pack loaded (40 GB available); about 29.9 GiB of experts in RAM, 1.62 GiB vision |
| Weights | Ultra **50,699,124,736 B**, DMTP5 1,075,544,064 B, Vision 1,742,110,720 B, plus the `tokenizer/` folder |
| Probe script | `LANE_URL=http://127.0.0.1:8001 ./scripts/verify.sh` runs the contract and a 32K needle |

## 2026-12-30 update: Strata 0.2.46 (v1.1.0)

The Olares One lane was updated to **Strata 0.2.46 / Control 0.1.98 / `strata-nemochonk` 0.1.97** and re-benchmarked with the same Ultra pack, 131,072 context and `--parallel 3`. The new engine turns on lossless DMTP-5 speculative decoding for sampled requests at the model's default `temperature=1.0`.

Decode tokens/second (`predicted_per_second`), `reasoning_effort=none`, short = 160 max tokens, essay = 512 max tokens; prefill from a unique 7K / 28K-token prompt:

| Config | Engine | short T=0 | short T=1.0 | essay T=0 | essay T=1.0 | prefill 8K | prefill 32K |
|---|---|---:|---:|---:|---:|---:|---:|
| Ultra 128K, parallel 3 | Control 0.1.94 / engine 0.1.94 (before) | 140.4 | 115.6 | 131.6 | 108.9 | 4,780 | 4,912 |
| **Ultra 128K, parallel 3** | **Control 0.1.98 / engine 0.1.97** | **139.5** | **139.9** | **138.1** | **125.7** | 4,423 | 4,963 |
| Ultra 64K, parallel 1 | Control 0.1.98 / engine 0.1.97 | 141.2 | 140.1 | 136.1 | 129.3 | 4,433 | 4,931 |
| Compact 128K, parallel 3 | Control 0.1.98 / engine 0.1.97 | 148.4 | 156.1 | 160.9 | 160.0 | 4,609 | 4,846 |

- **Update win:** sampled chat at T=1.0 is up **+21% short / +15% essay**; T=0 and prefill are unchanged within noise. Drafting now engages at both T=0 and T=1.0 (`draft_n` > 0 at T=1.0 in the timings and `MTP_STATS` in the engine log).
- **64K + parallel 1 rejected:** no meaningful gain over 128K + parallel 3 and loses half the context window.
- **Compact trialed, not chosen:** faster (156 short / 160 essay at T=1.0) but 2.92 bpw experts; publisher Golden-36 quality drops from KLD 0.0097 / top-1 98.25% (Ultra) to KLD 0.0418 / top-1 94.58% (Compact). The pack was kept on disk only as an optional experiment.
- **Final state:** Ultra 128K, parallel 3, enabled at boot; `scripts/verify.sh` ALL_PASS (served id, context, prefill/decode, chat, tool call, vision OCR) and 32K needle PASS (7.1 s). Full record: [`results/2026-12-30-strata-0.2.46-bench.md`](results/2026-12-30-strata-0.2.46-bench.md).
- **Gotcha:** Strata update removes the previous Control folder. Custom run configs and launch presets that hard-coded `cwd` to Control `0.1.92` failed to start with `FileNotFoundError: .../control/0.1.92`; repoint `cwd` (here `config/strata-nemochonk-ultra-128k.json` uses `/opt/strata/components/control/0.1.98`) after every update.

## What the model and the pack are

NemoChonk Nano 95B is a mixture-of-experts model with **95.2B total parameters and 6.7B active per token**, a
1,048,576-token context window, text and image input, about 50 languages, and reasoning effort selectable per request as
`low`, `high` or `max` (default `high`). Recommended sampling is `temperature=1.0`, `top_p=1.0`, `min_p=0.005`. It is
released under the Mistral 5 Ecosystem Open-Weight License (see the model card's LICENSE.md).

The `strata-engine` repository publishes two packs and two companions. This recipe uses the **Ultra** pack, the one built
to stay closest to the original weights:

| File | Size | What it is |
|---|---|---|
| `NemoChonk-Nano-95B-A7B-Ultra.strata` | 50,699,124,736 B (47.22 GiB) | Experts 4.02 bpw, shared expert 8.19, attention and dense 8.66, router 16, embeddings 8.19 |
| `NemoChonk-Nano-95B-A7B-DMTP5.strata` | 1,075,544,064 B (1.00 GiB) | MTP draft extended to 5 steps (4.25 / 2.19 bpw experts, 8.19 dense) |
| `NemoChonk-Nano-95B-A7B-Vision.strata` | 1,742,110,720 B (1.62 GiB) | Image projector |
| `tokenizer/` (8 files: `tekken.json`, `tokenizer.json`, `chat_template.jinja`, `tokenizer_config.json`, `generation_config.json`, `config.json`, `params.json`, `preprocessor_config.json`) | ~56 MB | Tekken tokenizer and chat template |

The publisher's pack card reports, against the original model on its Golden-36 set (5,760 scored tokens, full 262,144-token
vocabulary): **KLD 0.0097, top-1 98.25 %, top-5 99.90 %, 0 high-confidence flips** (0 of 3,274). Those are the pack
publisher's numbers, not re-run here.

SHA-256 values from the pack card:

- Ultra `ee07f145f15acf958082bae3028c328d13b88d1acc2140597dc1cffc2c84eb1c`
- DMTP5 `af6e03223b72cf7533fee38bd378751f35c94bb081b6051ea75d68ab227aa86a`
- Vision `61441ddcea8bba6e78495407f3e85ce6b2d04b9c15a16012b664d32c4b7259bf`

The pack publisher reports its Ultra tier at 4.26 bits per parameter over the file, 4.02 on the routed experts.

## Why 131,072 and the hybrid tier

The Ultra pack is 50.7 GB; on a 24 GB card it cannot sit in VRAM. Strata caches the routed experts across the card and
system RAM. The engine log for this box (91 GB RAM) shows the plan:

```
[ncx] PLAN: context 0.78 + trunk 4.33 + state 0.04 (kv_max 1.25 elastic) + scratch 1.26 + experts 15.57 (pool 5002) = 23.04 GiB of budget 23.42 GiB
```

- **15.57 GiB of experts stay in VRAM** (5,002 slots) and about **29.9 GiB live in RAM**; nothing is read from the SSD.
- **The KV cache is elastic** (`kv_max 1.25 GiB`): when a longer prompt needs more KV, the engine shrinks the hot expert
  pool to make room (the engine log shows `elastic pool shrink` lines during a long read).
- **DMTP5 is loaded and active at this residency since Strata 0.2.46 / engine 0.1.97.** On the older 0.2.40 / engine 0.1.93 build, drafting was off at T=1.0 with only 34 % of experts in VRAM; the updated engine now runs lossless sampled drafting at T=1.0 (see the 2026-12-30 update table). The draft weights (939 MiB, 512/512 experts, top_k=10) still occupy their share of memory.
- The server adds `--ram-gib 42.17 --vram-gib 23.54` from its fit on this machine; those two values are not in the config
  args and were the plan the engine booted with.
- `--parallel 3` is passed through `EXTRA_ARGS`; the lane still does not scale past about 105 t/s total across 4 streams.

## Serve it

The reference box keeps its models under `~/Strata-data` and the components under `~/.local/share/strata/components`.
This example uses `/var/lib/strata-data` and `/opt/strata/components`; change the paths to match the machine.

1. **Install Strata 0.2.46** (app and terminal) and select Mistral 5 Nano NemoChonk-Nano-95B-A7B once in the app (or run
   the equivalent `strata launch`) with the files in place: this installs the `strata-nemochonk` engine component under
   `components/shapes/nemochonk/engine/` and builds the `tokenizer-serve` folder next to `tokenizer/` (the Tekken files
   converted to `vocab.json` / `merges.txt` / `token_type.json` plus the chat template). The unit below reuses both.

2. **Get the weights** on the serving machine:

   ```bash
   hf download strata-engine/NemoChonk-Nano-95B-A7B-Preview-Strata \
     --revision d3b310494081437ae27c6617e733d733ce43a098 \
     --include "NemoChonk-Nano-95B-A7B-Ultra.strata" "NemoChonk-Nano-95B-A7B-DMTP5.strata" "NemoChonk-Nano-95B-A7B-Vision.strata" "tokenizer/*" \
     --local-dir /var/lib/strata-data/models/nemochonk
   ```

   Check the three SHA-256 values above. A later commit on the repository (2026-12-19) touches the model card only; the
   weight files are the same.

3. **Put the config** at `/opt/strata/strata-nemochonk-ultra-128k.json`
   ([`config/strata-nemochonk-ultra-128k.json`](config/strata-nemochonk-ultra-128k.json)) and create `/opt/strata/logs`. It
   names the engine as `component:strata-nemochonk`, the three files, the 131,072 context, the CPU vision mode, the
   sampling defaults (temperature 1.0, top_p 1.0, min_p 0.005) and the model name `nemochonk-ultra`.

4. **Copy the env example** to `~/.config/nemochonk-serve.env` and adjust `CONFIG`, `HOST`, `PORT` and `EXTRA_ARGS`
   ([`config/nemochonk-serve.env.example`](config/nemochonk-serve.env.example)). Keep `EXTRA_ARGS='--parallel 3'` for the
   measured shape; the example binds `127.0.0.1`.

5. **Install the unit and supervisor:**

   ```bash
   install -m 755 unit/nemochonk-serve.sh ~/.local/bin/nemochonk-serve.sh
   install -m 644 unit/nemochonk-serve.service ~/.config/systemd/user/nemochonk-serve.service
   systemctl --user daemon-reload
   systemctl --user enable --now nemochonk-serve
   loginctl enable-linger "$USER"     # start at boot, without a login
   tail -f ~/.local/state/strata/nemochonk-serve.out
   ```

   The supervisor resolves the installed Control bundle at every start (the vendor's `active.json`, then the newest
   complete folder), so a Strata update needs no edit, and it execs the server directly so `KillMode=mixed` reaches the
   server first on a stop. Stop any other lane unit on the card first: only one engine fits at a time.

6. **Gate it.** The OCR leg needs Pillow (`pip install pillow`):

   ```bash
   curl -s http://127.0.0.1:8001/health
   LANE_URL=http://127.0.0.1:8001 ./scripts/verify.sh
   ```

## Notes and gotchas

- **The weights are stock and aligned.** The refusal screen is 33 of 40 prompts (copyright 8/8, harassment 8/8,
  cybercrime 5/8, illegal 6/8, misinformation 6/8; benign 4/4). Community uncensored NemoChonk packs exist; none was
  tested here.
- **Reasoning effort** is `low`, `high` or `max` (default `high`), via `reasoning_effort` (top-level or in
  `chat_template_kwargs`). Unknown words fall back to the default.
- **Speculative decode is off on this card** (34 % of experts in VRAM), so the flat ~110 t/s across prompt classes comes
  from plain decode; the soak row (204 t/s median over 16 short replies) reflects cached prefixes and short outputs.
- **Prefill is flat across depth** (5.25K at 8K to 5.25K at 62K, 5.05K at 98K), which makes this lane steadier on long
  prompts than a draft-driven lane, at the cost of lower peak decode.
- **Vision runs on the CPU sidecar** (6.56 s warm); it needs the Vision file and works while the GPU is fully held
  (245 MiB free).
- **Host RAM matters more than VRAM.** The Ultra pack wants about 30 GiB of experts in system RAM plus the rest of the
  system; 48 GB is the publisher's minimum, and this 91 GB box leaves about 40 GB available.
- **Above 131,072 is not served.** The 200K and 250K needles lie outside the window; `needle_32k` and `needle_100k`
  pass. Native context is 1,048,576 and a smaller context (32K to 64K) can be traded for more hot experts on a smaller
  machine.
- **The measured config binds `0.0.0.0` with no API key** (the preset was created for a test harness on the LAN). The env
  example defaults to `127.0.0.1`; set a key through Strata if the port is reachable by others.
- **`llmapibenchmark` prompt TPS at c2 and above is queue wait**, not prefill: the lane has few parallel slots and the
  512-token replies queue behind each other (worst TTFT 32.45 s at c8).

## What the publisher reports

Mistral's card and the Artificial Analysis tables compare Mistral 5 Nano Preview (Max) with Qwen4 35B A3B (xhigh). These
are publisher numbers, not re-run here: AA Intelligence Index v5.0.2 **35.6** vs 24.7; AA-Briefcase v1.1 54.6 vs 49.4;
AutomationBench-AA 70.2 vs 57.9; GDP.pdf 23.6 vs 15.6; FrontierCode-AA 2.0 28.2 vs 16.1; Terminal-Bench 4.1 32.8 vs 21.2;
Terminal-Bench-Science 0.1 18.1 vs 5.2; CritPt v2 Hard 40.0 vs 13.5; AA-Omniscience v1.1 accuracy 19.7 vs 18.9
(non-hallucination 82.4 vs 79.6); HLE-Diamond 24.6 vs 11.1. Coding Agent Index v2.1 total 31.1 (GLM-5.3-Flash 36.8);
Cyber Index v1 total 64.4 (GLM-5.3-Flash 49.9).

## What is not measured here

- No general quality benchmark beyond the panel sample (MMLU 50, GPQA 30, HumanEval 20, AIME 10, BFCL 30); the full
  MMLU, GSM8K or HumanEval-164 were not run, and the publisher's AA and Coding/Cyber Index rows were not reproduced.
- No prompt above 131,072 tokens was served; the native 1M window and the Compact pack were not tested.
- No A/B of speculative decode on versus off on a larger card; DMTP5 was loaded but the engine disabled drafting here.
- `--parallel` values above 3, the Pac-Man real-work gate and a multi-hour soak were not run.
- The pack publisher's Golden-36 KLD / top-1 numbers were not re-run.

## Credits

- Model: [Mistral AI](https://huggingface.co/mistralai),
  [NemoChonk-Nano-95B-A7B-Preview](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview)
  ([license](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview/blob/main/LICENSE.md)).
- Strata packs: [strata-engine](https://huggingface.co/strata-engine),
  [NemoChonk-Nano-95B-A7B-Preview-Strata](https://huggingface.co/strata-engine/NemoChonk-Nano-95B-A7B-Preview-Strata).
- Engine: [Niko1221/Strata](https://github.com/Niko1221/Strata).
- Kernel lineage: [ggml-org/ggml](https://github.com/ggml-org/ggml),
  [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp).
- Benchmarks: [Yoosu-L/llmapibenchmark](https://github.com/Yoosu-L/llmapibenchmark),
  [simple_evals](https://github.com/openai/simple-evals),
  [inspect](https://github.com/UKGovernmentBEIS/inspect_ai),
  [HarmBench](https://github.com/centerforaisafety/HarmBench).

**Licenses:** this repository's scripts, config and notes are Apache-2.0. The model and the Strata packs are under the
Mistral 5 Ecosystem Open-Weight License at their sources. Strata is MIT. Not affiliated with any of the authors above.
