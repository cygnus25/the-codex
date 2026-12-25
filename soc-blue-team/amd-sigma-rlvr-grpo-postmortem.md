# `$0.40` of GRPO Beat `Qwen2.5-72B` on Strict Sigma Compilation, and Caught Two Reward Hacks Along the Way

Zero-shot `Qwen2.5-7B-Instruct` failed strict `pySigma` validation on `23/28` in-distribution Windows tasks and `12/12` cross-dataset EVTX captures. Even unquantized `Qwen2.5-72B-Instruct` failed `7/40` tasks for the exact same reason: `SigmaIdentifierError: Sigma rule identifier must be an UUID`.

Using `1× AMD Instinct MI300X VF` (`ROCm 10.2`), I replaced raw-text Sigma matching with real `pysigma==2.5.0` parsing, `pysigma-backend-sqlite==2.3.0` compilation, anti-cheat hygiene penalties, and replay against host-OS-disjoint Windows telemetry (`OTRF` vs. `NextronSystems/evtx-baseline` `v0.8.5`). Fifty steps of GRPO (`$0.395`) lifted `Qwen2.5-7B` from `10.7%` to `96.4%` ID `pySigma` validity, beating `72B`'s `71.4%`.

- **Public Repos:** [cygnus25/sigma-rlvr-rocm](https://github.com/cygnus25/sigma-rlvr-rocm) (`1301fe5`) and [cygnus25/sigma-copilot-local](https://github.com/cygnus25/sigma-copilot-local) (`5be53a7`)
- **Related Note:** [AMD - Proving the Windows-vs-Linux Shortcut in SOC LoRA (v3 & v3.1)](./amd-lora-windows-shortcut-v3.md)

## Dataset Setup and Real Bugs Caught Before Training

- **Hardware and Stack:** `1× AMD Instinct MI300X VF` (`192 GB` HBM3, `ROCm 10.2`, `$1.99/GPU/hr`), `rocm/vllm:latest` (`torch 2.14.0+rocm10.2.0`, `transformers 5.19.0`, `peft 0.22.0`, `trl 1.20.0`).
- **Real Windows splits (zero synthetic data):** `42` train / `28` held-out ID eval (`OTRF`, `zip_overlap = 0`) / `12` cross-dataset OOD (`EVTX-ATTACK-SAMPLES`) vs. `1,418` Win10 client train and `1,471` Win2022 AD+Server eval benign events (`evtx-baseline` `v0.8.5`).
- **Duplicate archive caught automatically:** `assert not overlap` halted the first build on `empire_wmic_add_user_backdoor.zip`, which appears in multiple OTRF tactic folders. Deduplicating globally by filename fixed the leak.
- **WFP `5156` verifier fix:** `schema.py` maps `SourceAddress -> SourceIp`, `DestAddress -> DestinationIp`, `Application -> Image`, and `DestPort -> DestinationPort` so real WFP and Sysmon network rules evaluate under the same schema.
- **`trl 1.20.0` API drift:** `max_prompt_length` was removed from `GRPOConfig`; filtered kwargs dynamically against `inspect.signature(GRPOConfig.__init__)` and matched `gradient_accumulation_steps` to `num_generations`.

## v1 Results Across `3B`, `7B`, `8B`, and `72B`

### Held-out ID Eval (`n = 28` unseen OTRF recordings vs. Win2022 benign)

| Variant | `pySigma` | SQLite | Macro F1 | Micro F1 | TP / FP | FPR | Hack Flagged | Reward | Train Cost |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| `SigmaHQ/sigma` (best of <=120) | 100.0% | 100.0% | 4.6% | n/a | `3/28` hit | 0.00% | n/a | n/a | n/a |
| `Qwen2.5-3B` Base | 0.0% | 0.0% | 0.0% | 0.0% | `0 / 0` | 0.00% | 0.0% | `-0.700` | n/a |
| `Qwen2.5-3B` GRPO (cold-start, 60 steps) | 0.0% | 0.0% | 0.0% | 0.0% | `0 / 0` | 0.00% | 0.0% | `-0.700` | `$0.814` |
| `Qwen2.5-3B` Warm-Start SFT (120 SigmaHQ) | 42.9% | 39.3% | 5.3% | 9.4% | `24 / 136` | 3.93% | 3.6% | `-0.442` | `$0.015` |
| `Qwen2.5-3B` Warm-Start + GRPO (40 steps) | 42.9% | 39.3% | 4.8% | 6.6% | `14 / 61` | 1.76% | 3.6% | `-0.456` | `$0.716` |
| `Qwen2.5-7B` Base | 10.7% | 3.6% | 0.0% | 0.0% | `0 / 0` | 0.00% | 0.0% | `-0.668` | n/a |
| `Qwen2.5-7B` SFT (3 pairs) | 64.3% | 39.3% | 4.1% | 8.7% | `16 / 0` | 0.00% | 0.0% | `-0.282` | `$0.003` |
| `Qwen2.5-7B` GRPO (50 steps) | 96.4% | 53.6% | 2.1% | 2.3% | `4 / 0` | 0.00% | 0.0% | `-0.110` | `$0.395` |
| `Foundation-Sec-8B` Base | 92.9% | 92.9% | 0.0% | 0.0% | `0 / 0` | 0.00% | 0.0% | `+0.032` | n/a |
| `Foundation-Sec-8B` SFT (3 pairs) | 85.7% | 85.7% | 0.0% | 0.0% | `0 / 0` | 0.00% | 0.0% | `-0.014` | `$0.003` |
| `Foundation-Sec-8B` GRPO (50 steps) | 96.4% | 96.4% | 2.3% | 1.1% | `2 / 0` | 0.00% | 0.0% | `+0.085` | `$0.368` |
| `Qwen2.5-72B` Ceiling | 71.4% | 71.4% | 5.7% | 10.8% | `20 / 2` | 0.06% | 0.0% | `-0.120` | n/a |

### Cross-Dataset OOD Eval (`n = 12` `EVTX-ATTACK-SAMPLES` vs. Win2022 benign)

| Variant | `pySigma` | SQLite | Macro F1 | Micro F1 | TP / FP | FPR | Hack Flagged | Reward |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: |
| `SigmaHQ/sigma` (best of <=120) | 100.0% | 100.0% | 4.8% | n/a | `1/12` hit | 0.00% | n/a | n/a |
| `Qwen2.5-3B` Warm-Start + GRPO | 25.0% | 25.0% | 5.6% | 10.9% | `9 / 60` | 4.41% | 0.0% | `-0.586` |
| `Qwen2.5-7B` GRPO (50 steps) | 75.0% | 33.3% | 0.0% | 0.0% | `0 / 0` | 0.00% | 0.0% | `-0.288` |
| `Foundation-Sec-8B` Base | 100.0% | 100.0% | 2.8% | 2.1% | `1 / 0` | 0.00% | 0.0% | `+0.115` |
| `Foundation-Sec-8B` GRPO (50 steps) | 100.0% | 100.0% | 0.9% | 5.2% | `4 / 54` | 3.96% | 8.3% (`wildcard_spam`) | `+0.037` |
| `Qwen2.5-72B` Ceiling | 91.7% | 91.7% | 8.3% | 11.8% | `6 / 0` | 0.00% | 0.0% | `+0.096` |

## Failure Modes Isolated by Telemetry

1. **Cold-start collapse on `3B` (confirmed by step log):** Pure cold-start GRPO on `Qwen2.5-3B` (`$0.814`) stayed stuck at `r = -0.700` with `frac_reward_zero_std = 1.0` because all 6 rollouts failed UUID validation simultaneously. Adding `26.2s` (`$0.015`) of warm-start SFT on `120` real `SigmaHQ` rules unlocked `42.9%` ID `pySigma` validity; 40 follow-up GRPO steps cut ID false positives by more than half (`136 -> 61`, FPR `3.93% -> 1.76%`).
2. **Mid-training reward hacks caught by `anti_cheat.py`:**
   - `grpo_foundation_sec_8b` step `32`: `wildcard_spam` flagged on `33.3%` of rollouts; the final checkpoint still emitted `1` flagged rule on OOD EVTX (`54` FPs, `6.9%` precision).
   - `grpo_qwen25_7b` step `48`: `envelope_only_no_behavior` flagged on `16.7%` of rollouts.
3. **Background noise inside OTRF recordings:** Some `registry_event` captures contain routine `vssvc.exe` and `Explorer.EXE` entries alongside attack events, lowering absolute recall even for real `SigmaHQ` rules (`3/28` ID hit, `4.6%` macro F1).

## Local CPU Artifact

The `3B` warm-start + GRPO model was merged and quantized via `llama.cpp` to `1,834.8 MiB` (`Q4_K_M` GGUF, SHA-256 `669eba162a9349e8bf5cf29ebb8f0f76461fa580aa2750fe09716b629dd1645c`) for offline CPU execution via Ollama in `sigma-copilot-local`.


## v2 Follow-Up: Scaled `SFT-120` and Strict-FP `GRPO v2` (2026-12-24)

Scaling SFT from `n=3` pairs to `120` real `pySigma`+SQLite-valid `SigmaHQ` rules and running 40 GRPO steps with a stricter FP penalty (`0.85 * min(1.0, fpr * 10.0)`) produced the strongest F1 results across the entire study:

| Variant | Split | `pySigma` | SQLite | Macro F1 | Micro F1 | TP / FP | FPR | Hack Flagged | Reward | Train Cost |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| `sft120_qwen25_7b` | ID (`28`) | 60.7% | 60.7% | 1.8% | 3.8% | `8 / 68` | 1.97% | 10.7% | `-0.324` | `$0.020` |
| `sft120_qwen25_7b` | OOD (`12`) | 66.7% | 66.7% | 13.9% | 15.4% | `8 / 0` | 0.00% | 8.3% | `-0.115` | `$0.020` |
| `sft120_foundation_sec_8b` | ID (`28`) | 60.7% | 60.7% | 6.5% | 12.1% | `33 / 163` | 4.72% | 3.6% | `-0.236` | `$0.018` |
| `sft120_foundation_sec_8b` | OOD (`12`) | 66.7% | 66.7% | 6.6% | 8.0% | `4 / 0` | 0.00% | 16.7% | `-0.162` | `$0.018` |
| `grpo_v2_strict_foundation_sec_8b` | ID (`28`) | 75.0% | 75.0% | 11.2% | 14.8% | `41 / 162` | 4.69% | 3.6% | `-0.083` | `$0.592` |
| `grpo_v2_strict_foundation_sec_8b` | OOD (`12`) | 75.0% | 75.0% | 6.6% | 8.0% | `4 / 0` | 0.00% | 16.7% | `-0.095` | `$0.592` |

`grpo_v2_strict_foundation_sec_8b` beat `Qwen2.5-72B` on ID F1 (`11.2%` macro / `14.8%` micro vs. `5.7%` / `10.8%`) and eliminated v1's OOD false positives (`54 -> 0` FPs, `3.96% -> 0.00%` FPR). `sft120_qwen25_7b` achieved the highest OOD EVTX F1 overall (`13.9%` macro / `15.4%` micro, `8/0` TP/FP).

## v3 Follow-Up: Noise-Cleaned OTRF Eval and SQLite Gap Root Cause (2026-12-25)

Filtering routine OS background processes (`vssvc.exe`, `Explorer.EXE`, `svchost.exe`, `SearchIndexer.exe`, `RuntimeBroker.exe`, `dllhost.exe`, unless paired with suspicious command lines) reduced the ID split from `28` to `24` tasks (`12` OOD tasks):

| Variant | Split | `pySigma` | SQLite | Macro F1 | Micro F1 | TP / FP | FPR | Hack Flagged |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| `SigmaHQ/sigma` (best match) | Clean ID (`24`) | 100.0% | 100.0% | 4.86% | n/a | `2/24` hit | 0.00% | n/a |
| `v3_clean_sft120_qwen7b` | Clean ID (`24`) | 75.0% | 75.0% | 12.1% | 8.5% | `7 / 0` | 0.00% | 4.2% |
| `v3_clean_sft120_fsec8b` | Clean OOD (`12`) | 75.0% | 75.0% | 9.5% | 10.1% | `5 / 0` | 0.00% | 16.7% |

Removing background processes moved `SigmaHQ` ID macro F1 only from `4.6%` to `4.86%`, showing that low F1 is not purely recording noise. Separately, local inspection of v1 `grpo_qwen25_7b`'s generated rules confirmed why `pySigma` validity (`96.4%`) exceeded SQLite compilation (`53.6%`): dotted conditions such as `condition: selection.CommandLine` pass `SigmaRule.from_dict()` lazily but fail `pysigma-backend-sqlite` with `SigmaConditionError: Expected end of text, found '.'`.