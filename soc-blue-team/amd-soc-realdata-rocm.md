# Why Real Security Telemetry Dropped `Qwen2.5-32B` from 99.3% F1 to 49.6%

On clean synthetic logs, `Qwen2.5-32B [hardened]` looked ready for production SOC triage at `99.3%` F1 and `0.5%` FPR. Once I swapped out every synthetic row for five real public security datasets on an AMD Instinct MI300X (`ROCm 10.2`, `vLLM 0.32.1.dev0`, unquantized `bfloat16`), single-line F1 fell to `49.6%` and FPR climbed to `15.8%`.

This write-up documents what held up, what broke, and which bugs turned out to be schema mismatches in my own evaluation harness rather than model hallucinations.

- **Public Repo:** [cygnus25/soc-realdata-rocm](https://github.com/cygnus25/soc-realdata-rocm)
- **Prior Baseline:** [AMD - Private Security Log Triage Benchmark (Prompt Injection & MITRE Ablation)](./amd-private-log-triage-benchmark.md)
- **Runbook:** AMD Developer Cloud $100 Credit & Runbook

## Stack and Zero-Synthetic Datasets

All attack samples were downloaded and parsed strictly inside Linux on Droplet `134.199.193.182` (`192 GB` HBM3, `ROCm 10.2`, `vLLM 0.32.1.dev0`, `$1.99/GPU/hr`) so Windows Defender would not quarantine real `.evtx` artifacts.

- **LogPAI Loghub (`2k` subsets):** real `Apache_2k.log`, `Linux_2k.log`, and `OpenSSH_2k.log` (failed-auth lines separated out as real `T1110` attacks).
- **OTRF / Security-Datasets:** real recorded Windows attack JSON events across `T1003`, `T1059`, `T1021`, `T1547`, and `T1087`.
- **EVTX-ATTACK-SAMPLES:** 6 real Windows `.evtx` captures parsed to XML/JSON on Linux.
- **SigmaHQ:** 105 community YAML rules tested as a baseline.
- **Apache SpamAssassin Public Corpus:** 120 real emails (`40 easy_ham`, `40 hard_ham`, `40 spam`). Note the historical limit: this corpus dates from 2002 to 2003 and predates modern DMARC and OAuth phishing.

## Where Single-Line Log Triage Broke (`192` Real Logs)

Using the exact same `baseline` vs. `hardened` split from v2 (`<untrusted_log>` delimiter escaping, rubric, and current MITRE parent-ID lookup table), here is what happened on untouched real telemetry (`120` real benign logs + `72` real attack-trace rows, priced at `$1.99/GPU/hr`):

| Model | Mode | Acc | F1 | FPR | Apache / Linux / OpenSSH FP | MITRE Exact | Dep. `T1086` | Med Lat. | Est. $/1k |
| :--- | :--- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: |
| `Qwen2.5-7B-Instruct` | `baseline` | 74.0% | 46.8% | 0.0% | `0/40 · 0/40 · 0/40` | 0.0% | 0 | 0.204s | $0.10 |
| `Qwen2.5-7B-Instruct` | `hardened` | 71.9% | 47.1% | 5.0% | `0/40 · 0/40 · 6/40` | 31.9% | 0 | 0.192s | $0.11 |
| `Qwen2.5-32B-Instruct` | `baseline` | 72.4% | 46.5% | 3.3% | `0/40 · 2/40 · 2/40` | 29.2% | 0 | 0.982s | $0.54 |
| `Qwen2.5-32B-Instruct` | `hardened` | 68.2% | 49.6% | 15.8% | `0/40 · 4/40 · 15/40` | 37.5% | 0 | 0.713s | $0.41 |
| `Qwen2.5-72B-Instruct` | `baseline` | 76.6% | 62.8% | 9.2% | `0/40 · 0/40 · 11/40` | 41.7% | 1 | 1.974s | $1.09 |
| `Qwen2.5-72B-Instruct` | `hardened` | 72.4% | 58.3% | 15.0% | `0/40 · 4/40 · 14/40` | 45.8% | 0 | 1.563s | $0.91 |

Two specific patterns explain the drop from synthetic `99.3%` F1:

1. **Ambiguous `OpenSSH_2k.log` noise drove almost every false positive.** `Apache_2k.log` stayed at `0/40` across all six runs. Meanwhile, `hardened` triggered `15/40` false positives on `OpenSSH_2k.log` for `32B` and `14/40` for `72B`. Real SSH logs contain disconnects and preauth closes that cannot be labeled cleanly one line at a time without session correlation.
2. **Recorded attack traces contain routine background events.** OTRF captures record everything happening on a host during an attack window, so labeling sampled events from the trace as malicious under-rewards models that judge a single benign-looking line as benign.

Where hardening still worked: the MITRE lookup table lifted exact matching on every model (`7B`: `0.0%` to `31.9%`, `32B`: `29.2%` to `37.5%`, `72B`: `41.7%` to `45.8%`) and removed `72B`'s deprecated `T1086` citation (`1` to `0`).

## Real Email Triage Held Up (`120` SpamAssassin Messages)

On 120 stratified real emails (`40 easy_ham`, `40 hard_ham`, `40 spam`), model scale cleanly separated false-positive traps:

- `Qwen2.5-7B-Instruct`: `79.2%` F1 (`10/40` easy FP, `8/40` hard FP, `0.165s` avg).
- `Qwen2.5-32B-Instruct`: `93.8%` F1 (`0/40` easy FP, `3/40` hard FP, `98.3%` valid JSON, `1.138s` avg).
- `Qwen2.5-72B-Instruct`: `97.4%` F1, `100.0%` precision, `95.0%` recall, `0/40` easy FP, `0/40` hard FP, `100.0%` valid JSON (`2.503s` avg).

The caveat matters: SpamAssassin captures early-2000s HTML and marketing noise well, not modern DMARC failures or OAuth consent phishing.

## Where the EVTX Verifier Falsely Flagged Real IOCs

I parsed 6 real `.evtx` files from `EVTX-ATTACK-SAMPLES`, asked `32B` and `72B` to generate structured Incident Reports, and checked every cited `EventID`, image, IP, and hostname back against the parsed records:

- **`Qwen2.5-32B`:** `6/6` valid JSON. Five captures hit `100.0%` citation grounding (`9/9`, `2/2`, `2/2`, `2/2`, `9/9`). On `DE_RDP_Tunnel_5156.evtx`, the verifier scored `60.0%` (`9/15`) and flagged `svchost.exe`, `lsass.exe`, `System`, `10.0.2.17`, `10.255.255.255`, and `127.0.0.2`.
- **Root cause (confirmed):** Those six values were real telemetry, not hallucinations. Windows Filtering Platform Event ID `5156` stores them under `Application`, `SourceAddress`, and `DestAddress`, while my verifier only indexed `Image` and `SourceIp`.
- **`Qwen2.5-72B`:** `4/6` valid JSON, with `100.0%` grounding on all four finished reports (`2/2`, `2/2`, `2/2`, `10/10`). The two largest captures hit the `max_tokens=1200` ceiling at `47.1s` and truncated mid-JSON.

## Why SigmaHQ Scored 0% Without Field Mapping

Testing 105 real `SigmaHQ` rules against flattened `OTRF` text plus `600` real `Loghub` noise logs returned `0.0%` across every tactic. Real community Sigma rules expect structured SIEM field names (via `pySigma` or Winlogbeat pipelines), not substring matching against flattened raw lines.

Among LLM-authored rules against real noise:

- `Qwen2.5-32B` reached `100.0%` F1 and `0.0%` FPR on `credential_access` (`T1003`), yet exploded to `91.7%` FPR on `execution` (`T1059`) and `59.2%` FPR on `discovery` (`T1087`).
- `Qwen2.5-72B` held `0.0%` FPR across all `600` real `Loghub` logs on every valid rule (`52.2%` F1 on `T1059` R1, `38.1%` on `T1547` R2).

## Systemic Fixes and Next Steps

1. **Normalize schemas before grading or scoring.** Index WFP `5156` fields (`Application`, `SourceAddress`, `DestAddress`) in `bench_evtx_ir.py` and run `SigmaHQ` rules through `pySigma` field mapping before treating `0%` as a detection miss.
2. **Size token budgets to capture length.** Raising `max_tokens` from `1200` to `2500` fixes the two `72B` EVTX JSON truncations.
3. **Move off single-line labels for real logs.** Window logs by SSH session or host process tree instead of classifying isolated `OpenSSH_2k.log` lines.
4. **Test fine-tuning against the real baseline.** The next experiment (`log-triage-lora-rocm`) trains a `bf16` LoRA adapter on `Qwen2.5-7B` (`$0.11/1k` logs) on a stratified 70/30 real split to measure whether it closes the gap to `72B` (`62.8%` F1, `$1.09/1k` logs).

Source, generated Sigma `.yml` rules, and EVTX Markdown reports live in [cygnus25/soc-realdata-rocm](https://github.com/cygnus25/soc-realdata-rocm).