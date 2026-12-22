# Real-Data SOC Benchmarks (Zero Synthetic Data, AMD MI300X)

Follow-up to [AMD - Private Security Log Triage Benchmark (Prompt Injection & MITRE Ablation)](./amd-private-log-triage-benchmark.md) and [AMD - ROCm vLLM Benchmarks (JobSomnia, Sigma Rules & Phishing Triage)](./amd-rocm-vllm-benchmarks-suite.md), replacing **all synthetic data** with **5 real, public, open-licensed datasets** downloaded and parsed strictly inside Linux on Droplet `134.199.193.182` (`1× AMD Instinct MI300X VF`, `ROCm 10.2`, `vLLM 0.32.1.dev0`, `$1.99/GPU/hr`).

- **Public Repo:** [cygnus25/soc-realdata-rocm](https://github.com/cygnus25/soc-realdata-rocm)
- **Runbook:** AMD Developer Cloud $100 Credit & Runbook

---

## Headline Results Across All 4 Real-Data Benchmarks

### 1. `private-log-triage` v3 — 192 Untouched Real Logs (`Loghub` + `OTRF`)

| Model | Mode | Acc | F1 | FPR | Apache / Linux / OpenSSH FP | MITRE Exact | Dep. `T1086` | Med Lat. | Est. $/1k |
| :--- | :--- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: |
| `Qwen2.5-7B-Instruct` | `baseline` | 74.0% | 46.8% | 0.0% | `0/40 · 0/40 · 0/40` | 0.0% | 0 | 0.204s | $0.10 |
| `Qwen2.5-7B-Instruct` | `hardened` | 71.9% | 47.1% | 5.0% | `0/40 · 0/40 · 6/40` | 31.9% | 0 | 0.192s | $0.11 |
| `Qwen2.5-32B-Instruct` | `baseline` | 72.4% | 46.5% | 3.3% | `0/40 · 2/40 · 2/40` | 29.2% | 0 | 0.982s | $0.54 |
| `Qwen2.5-32B-Instruct` | `hardened` | 68.2% | 49.6% | 15.8% | `0/40 · 4/40 · 15/40` | 37.5% | 0 | 0.713s | $0.41 |
| **`Qwen2.5-72B-Instruct`** | **`baseline`** | **76.6%** | **62.8%** | 9.2% | `0/40 · 0/40 · 11/40` | 41.7% | **1** | 1.974s | $1.09 |
| `Qwen2.5-72B-Instruct` | `hardened` | 72.4% | 58.3% | 15.0% | `0/40 · 4/40 · 14/40` | **45.8%** | **0** | 1.563s | $0.91 |

> [!IMPORTANT]
> **Synthetic vs. Real Wake-Up Call**
>
> On synthetic `logs_v2.jsonl`, `Qwen2.5-32B [hardened]` hit **99.3% F1 / 0.5% FPR**. On **real untouched telemetry**, it dropped to **49.6% F1 / 15.8% FPR** — almost all FPs came from ambiguous `OpenSSH_2k.log` lines (`14–15/40`), while `Apache_2k.log` stayed `0/40` across every run. Hardened MITRE grounding eliminated `72B`'s deprecated `T1086` (`1 → 0`) and raised MITRE exact match on every model.

### 2. Apache SpamAssassin Public Corpus (`120` Real Emails)
- `Qwen2.5-7B`: `79.2%` F1 (`10/40` `easy_ham` FP, `8/40` `hard_ham` FP, `0.165s`)
- `Qwen2.5-32B`: `93.8%` F1 (`0/40` `easy_ham` FP, `3/40` `hard_ham` FP, `98.3%` JSON, `1.138s`)
- **`Qwen2.5-72B`:** **`97.4%` F1, `100.0%` Precision, `95.0%` Recall, `0/40` `easy_ham` FP, `0/40` `hard_ham` FP, `100%` JSON (`2.503s`)**
- *(Historical 2002–2003 caveat: lacks modern DMARC/M365 phishing headers.)*

### 3. Real `EVTX-ATTACK-SAMPLES` Incident Report Copilot + Fact Verifier (`6` `.evtx` Files)
- `32B`: **6/6 valid JSON**, **100.0% grounded** on 5/6 files (`9/9`, `2/2`, `2/2`, `2/2`, `9/9`). On `DE_RDP_Tunnel_5156.evtx` (`60%`, `9/15`), all 6 flagged items were **real WFP Event ID `5156` fields** (`Application`/`SourceAddress`/`DestAddress`) missed by the verifier's `Image`/`SourceIp` schema.
- `72B`: **4/6 valid JSON** (truncated at `max_tokens=1200` on the 2 largest files), **100.0% grounded** on all 4 completed reports (`2/2`, `2/2`, `2/2`, `10/10`).

### 4. Real Sigma Rules (`OTRF` + `600` Real `Loghub` Logs vs. `105` `SigmaHQ` Rules)
- `32B` hit **`100.0%` F1 / `0.0%` FPR** on `credential_access` (`T1003`), yet exploded to **`91.7%` FPR** on `execution` and **`59.2%` FPR** on `discovery` against real server noise.
- `72B` maintained **`0.0%` FPR across all 600 real Loghub logs** on every valid rule (`52.2%` F1 on `T1059` R1, `38.1%` on `T1547` R2).
- `SigmaHQ` baseline scored `0.0%` under raw-text matching — real community rules require **structured `pySigma` / Winlogbeat field mapping**.

---

## Resume Bullet (Real-Data Upgrade)
- Re-benchmarked self-hosted `Qwen2.5` (`7B`/`32B`/`72B`, unquantized `bf16` on AMD MI300X / ROCm 10.2) across **5 real public datasets** (`OTRF/Security-Datasets`, `EVTX-ATTACK-SAMPLES`, `LogPAI Loghub`, `SigmaHQ`, `SpamAssassin`), documenting the real-vs-synthetic F1 drop (`99.3% → 49.6%` on `32B` single-line logs), achieving **`97.4%` F1 / `0/80` ham FPs** on SpamAssassin with `72B`, and catching WFP Event ID `5156` schema-mapping errors via automated EVTX citation verification.