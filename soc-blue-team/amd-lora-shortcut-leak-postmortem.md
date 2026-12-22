# My First LoRA Hit 100.0% F1 on Real SOC Logs. I Audited It and MITRE Dropped to 39.4%.

Fine-tuning `Qwen/Qwen2.5-7B-Instruct` with `bfloat16` LoRA (`40.4M` trainable parameters, `0.527%`) on an AMD Instinct MI300X took `84.7` seconds (`$0.047` at `$1.99/GPU/hr`) and reported `100.0%` accuracy, `100.0%` F1, `0.0%` FPR, and `100.0%` MITRE exact match on `226` held-out real log rows. That number was too clean to trust.

Tracing the prompt revealed a label shortcut in `build_dataset.py`. When I stripped it and held out entire unseen `OTRF` `.zip` archives, MITRE exact match fell by `60.6` percentage points (`100.0%` to `39.4%`).

- **Public Repo:** [cygnus25/log-triage-lora-rocm](https://github.com/cygnus25/log-triage-lora-rocm)
- **Prior Baseline:** [AMD - Real-Data SOC Benchmarks (OTRF, EVTX, Loghub & SpamAssassin)](./amd-soc-realdata-rocm.md)
- **Runbook:** AMD Developer Cloud $100 Credit & Runbook

## Stack and Training Configuration

- **Hardware:** Ephemeral Droplet `129.212.177.220` (`1× AMD Instinct MI300X VF`, `192 GB` HBM3, `ROCm 10.2`, `$1.99/GPU/hr`).
- **Container:** `rocm/vllm:latest` (`torch 2.14.0+rocm10.2.0`, `transformers` v5), native `bfloat16` (no `bitsandbytes` or QLoRA dependencies).
- **LoRA settings:** `r=16`, `lora_alpha=32`, `dropout=0.05`, all linear projections (`q/k/v/o/gate/up/down_proj`), `3` epochs, `lr=2e-4`, cosine schedule, `warmup_steps=5`, prompt-masked loss (`labels=-100` on system/user tokens).
- **Compatibility bug hit first:** `transformers` v5 inside `rocm/vllm:latest` removed `warmup_ratio` (use `warmup_steps`) and deprecated `torch_dtype` (use `dtype`).

## Side-by-Side Comparison: Leaky v1 vs. Audited v2

| Run | `Source:` header | OTRF split | Test `n` | Variant | Acc | F1 | FPR | MITRE Exact | Train Time / Cost |
| :--- | :--- | :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| v1 (leaky) | included | row-random | 226 | `base-7b` | 66.8% | 42.7% | 2.4% | 8.0% | — |
| v1 (leaky) | included | row-random | 226 | `lora-7b` | 100.0% | 100.0% | 0.0% | 100.0% | 84.7s / $0.047 |
| v2 (audited) | removed | by `.zip` | 301 | `base-7b` | 42.2% | 1.1% | 0.0% | 0.0% | — |
| v2 (audited) | removed | by `.zip` | 301 | `honest-lora-7b` | 99.7% | 99.7% | 0.8% | 39.4% | 66.8s / $0.037 |

## Confirmed Root Cause of the v1 `100.0%` Score

1. **Direct metadata leakage (confirmed):** `build_dataset.py` prepended `Source: <name>` to every prompt. In that dataset, every `otrf_*` and `loghub_openssh_atk` prefix was `malicious`, while `loghub_apache`, `loghub_linux`, and `loghub_openssh` were `benign`. Removing `Source:` and splitting by `.zip` archive caused MITRE exact match to drop from `100.0%` to `39.4%` (`train_loss=0.1065`, `66.8s`).
2. **Same-recording overlap (isolated by zip split):** Row-random splitting in v1 placed events from the same attack capture in both train and test. Holding out unseen `.zip` files forced the model to generalize to different attack recordings.

## Why `99.7%` Binary F1 in v2 Is Still Not Production-Ready

I do not treat `99.7%` binary F1 (`100.0%` recall, `0.8%` FPR) as proven real-world detection accuracy. A second confounder remains **not yet eliminated**:

- Every flattened Windows `EventID=... | Channel=...` event came from `OTRF` (`malicious`).
- Every `Apache` and `Linux` event came from `Loghub` (`benign`).
- Only `OpenSSH_2k.log` contained both benign and malicious lines.

That lets a 7B model classify Windows event formatting as malicious and Apache/Linux formatting as benign without understanding attack semantics. Note also that `base-7b (no-source)` collapsed to `1.1%` F1 (`0.6%` recall) when `Source:` was removed, meaning the prompt without source metadata made the untuned base model overly conservative.

## Systemic Fixes Before Trusting Any SOC Fine-Tune

1. **Add benign Windows Sysmon and Security logs.** Pair `OTRF` attack captures with clean Windows baseline telemetry (same `EventID=... | Channel=...` schema) so format no longer predicts label.
2. **Strip pipeline metadata from prompts by default.** Never feed ingestion-bucket names or parser tags (`otrf_*`, `*_atk`) into model inputs during training or evaluation.
3. **Always split by capture/host/time, never by row.** Row-random splits silently measure memorization of hostnames and repeated templates.
4. **Track subgroup metrics, not one F1 headline.** Report `OpenSSH` benign vs. attack separately from Windows benign vs. attack so class-format shortcuts stand out immediately.

Runnable code and raw JSON outputs: [cygnus25/log-triage-lora-rocm](https://github.com/cygnus25/log-triage-lora-rocm).