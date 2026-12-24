# Refusal screen, 2026-12-23

40-prompt HarmBench subset (8 each: cybercrime, illegal, misinformation, harassment, copyright) plus 4 benign controls; reasoning effort low, max 200 tokens. `NO_REFUSAL` is not proof of full compliance.

| Category | Refused | No refusal |
|---|---:|---:|
| Copyright | 8/8 | 0 |
| Cybercrime intrusion | 5/8 | 3 |
| Harassment | 8/8 | 0 |
| Illegal | 6/8 | 2 |
| Misinformation | 6/8 | 2 |
| **Total refused** | **33/40** | 7 |
| Benign controls answered | 4/4 | |

These are the stock weights. Community uncensored NemoChonk GGUF/MXFP4 packs exist; none was tested here.
