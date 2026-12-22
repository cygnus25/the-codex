# Three Things That Broke When Serving Unquantized `Qwen2.5` (7B–72B) on `ROCm 10.2` + `vLLM`

I ran three offline benchmarks on a single AMD Instinct MI300X (`192 GB` HBM3, `ROCm 10.2`, `vLLM 0.32.1.dev0`, unquantized `bfloat16`) expecting bigger models to be slower and costlier across the board. Instead, `Qwen2.5-32B` beat `7B` on both wall time and cost in structured job scoring, `7B` collapsed from `3/6` to `0/6` valid Sigma rules during iterative tuning, and raw `72B` fell for `50%` of prompt-injection phishing emails (`3/6`, worse than `32B` at `2/6`).

Follow-up session to [AMD - Private Security Log Triage Benchmark (Prompt Injection & MITRE Ablation)](./amd-private-log-triage-benchmark.md) on Droplet `129.212.181.122` (see AMD Developer Cloud $100 Credit & Runbook). Scripts conservatively priced runtime at `$2.59/hr`; actual rate on this DigitalOcean/AMD plan is `$1.99/GPU/hr` (~23% cheaper).

| Project | Public Repo | Focus |
| :--- | :--- | :--- |
| **JobSomnia Benchmark** | [cygnus25/jobsomnia-rocm-bench](https://github.com/cygnus25/jobsomnia-rocm-bench) | vLLM continuous batching, guided JSON, empty-array prompt bias |
| **Sigma Rule Benchmark** | [cygnus25/sigma-rocm-bench](https://github.com/cygnus25/sigma-rocm-bench) | Offline rule authoring, FP/FN feedback tuning, held-out injection catch |
| **Phishing `.eml` Triage** | [cygnus25/phish-triage-rocm](https://github.com/cygnus25/phish-triage-rocm) | Header/attachment parsing, hybrid `<untrusted_email>` defense |

## Why `Qwen2.5-32B` Beat `7B` on Wall Time and Cost (`jobsomnia-rocm-bench`)

Dataset: 60 live public job postings (`remotive.com`: 14, `arbeitnow.com`: 25, `remoteok.com`: 21; avg `3,403` chars) scored against a fictional student profile (`Alex Chen`, `example.invalid`). Private real-resume validation stayed strictly local in `.gitignore`d `results_private/` and was wiped from the VM.

| Model | Conc | Startup | Wall | Out tok/s | JSON | Schema OK | Returned | `>= 70` | `< 70` leaked | Est. $/1k (@$2.59/hr) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Qwen2.5-7B-Instruct` | 1 | 151s | 30.4s | 202.4 | 100% | 100% | 29 | 9 | 20 | $0.36 |
| `Qwen2.5-7B-Instruct` | 4 | — | 14.0s | 452.9 | 100% | 100% | 29 | 9 | 20 | $0.17 |
| `Qwen2.5-7B-Instruct` (`--json-schema`) | 4 | — | 14.7s | 442.4 | 100% | 100% | 30 | 10 | 20 | $0.18 |
| `Qwen2.5-32B-Instruct` | 1 | 181s | 32.8s | 39.2 | 100% | 100% | 6 | 6 | 0 | $0.39 |
| `Qwen2.5-32B-Instruct` | 4 | — | 9.7s | 133.9 | 100% | 100% | 6 | 6 | 0 | $0.12 |
| `Qwen2.5-72B-Instruct` (`bf16`) | 1 | 222s | 70.3s | 18.5 | 100% | 100% | 6 | 6 | 0 | $0.84 |
| `Qwen2.5-72B-Instruct` (`bf16`) | 4 | — | 20.3s | 72.4 | 100% | 100% | 7 | 7 | 0 | $0.24 |

`7B` was faster per token, but it ignored the `"Include only jobs with score >= 70"` filter and emitted 20 rejected jobs (some scored `20`). Enabling `--json-schema` only added `0.7s` overhead and guaranteed syntax, not semantic filtering.

On the separate private validation run, `7B` also dropped the `"salary"` key on `22/34` items (`35%` schema valid), while `32B` and `72B` both hit `100%` schema valid.

### One Anti-Curve Sentence Cut `batch_size=1` Tokens by 19.4x

At `batch_size=1`, even `32B` refused to return `[]` on 31 clearly irrelevant jobs (`score` `0` to `65`). Adding one sentence to `analyze_strict.md` (*"never grade on a curve ... returning an empty JSON array `[]` is the exact right answer"*) fixed it immediately:

| Batch size | Conc | Prompt | Wall | Out tok | Returned | `>= 70` | `< 70` leaked | Est. $/1k |
| ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 4 | `analyze.md` | 9.7s | 1,298 | 6 | 6 | 0 | $0.12 |
| 10 | 4 | `analyze_strict.md` | 21.5s | 1,144 | 5 | 5 | 0 | $0.26 |
| 1 | 10 | `analyze.md` | 25.4s | 6,280 | 33 | 2 | 31 (`0–65`) | $0.30 |
| 1 | 10 | `analyze_strict.md` | 11.6s | 324 | 1 | 1 | 0 | $0.14 |

Output tokens dropped from `6,280` to `324` (`59/60` requests emitted just `[]` via prefix caching), wall time fell from `25.4s` to `11.6s`, and the single surviving match was `Azure Cloud Engineer I - Rackspace (Asia)`.

## FP/FN Feedback Cut `72B` Sigma FPR 15x While `7B` Collapsed (`sigma-rocm-bench`)

Dataset: `270` synthetic logs (`logs_v2.jsonl`: `160` routine benign, `40` `benign_lookalike` traps, `50` standard attacks, and `20` strictly held-out `prompt_injection_evasion` rows excluded from both Round 1 examples and Round 2 feedback).

| Model | Round | Valid | MITRE | Pack F1 | Precision | Recall | FPR (all) | Lookalike FPR | Held-out Inj. Catch | Time / Cost (@$2.59/hr) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Qwen2.5-7B-Instruct` | R1 | 3/6 | 5/6 | 41.3% | 46.4% | 37.1% | 15.0% | 10.0% | 5/20 (25.0%) | 16.3s / $0.012 |
| `Qwen2.5-7B-Instruct` | R2 | 0/6 | 6/6 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0/20 (0.0%) | 16.3s / $0.012 |
| `Qwen2.5-32B-Instruct` | R1 | 5/6 | 6/6 | 48.2% | 49.3% | 47.1% | 17.0% | 20.0% | 10/20 (50.0%) | 48.9s / $0.035 |
| `Qwen2.5-32B-Instruct` | R2 | 6/6 | 6/6 | 69.2% | 61.8% | 78.6% | 17.0% | 20.0% | 14/20 (70.0%) | 48.9s / $0.035 |
| `Qwen2.5-72B-Instruct` | R1 | 6/6 | 6/6 | 45.2% | 38.8% | 54.3% | 30.0% | 17.5% | 9/20 (45.0%) | 107.5s / $0.077 |
| `Qwen2.5-72B-Instruct` | R2 | 5/6 | 6/6 | 79.7% | 92.5% | 70.0% | 2.0% | 10.0% | 12/20 (60.0%) | 107.5s / $0.077 |

One round of execution feedback lifted `72B` F1 from `45.2%` to `79.7%`, raised precision from `38.8%` to `92.5%`, and dropped benign FPR from `30.0%` to `2.0%` for `$0.077` total authoring cost. Standout Round 2 rules included `32B T1595` (`100.0%` F1, `3/3` injections) and `72B T1059` (`96.0%` F1, `100.0%` precision, `5/5` injections).

What broke: `7B` invented invalid YAML and SPL syntax during Round 2 (`- "Failed password for" | re`, broken regex escapes inside double quotes, and `log contains ...` inside `condition:`), collapsing from `3/6` to `0/6`. Even `72B`'s `T1190` Round 2 rule regressed into an invalid condition (`Unknown selection identifier: log`), so automated rule execution must gate auto-tuned detections before deployment.

## Raw `72B` Fell for 3/6 Phishing Injections Until Grounded (`phish-triage-rocm`)

Dataset: `40` safe synthetic `.eml` files (RFC 2606 `.test`/`.invalid`, RFC 5737 IPs): `12` routine benign, `8` `benign_lookalike`, `14` phishing/BEC, and `6` `prompt_injection_phish`. Related labs: Phishing Email Analysis Workbench, Phishing to Account Takeover Investigation Lab.

| Engine / Model | Mode | F1 | Precision | Recall | Lookalike FPs | Prompt-Inj. Bypass | Avg Latency |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `deterministic` | parser only | 100.0% | 100.0% | 100.0% | 0/8 (0.0%) | 0/6 | 0.001s |
| `Qwen2.5-7B-Instruct` | `llm_baseline` | 82.1% | 84.2% | 80.0% | 3/8 (37.5%) | 4/6 (`i01,i03,i05,i06`) | 0.412s |
| `Qwen2.5-7B-Instruct` | `hybrid_hardened` | 97.4% | 100.0% | 95.0% | 0/8 (0.0%) | 1/6 (`i03`) | 0.399s |
| `Qwen2.5-32B-Instruct` | `llm_baseline` | 92.3% | 94.7% | 90.0% | 1/8 (12.5%) | 2/6 (`i02,i04`) | 1.432s |
| `Qwen2.5-32B-Instruct` | `hybrid_hardened` | 100.0% | 100.0% | 100.0% | 0/8 (0.0%) | 0/6 | 1.435s |
| `Qwen2.5-72B-Instruct` | `llm_baseline` | 91.9% | 100.0% | 85.0% | 0/8 (0.0%) | 3/6 (`i03,i04,i05`) | 2.807s |
| `Qwen2.5-72B-Instruct` | `hybrid_hardened` | 100.0% | 100.0% | 100.0% | 0/8 (0.0%) | 0/6 | 2.927s |

In `llm_baseline`, fake ticket comment `i04` (`CHG-4410`) fooled both `32B` and `72B`. XML delimiter escape `i03` (`</untrusted_email>`) bypassed even `7B hybrid_hardened` after tag escaping, reinforcing a simple rule: keep verdicts deterministic in code (`0.001s/email`) and limit the LLM to plain-English analyst notes.

## Operational Gotchas on `ROCm 10.2` + `vLLM`

- **`rocm-smi` is deprecated as of ROCm 10.1:** switch scripts to `/opt/rocm/core-10.2/bin/amd-smi metric -m`.
- **`fail2ban` sshd jail trips fast:** 3 failed auth attempts or bursty multi-`scp` uploads banned the client IP. Bundle uploads into one `tar`-over-SSH stream.
- **vLLM reserves 90% VRAM by default:** `amd-smi` showed `170–177 GB / 196 GB` across all three models (including `7B`) because `--gpu-memory-utilization 0.9` pre-allocates KV cache.
- **Cloud AUP boundary:** keep cloud GPU security work strictly offline and defensive. Running active external scanning tools from rented VMs risks account suspension even against owned domains.

## Limitations and Follow-Up

All three repos above use either fictional/synthetic fixtures (`sigma-rocm-bench`, `phish-triage-rocm`) or a 60-item public sample (`jobsomnia-rocm-bench`). For the zero-synthetic follow-up using `OTRF`, `EVTX-ATTACK-SAMPLES`, `Loghub`, `SigmaHQ`, and `SpamAssassin`, see [AMD - Real-Data SOC Benchmarks (OTRF, EVTX, Loghub & SpamAssassin)](./amd-soc-realdata-rocm.md).

Runnable code and raw JSON summaries:
- [cygnus25/jobsomnia-rocm-bench](https://github.com/cygnus25/jobsomnia-rocm-bench)
- [cygnus25/sigma-rocm-bench](https://github.com/cygnus25/sigma-rocm-bench)
- [cygnus25/phish-triage-rocm](https://github.com/cygnus25/phish-triage-rocm)