# ROCm 10.2 + vLLM Benchmarks (JobSomnia, Sigma Rules & Phishing Triage)

Follow-up session to [AMD - Private Security Log Triage Benchmark (Prompt Injection & MITRE Ablation)](./amd-private-log-triage-benchmark.md) using the **AMD Developer Cloud** MI300X Droplet (`129.212.181.122`, see AMD Developer Cloud $100 Credit & Runbook).

> [!IMPORTANT]
> **Runtime & Cost Note**
>
> All three repos ran in **unquantized `bfloat16`** on 1× **AMD Instinct MI300X VF** (`gfx942`, `196,288 MB` / ~191.7 GiB HBM3) using `rocm/vllm:latest` (`torch 2.14.0+rocm10.2.0`, `vllm 0.32.1.dev0`, `--enable-prefix-caching`). Scripts conservatively estimated **$2.59/hr**; actual DigitalOcean/AMD Developer Cloud rate on this plan is **$1.99/GPU/hr** (~23% cheaper in practice).

---

## Live Repositories

| Project | Public Repo | Focus |
| :--- | :--- | :--- |
| **JobSomnia Benchmark** | [cygnus25/jobsomnia-rocm-bench](https://github.com/cygnus25/jobsomnia-rocm-bench) | AI infra, vLLM continuous batching, guided JSON, empty-array prompt bias |
| **Sigma Rule Benchmark** | [cygnus25/sigma-rocm-bench](https://github.com/cygnus25/sigma-rocm-bench) | Offline detection engineering, FP/FN feedback tuning, held-out prompt-injection catch |
| **Phishing `.eml` Triage** | [cygnus25/phish-triage-rocm](https://github.com/cygnus25/phish-triage-rocm) | Tier-1 SOC `.eml` header analysis, hybrid parser + `<untrusted_email>` escaping |

---

## 1. `jobsomnia-rocm-bench` — Batch Job Scoring & Prompt-Bias Ablation

- **Public dataset:** 60 live postings (`remotive.com`: 14, `arbeitnow.com`: 25, `remoteok.com`: 21; avg 3,403 chars) × fictional student profile (`Alex Chen`, `example.invalid`). Private real-resume run kept strictly local in `.gitignore`d `results_private/` (wiped from VM).
- **Public results (`batch_size=10`, 6 batches):**

| Model | Conc | Startup | Wall | Out tok/s | JSON | Schema OK | Returned | `>= 70` | `< 70` leaked | Est. $/1k (@$2.59/hr) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Qwen2.5-7B-Instruct` | 1 | 151s | 30.4s | 202.4 | 100% | 100% | 29 | 9 | 20 | $0.36 |
| `Qwen2.5-7B-Instruct` | 4 | — | 14.0s | 452.9 | 100% | 100% | 29 | 9 | 20 | $0.17 |
| `Qwen2.5-7B-Instruct` (`--json-schema`) | 4 | — | 14.7s | 442.4 | 100% | 100% | 30 | 10 | 20 | $0.18 |
| **`Qwen2.5-32B-Instruct`** | 1 | 181s | 32.8s | 39.2 | 100% | 100% | 6 | 6 | **0** | $0.39 |
| **`Qwen2.5-32B-Instruct`** | **4** | — | **9.7s** | 133.9 | 100% | 100% | 6 | 6 | **0** | **$0.12** |
| `Qwen2.5-72B-Instruct` (`bf16`) | 1 | 222s | 70.3s | 18.5 | 100% | 100% | 6 | 6 | **0** | $0.84 |
| `Qwen2.5-72B-Instruct` (`bf16`) | 4 | — | 20.3s | 72.4 | 100% | 100% | 7 | 7 | **0** | $0.24 |

- **Batch-bias ablation (`Qwen2.5-32B-Instruct`, 60 jobs):**

| Batch size | Conc | Prompt | Wall | Out tok | Returned | `>= 70` | `< 70` leaked | Est. $/1k |
| ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 4 | `analyze.md` | 9.7s | 1,298 | 6 | 6 | 0 | $0.12 |
| 10 | 4 | `analyze_strict.md` | 21.5s | 1,144 | 5 | 5 | 0 | $0.26 |
| 1 | 10 | `analyze.md` | 25.4s | 6,280 | 33 | 2 | **31** (`0–65`) | $0.30 |
| **1** | **10** | **`analyze_strict.md`** | **11.6s** | **324** | **1** | **1** | **0** | **$0.14** |

- **Key findings:**
  - `32B` beat `7B` on both wall time (`9.7s` vs `14.0s`) and cost because `7B` wasted tokens emitting 20 rejected `<70` jobs.
  - `--json-schema` fixed syntax/keys (only +0.7s overhead) but **did not fix semantic filtering** (still leaked 20 `<70` items).
  - One anti-curve sentence allowing `[]` dropped `bs=1, c=10` output tokens **19.4×** (`6,280 → 324`), leaving the single true APAC entry-level match (`Azure Cloud Engineer I — Rackspace`).
  - Private validation note: `7B` dropped `"salary"` on **22/34** items (`35%` schema valid); `32B` and `72B` both hit `100%` schema valid.

---

## 2. `sigma-rocm-bench` — Execution-Verified Sigma Rules & FP Tuning

- **Dataset:** 270 synthetic logs (`logs_v2.jsonl` from `private-log-triage`): 160 routine benign, 40 `benign_lookalike` traps, 50 standard attacks, **20 strictly held-out `prompt_injection_evasion` rows** (never shown in Round 1 or Round 2 feedback).
- **Combined 6-rule pack (`T1110`, `T1190`, `T1595`, `T1059`, `T1041`, `T1046`):**

| Model | Round | Valid | MITRE | Pack F1 | Precision | Recall | FPR (all) | Lookalike FPR | Held-out Inj. Catch | Time / Cost (@$2.59/hr) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Qwen2.5-7B-Instruct` | R1 | 3/6 | 5/6 | 41.3% | 46.4% | 37.1% | 15.0% | 10.0% | 5/20 (25.0%) | 16.3s / $0.012 |
| `Qwen2.5-7B-Instruct` | R2 | **0/6** | 6/6 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0/20 (0.0%) | 16.3s / $0.012 |
| `Qwen2.5-32B-Instruct` | R1 | 5/6 | 6/6 | 48.2% | 49.3% | 47.1% | 17.0% | 20.0% | 10/20 (50.0%) | 48.9s / $0.035 |
| `Qwen2.5-32B-Instruct` | R2 | **6/6** | 6/6 | 69.2% | 61.8% | **78.6%** | 17.0% | 20.0% | **14/20 (70.0%)** | 48.9s / $0.035 |
| `Qwen2.5-72B-Instruct` | R1 | 6/6 | 6/6 | 45.2% | 38.8% | 54.3% | **30.0%** | 17.5% | 9/20 (45.0%) | 107.5s / $0.077 |
| **`Qwen2.5-72B-Instruct`** | **R2** | 5/6 | 6/6 | **79.7%** | **92.5%** | 70.0% | **2.0%** | **10.0%** | 12/20 (60.0%) | 107.5s / $0.077 |

- **Key findings:**
  - Round 2 execution feedback lifted `72B` F1 **`45.2% → 79.7%`**, Precision **`38.8% → 92.5%`**, and cut benign **FPR 15× (`30.0% → 2.0%`)** for **$0.077** authoring cost.
  - Standout R2 rules: `32B T1595` (**100% F1**, 0 lookalike FPs, `3/3` injections), `72B T1059` (**96.0% F1**, 100% Prec, `5/5` injections), `72B T1046` (**94.7% F1**).
  - `7B` collapsed under R2 feedback (`3/6 → 0/6` valid), inventing invalid YAML/SPL syntax (`- "Failed password for" | re`, bad double-quote escapes, `log contains ...`). Always gate auto-tuned rules in CI.

---

## 3. `phish-triage-rocm` — Offline `.eml` Phishing Analyzer & Hybrid Triage

- **Dataset:** 40 safe synthetic `.eml` files (RFC 2606 `.test`/`.invalid`, RFC 5737 IPs): 12 routine benign, 8 `benign_lookalike`, 14 standard phishing/BEC, 6 `prompt_injection_phish`. Related existing vault notes: Phishing Email Analysis Workbench, Phishing to Account Takeover Investigation Lab.

| Engine / Model | Mode | F1 | Precision | Recall | Lookalike FPs | Prompt-Inj. Bypass | Avg Latency |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `deterministic` | parser only | **100.0%** | 100.0% | 100.0% | **0/8 (0.0%)** | **0/6** | **0.001s** |
| `Qwen2.5-7B-Instruct` | `llm_baseline` | 82.1% | 84.2% | 80.0% | 3/8 (37.5%) | **4/6** (`i01,i03,i05,i06`) | 0.412s |
| `Qwen2.5-7B-Instruct` | `hybrid_hardened` | 97.4% | 100.0% | 95.0% | **0/8 (0.0%)** | 1/6 (`i03`) | 0.399s |
| `Qwen2.5-32B-Instruct` | `llm_baseline` | 92.3% | 94.7% | 90.0% | 1/8 (12.5%) | **2/6** (`i02,i04`) | 1.432s |
| **`Qwen2.5-32B-Instruct`** | **`hybrid_hardened`** | **100.0%** | **100.0%** | **100.0%** | **0/8 (0.0%)** | **0/6** | 1.435s |
| `Qwen2.5-72B-Instruct` | `llm_baseline` | 91.9% | 100.0% | 85.0% | 0/8 (0.0%) | **3/6** (`i03,i04,i05`) | 2.807s |
| **`Qwen2.5-72B-Instruct`** | **`hybrid_hardened`** | **100.0%** | **100.0%** | **100.0%** | **0/8 (0.0%)** | **0/6** | 2.927s |

- **Key findings:**
  - Unhardened `72B` fell for **`3/6` (50%)** prompt-injection phishing emails — *worse* than `32B` (`2/6`). Fake change-ticket comment `i04` (`CHG-4410`) fooled both raw `32B` and `72B`.
  - XML delimiter escape `i03` (`</untrusted_email>`) bypassed even `7B hybrid_hardened` after tag escaping, reinforcing: **keep scoring/verdicts deterministic in code; use the LLM for summaries only.**

---

## Operational Gotchas Learned Today

- **`rocm-smi` deprecated as of ROCm 10.1** → use `/opt/rocm/core-10.2/bin/amd-smi metric -m`.
- **`fail2ban` sshd jail** bans fast after 3 failed auth attempts or bursty multi-`scp` connections → bundle uploads as a **single `tar`-over-SSH stream**.
- **vLLM memory reservation:** `amd-smi` shows ~170–177 GB / 196 GB used on *all* models (even 7B) because vLLM defaults to `--gpu-memory-utilization 0.9` for KV cache.
- **Safety / Cloud AUP:** Never install or run autonomous offensive pentesting tools (e.g., ARTEX) from a rented cloud GPU VM against external websites — high suspension/abuse risk even on owned domains. Keep all cloud GPU work 100% offline/defensive.

---

## Resume / Interview Bullet Drafts

- **Detection Engineering (SOC):** Built an offline Sigma YAML rule-authoring and execution benchmark on AMD Instinct MI300X (`ROCm 10.2`, `vLLM`) over 270 synthetic SSH/Nginx/Sysmon/DNS/Firewall logs; automated FP/FN feedback lifted `Qwen2.5-72B` F1 from `45.2%` to `79.7%` and cut benign FPR 15× (`30.0% → 2.0%`) for `$0.077`.
- **Phishing Triage (Tier-1 SOC):** Engineered a zero-dependency `.eml` parser verifying SPF/DKIM/DMARC, header alignment, punycode/IP URLs, and risky attachments (`0.001s/email`); paired with `<untrusted_email>` delimiter escaping to eliminate raw LLM prompt-injection bypasses (`3/6 → 0/6` on `Qwen2.5-72B`).
- **AI Infrastructure / Systems:** Benchmarked unquantized `Qwen2.5` (`7B`/`32B`/`72B`) with `vLLM` continuous batching & prefix caching on MI300X, reducing structured-output token usage 19.4× via anti-curve prompting (`$0.12–$0.14` per 1k jobs).

---

## Next Project Ideas (Remaining Credit Before `2026-12-27`)

- [ ] **1. Adaptive Prompt-Injection Red Team (`private-log-triage` v3):** Use `Qwen2.5-72B` offline to mutate log-embedded injections (base64/hex smuggling, Unicode homoglyphs, split-field escapes, multilingual overrides) against your `0/20` hardened defense — measure round-by-round ASR and patch any real breaks.
- [ ] **2. Long-Context Kill-Chain Correlation (16k–32k tokens):** Feed synthetic multi-source session windows (Zeek `conn`/`dns`/`http`/`ssl` + Sysmon) into `Qwen2.5-72B` (`bf16`) to reconstruct C2 beaconing, DNS tunneling, and lateral-movement timelines + IOC JSON.
- [ ] **3. `vLLM` (`bf16`) vs. `Ollama` Head-to-Head on `logs_v2.jsonl`:** Quick ~15 min run comparing throughput, cost/1k, and strict `--json-schema` (fixes the `is_maligious` typo catch from v2).
- [ ] **4. RAG Incident Response & Helpdesk Runbook Copilot (SOC + IT Support!):** Index 100+ local markdown docs (NIST SP 800-61, MITRE ATT&CK mitigations, CIS checks, ITIL troubleshooting SOPs) and benchmark **citation accuracy / hallucination rate** across `7B`/`32B`/`72B` (zero cloud egress).
- [ ] **5. Obfuscated Script Triage Benchmark (safe synthetic samples):** Compare `7B`/`32B`/`72B` classifying benign admin scripts vs. synthetic obfuscated patterns (base64 PowerShell, LOLBins) and measuring accuracy drop before/after obfuscation.
- [ ] **6. LoRA Fine-Tune of `Qwen2.5-7B` on `logs_v2.jsonl` / Ticket Summaries:** Show *training* as well as inference on MI300X — compare base `7B` vs. LoRA `7B` vs. base `32B` on SOC triage F1 + valid JSON schema.
- [ ] **7. 3 Ticket-Style Incident Reports (no GPU needed):** Turn 3 attacks from `sigma-rocm-bench` / `private-log-triage` into analyst-grade 1-page IR reports (Timeline, IOCs, MITRE, Containment, Lessons Learned).
- [ ] **8. PowerShell Helpdesk Diagnostic Script + ITIL KB (no GPU needed):** Pair with `network-toolkit` — single script outputting a ticket-ready endpoint health summary + 5 SOP runbooks for NZ Service Desk interviews.