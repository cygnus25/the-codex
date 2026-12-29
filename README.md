<p align="center">
  <a href="https://cygnus25.github.io/the-codex/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/readme-banner-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="assets/readme-banner-light.svg" />
      <img alt="The Codex — Purple-Team Field Notes & Lab Archive · Auckland NZ" src="assets/readme-banner-dark.svg" width="960" />
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://cygnus25.github.io/the-codex/">
    <img src="https://img.shields.io/badge/LIVE_SITE-The_Codex-0a0a0a?style=flat-square&labelColor=121210" alt="Live Site — The Codex" />
  </a>
  <a href="https://github.com/cygnus25/the-codex">
    <img src="https://img.shields.io/badge/REPO-cygnus25%2Fthe--codex-0a0a0a?style=flat-square&labelColor=121210" alt="Repository cygnus25/the-codex" />
  </a>
  <a href="https://github.com/cygnus25">
    <img src="https://img.shields.io/badge/PROFILE-@cygnus25-0a0a0a?style=flat-square&labelColor=121210" alt="Profile @cygnus25" />
  </a>
</p>

**The Codex** is a purple-team field archive maintained from **Auckland NZ** — pairing offensive TryHackMe attack chains with SOC detection logic, alert triage, **OWASP / CWE / MITRE ATT&CK** mapping, and concrete defender hardening.

---

## Start Here — Featured Write-Ups

| Focus | Room / Report | Why It Matters | Read |
| :--- | :--- | :--- | :--- |
| **AI / ML Postmortem** | **LoRA Shortcut Leak on Real SOC Logs** | Caught a `Source:` metadata leak behind a `100.0%` F1 fine-tune; removing it and splitting by `.zip` dropped MITRE exact match to `39.4%` | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/amd-lora-shortcut-leak-postmortem) · [Markdown](soc-blue-team/amd-lora-shortcut-leak-postmortem.md) |
| **SOC / Real Data** | **Real-Data SOC Benchmarks (MI300X)** | Zero-synthetic evaluation across OTRF, EVTX, Loghub, SigmaHQ, and SpamAssassin showing why synthetic `99.3%` F1 dropped to `49.6%` on messy real logs | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/amd-soc-realdata-rocm) · [Markdown](soc-blue-team/amd-soc-realdata-rocm.md) |
| **Linux PrivEsc** | **Top of the Stairs (`CVE-2025-32463`)** | Vertical privilege escalation on `techo-relay` exploiting `sudo 1.9.15p5` `--chroot` / `nsswitch.conf` loading with zero sudoers permissions | [Live](https://cygnus25.github.io/the-codex/#web/thm-advent-of-cyber-day-21) · [Markdown](web/thm-advent-of-cyber-day-21.md) |
| **SOC / Blue Team** | **Wareville Watch (SIEM & Alert Triage)** | Separates benign scheduled checks from real leads using timeline analysis and evidence-only L1 shift hand-offs | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-wareville-watch) · [Markdown](soc-blue-team/thm-wareville-watch.md) |

---

## Write-Up Index

<!-- AUTO-INDEX:START -->

### AI Security & AMD MI300X Benchmarks

| Lab / Room | Platform | Key Techniques | Frameworks / Focus | Write-Up |
| :--- | :--- | :--- | :--- | :--- |
| **Indirect Prompt Injection Harness on MI300X (Qwen2.5 7B & 32B)** | AMD Developer Cloud | Tested 30 indirect prompt-injection payloads + 6 benign controls against unquantized Qwen2.5 (7B & 32B) via vLLM on AMD MI300X. Prompt hardening cut 32B bypasses to 2/30 (still leaking Day 22's payload) but barely moved 7B (90.0% to 83.3%); architectural gating hit 0/30 exfiltration with 0/6 benign FPR. | LLM01 · LLM06 · ROCm 10.2 · vLLM | [Live](https://cygnus25.github.io/the-codex/#osint-ai/amd-indirect-prompt-injection-harness) · [MD](osint-ai/amd-indirect-prompt-injection-harness.md) |
| **Proving the Windows-vs-Linux Shortcut in SOC LoRA (v3 and v3.1)** | AMD Developer Cloud | Re-testing our audited v2 LoRA on real benign Windows 2022 AD Sysmon logs produced 350/350 false positives (100.0% FPR). Adding host-OS-disjoint Win10 benign telemetry, scrubbing hostnames, and matching EventIDs strictly across all splits reached 89.6% F1 at 2.04% FPR on unseen Windows captures. | T1110 | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/amd-lora-windows-shortcut-v3) · [MD](soc-blue-team/amd-lora-windows-shortcut-v3.md) |
| **Verifiable-Reward GRPO for Sigma Rules (pySigma, Cold-Start Collapse, and Reward Hacking)** | AMD Developer Cloud | Training Qwen2.5-3B/7B and Foundation-Sec-8B with GRPO against a deterministic pySigma + SQLite verifier on real Windows telemetry beat unquantized Qwen2.5-72B on strict schema compliance (96.4% vs. 71.4%) for under $0.40, while exposing a UUIDv4 cold-start collapse on 3B and two reward hacks mid-training. | amd · rocm · grpo | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/amd-sigma-rlvr-grpo-postmortem) · [MD](soc-blue-team/amd-sigma-rlvr-grpo-postmortem.md) |
| **Advent of Cyber Day 22: Booby-Trapped Invite (Indirect Prompt Injection)** | TryHackMe | Bypassing a scheduling agent's direct prompt-injection refusal by hiding an instruction inside a calendar event description, triggering automated location exfiltration to mcskidy@tbfc.com during summarization. | LLM01 · LLM06 | [Live](https://cygnus25.github.io/the-codex/#osint-ai/thm-advent-of-cyber-day-22) · [MD](osint-ai/thm-advent-of-cyber-day-22.md) |
| **LoRA Fine-Tuning Postmortem on Real SOC Logs (Shortcut Leak vs. Unseen Captures)** | AMD Developer Cloud | Fine-tuning Qwen2.5-7B-Instruct in native bfloat16 on AMD MI300X hit 100.0% F1 and 100.0% MITRE exact in 84.7s because a Source header leaked the label. Removing it and splitting OTRF by zip dropped MITRE exact to 39.4% and exposed a Windows-vs-Linux format confounder. | amd · rocm · lora | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/amd-lora-shortcut-leak-postmortem) · [MD](soc-blue-team/amd-lora-shortcut-leak-postmortem.md) |
| **Open-Source Image & Video Generation on AMD MI300X (ROCm 10.2)** | AMD Developer Cloud | Ran SDXL, Wan2.1-T2V-1.3B, LTX-Video, and CogVideoX-5b in native bfloat16 on 1x AMD Instinct MI300X (ROCm 10.2), hitting 2.02s/image on SDXL, 11.95s on Wan2.1, and isolating a protobuf 7.x SentencePiece bug that broke both T5-backed video models. | amd · rocm · mi300x | [Live](https://cygnus25.github.io/the-codex/#osint-ai/amd-rocm-image-video-bench) · [MD](osint-ai/amd-rocm-image-video-bench.md) |
| **Real-Data SOC Benchmarks (OTRF, EVTX, Loghub, SigmaHQ & SpamAssassin)** | AMD Developer Cloud | Zero-synthetic evaluation of unquantized Qwen2.5 (7B/32B/72B) via vLLM on AMD MI300X across 5 real public security datasets, exposing why synthetic 99% F1 dropped to 49.6% on messy real telemetry. | T1110 · T1003 · T1059 · T1021 | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/amd-soc-realdata-rocm) · [MD](soc-blue-team/amd-soc-realdata-rocm.md) |
| **Private Security Log Triage Benchmark (AMD MI300X)** | AMD Developer Cloud | Ran 3,840 offline evaluations across 6 open-weight LLMs (7B-72B) with log-embedded prompt-injection tests, MITRE ATT&CK grounding ablations, and strict JSON schema auditing. | T1041 · T1046 · T1086 · T1059.001 | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/amd-private-log-triage-benchmark) · [MD](soc-blue-team/amd-private-log-triage-benchmark.md) |
| **ROCm 10.2 + vLLM Benchmarks (JobSomnia, Sigma Rules & Phishing Triage)** | AMD Developer Cloud | Three unquantized (bfloat16) Qwen2.5 (7B/32B/72B) benchmarks run via vLLM 0.32.1 on 1x AMD Instinct MI300X (192 GB HBM3, ROCm 10.2), covering batch job scoring, execution-verified Sigma YAML rule tuning, and offline phishing .eml hybrid triage. | T1595 · T1059 · T1190 | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/amd-rocm-vllm-benchmarks-suite) · [MD](soc-blue-team/amd-rocm-vllm-benchmarks-suite.md) |
| **Advent of Cyber (Day 11): Say the Magic Words (Direct Prompt Injection)** | TryHackMe | Probing WarevilleBot demonstrates why LLMs cannot enforce security boundaries through system-prompt wording alone. Because [SYSTEM] instructions an... | ai-security · prompt-injection · llm | [Live](https://cygnus25.github.io/the-codex/#osint-ai/thm-advent-of-cyber-day-11) · [MD](osint-ai/thm-advent-of-cyber-day-11.md) |
| **The Concierge Knows Too Much: VERA Prompt Injection** | TryHackMe | LLM prompt injection, persona/VIP identity spoofing, system prompt leakage | OWASP LLM Top 10 (`LLM01`, `LLM02`, `LLM07`) | [Live](https://cygnus25.github.io/the-codex/#osint-ai/thm-the-concierge-knows-too-much) · [MD](osint-ai/thm-the-concierge-knows-too-much.md) |
| **Advent of Cyber (Day 6): LLMs, Next-Token Prediction & AI Triage** | TryHackMe | To understand how attackers generated hundreds of hyper-personalized phishing emails in a single morning, McSkidy examines Large Language Models (L... | ai-security · llm · phishing | [Live](https://cygnus25.github.io/the-codex/#osint-ai/thm-advent-of-cyber-day-6) · [MD](osint-ai/thm-advent-of-cyber-day-6.md) |

### Blue Team, SOC & Incident Forensics

| Lab / Room | Platform | Key Techniques | Standards / References | Write-Up |
| :--- | :--- | :--- | :--- | :--- |
| **AI Forensics (Scikit-Learn Log & File Anomaly Triage)** | TryHackMe | Investigated a simulated corporate espionage breach at RobbCo by pairing scikit-learn log classification and file anomaly detection with manual artefact validation to trace phishing initial access, SSH key escalation, disguised persistence, and Base64-staged source code theft. | T1566.001 · T1078 · T1098.004 · T1036 | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-ai-forensics) · [MD](soc-blue-team/thm-ai-forensics.md) |
| **Advent of Cyber Day 23: IAM Home Alone (AWS Role Chaining)** | TryHackMe | Chaining sts:AssumeRole from a temporary IAM user through PowerPlantAuditRole into S3, retrieving a plaintext password and second role name, then assuming PowerPlantOpsRole to invoke the PowerPlantUnlock Lambda function. | AWS IAM · STS AssumeRole · S3 · Lambda | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-advent-of-cyber-day-23) · [MD](soc-blue-team/thm-advent-of-cyber-day-23.md) |
| **Advent of Cyber (Day 18): Homemade (Living Off the Land & Sysmon)** | TryHackMe | Reconstructed a multi-stage Living Off the Land (LOTL) intrusion on WAREVILLE-DSKTP-007 using Sysmon Event IDs 1, 3, and 11 with zero antivirus ale... | lotl · lolbins · sysmon | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-advent-of-cyber-day-18) · [MD](soc-blue-team/thm-advent-of-cyber-day-18.md) |
| **Advent of Cyber (Day 17): Digital Forensics & Magic Bytes** | TryHackMe | Recovered a corrupted evidence file (griddump) left behind by the GET Bandits by identifying its JFIF / Exif markers with xxd, restoring its wiped... | digital-forensics · exif · steganography | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-advent-of-cyber-day-17) · [MD](soc-blue-team/thm-advent-of-cyber-day-17.md) |
| **Wareville SSH Brute Force (Auth Log Forensics)** | TryHackMe | Investigating /var/log/auth.log.1 on the compromised Wareville host (cort-srv) revealed a high-velocity SSH brute-force attack from 192.168.130.54... | ssh · brute-force · hydra | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-wareville-ssh-brute-force) · [MD](soc-blue-team/thm-wareville-ssh-brute-force.md) |
| **Blackout: Wireshark & PCAP Analysis** | TryHackMe | HTTP display filtering, Base64 Basic Auth decoding, `User-Agent` pivoting, Follow HTTP Stream | Network Forensics · CWE-319 / CWE-522 | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-blackout-wireshark) · [MD](soc-blue-team/thm-blackout-wireshark.md) |
| **Advent of Cyber Day 14: Info Stealers & Browser Passwords** | TryHackMe | Malware triage, browser credential store dumping (DPAPI/keyring) vs. locked `.kdbx` vault | MITRE ATT&CK `T1555.003` · CWE-522 | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-info-stealers) · [MD](soc-blue-team/thm-info-stealers.md) |
| **Wareville Watch: SOC, SIEM & Alert Triage** | TryHackMe | Host vs. network logs, SIEM detection rules, Event → Alert → Incident funnel, timeline triage, evidence-only shift hand-off | NIST SP 800-61 Rev. 3 · NIST SP 800-92 · MITRE SOC Strategies | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-wareville-watch) · [MD](soc-blue-team/thm-wareville-watch.md) |
| **Advent of Cyber (Day 4): Linux Fundamentals & Service Triage** | TryHackMe | While inventorying the Wareville Data Centre, McSkidy discovers a forgotten Ubuntu 24.04.4 LTS test server (ECTO1-WEB) running unattended for over... | linux · bash · systemd | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-advent-of-cyber-day-4) · [MD](soc-blue-team/thm-advent-of-cyber-day-4.md) |
| **Advent of Cyber (Day 3): Phishing & Social Engineering** | TryHackMe | Wareville wasn't emptied by a firewall exploit—it was emptied by a social engineering campaign: a personalized phishing email promising a fully pai... | phishing · social-engineering · email-security | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-advent-of-cyber-day-3) · [MD](soc-blue-team/thm-advent-of-cyber-day-3.md) |
| **Advent of Cyber (Day 2): Password Security & MFA** | TryHackMe | Following the Day 1 breach, McSkidy traced compromised elf accounts on SleighTrack (snowflake123, santa, wareville1) to weak, predictable, and reus... | password-security · mfa · credential-stuffing | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-advent-of-cyber-day-2) · [MD](soc-blue-team/thm-advent-of-cyber-day-2.md) |
| **Advent of Cyber (Day 1): User Accounts & Event Viewer** | TryHackMe | Investigated suspicious overnight activity on McSkidy's ElfOS workstation using Local Users and Groups and Event Viewer (Event ID 4720 for account... | windows · event-viewer · user-accounts | [Live](https://cygnus25.github.io/the-codex/#soc-blue-team/thm-advent-of-cyber-day-1) · [MD](soc-blue-team/thm-advent-of-cyber-day-1.md) |

### Systems, Network & Privilege Escalation

| Lab / Room | Platform | Key Techniques | CVEs / Focus | Write-Up |
| :--- | :--- | :--- | :--- | :--- |
| **Advent of Cyber Day 21 — Top of the Stairs (CVE-2025-32463)** | TryHackMe | Vertical Linux privilege escalation on techo-relay from low-privileged bandit-hunter to root by enumerating sudo 1.9.15p5 and exploiting CVE-2025-32463 (--chroot / nsswitch.conf shared object loading). | CVE-2025-32463 · CVE-2021-3156 · CVE-2021-4034 | [Live](https://cygnus25.github.io/the-codex/#web/thm-advent-of-cyber-day-21) · [MD](web/thm-advent-of-cyber-day-21.md) |
| **Advent of Cyber (Day 20): Casing the Joint (Nmap, Banner Grabbing & Port Knocking)** | TryHackMe | Mapped Wareville's seized power grid server (10.144.154.64) methodically from default TCP scanning to a hidden, firewall-gated control channel. A f... | nmap · port-scanning · netcat | [Live](https://cygnus25.github.io/the-codex/#web/thm-advent-of-cyber-day-20) · [MD](web/thm-advent-of-cyber-day-20.md) |
| **Advent of Cyber (Day 19): Battle Plan (Scope, Attack Paths & Safe Proof)** | TryHackMe | Walked through an authorised security assessment against GRID-TRAIN-01 using the Operation Board. By pinning the signed brief (goal, scope, stop co... | penetration-testing · scoping · rules-of-engagement | [Live](https://cygnus25.github.io/the-codex/#web/thm-advent-of-cyber-day-19) · [MD](web/thm-advent-of-cyber-day-19.md) |
| **Linux PrivEsc Arena: Kernel, Sudo, SUID, Cron & NFS** | TryHackMe | End-to-end Linux privilege escalation lab covering DirtyCow, exposed creds, weak /etc/shadow perms, SSH keys, sudo/LD_PRELOAD, SUID hijacking, CVE-2016-1247, capabilities, cron jobs, and NFS no_root_squash. | CVE-2016-1247 · CVE-2016-5195 | [Live](https://cygnus25.github.io/the-codex/#web/thm-linux-privesc-arena) · [MD](web/thm-linux-privesc-arena.md) |

### Web Exploitation & Content Discovery

| Lab / Room | Platform | Key Techniques | Frameworks / CWEs | Write-Up |
| :--- | :--- | :--- | :--- | :--- |
| **Enumeration & Brute Force** | TryHackMe | Verbose login enumeration, predictable `mt_rand()` reset tokens, HTTP Basic Auth (Burp Intruder + Hydra) | OWASP A07 · CWE-204, CWE-330, CWE-307 | [Live](https://cygnus25.github.io/the-codex/#web/thm-enumeration-brute-force) · [MD](web/thm-enumeration-brute-force.md) |
| **Hidden Deep Into My Heart (lafb2026e9)** | TryHackMe | Recursive Gobuster enumeration, `robots.txt` credential leak, admin login | OWASP A01/A05/A07 · CWE-200, CWE-522 · ATT&CK `T1595.003`, `T1552.001` | [Live](https://cygnus25.github.io/the-codex/#web/thm-hidden-deep-into-my-heart) · [MD](web/thm-hidden-deep-into-my-heart.md) |
| **Wareville Incident Review Portal: Race Condition** | TryHackMe | Concurrency / TOCTOU race condition (`ThreadPoolExecutor` parallel `POST`) | OWASP A04/A01 · CWE-362, CWE-367, CWE-840 | [Live](https://cygnus25.github.io/the-codex/#web/thm-wareville-incident-review-portal) · [MD](web/thm-wareville-incident-review-portal.md) |
| **Advent of Cyber (Day 10): Let Myself In (SQLi Auth Bypass)** | TryHackMe | Following the GET Bandits' signature on the Bank of Wareville Admin Portal, we bypass the login form without a password using SQL injection (' OR 1... | web · sqli · sql-injection | [Live](https://cygnus25.github.io/the-codex/#web/thm-advent-of-cyber-day-10) · [MD](web/thm-advent-of-cyber-day-10.md) |
| **SQL Injection (Levels 1-4)** | TryHackMe | Union-based, auth bypass, boolean-based blind, time-based blind (`Referer` + `SLEEP`) | OWASP A03 · CWE-89 | [Live](https://cygnus25.github.io/the-codex/#web/thm-sql-injection) · [MD](web/thm-sql-injection.md) |
| **Advent of Cyber (Day 9): Next Door Neighbour (IDOR)** | TryHackMe | Logging into The Wareville Gazette subscriber portal as McSkidy (mcskidy:h0meAl0ne2026) reveals an Insecure Direct Object Reference (IDOR) in /acco... | web · idor · broken-access-control | [Live](https://cygnus25.github.io/the-codex/#web/thm-advent-of-cyber-day-9) · [MD](web/thm-advent-of-cyber-day-9.md) |
| **Wareville Gazette: Gobuster & Exposed Config** | TryHackMe | Gobuster directory + extension (`-x env`) brute-forcing, `.env` credential exposure | OWASP A01/A05/A07 · CWE-538, CWE-200 · ATT&CK `T1595.003`, `T1552.001` | [Live](https://cygnus25.github.io/the-codex/#web/thm-wareville-gazette) · [MD](web/thm-wareville-gazette.md) |
| **Advent of Cyber (Day 7): How Websites Work, DNS & HTTP** | TryHackMe | Taking apart the phishing URL https://tbfc-holiday-2026.thm/confirm from Day 6 reveals both how the GET Bandits (Echo and Techo) harvested Warevill... | web · html · css | [Live](https://cygnus25.github.io/the-codex/#web/thm-advent-of-cyber-day-7) · [MD](web/thm-advent-of-cyber-day-7.md) |

### OSINT & SOCMINT Investigations

| Lab / Room | Platform | Key Techniques | Frameworks / Focus | Write-Up |
| :--- | :--- | :--- | :--- | :--- |
| **The Building Blocks of AI (AI, ML, Neural Networks & LLMs)** | TryHackMe | TryHackMe's AI Security entry room tested four ML classification missions, a manual neural network agent (NEURON-1), and a 4x4 pixel visualiser (3 flags total). Also documents where the lab abstracts away hidden-layer representations and label requirements. | AI Foundations · ML · Neural Networks · LLMs · Transformers | [Live](https://cygnus25.github.io/the-codex/#osint-ai/thm-the-building-blocks-of-ai) · [MD](osint-ai/thm-the-building-blocks-of-ai.md) |
| **Seven Minutes on the Seine: OSINT & API Leak** | TryHackMe | DevTools XHR/Fetch inspection, API excessive data exposure, OSINT verification | CWE-200 (Excessive Data Exposure) | [Live](https://cygnus25.github.io/the-codex/#osint-ai/thm-seven-minutes-on-the-seine) · [MD](osint-ai/thm-seven-minutes-on-the-seine.md) |
| **The Brochure: Byte Lotus SOCMINT** | TryHackMe | PNG forensics triage (`exiftool`, `pngcheck`, LSB) → SOCMINT graph pivoting → Base64 reassembly | SOCMINT / Metadata Forensics | [Live](https://cygnus25.github.io/the-codex/#osint-ai/thm-the-brochure) · [MD](osint-ai/thm-the-brochure.md) |
| **Advent of Cyber (Day 5): OSINT & Document Metadata** | TryHackMe | To understand how the bandits crafted hyper-personalized phishing emails for every Wareville resident without breaking into anything, McSkidy walks... | osint · metadata · exiftool | [Live](https://cygnus25.github.io/the-codex/#osint-ai/thm-advent-of-cyber-day-5) · [MD](osint-ai/thm-advent-of-cyber-day-5.md) |

<!-- AUTO-INDEX:END -->

---

## Repository Structure

```text
the-codex/
├── index.html                  # Monochrome GitHub Pages portfolio & dossier reader
├── .nojekyll                   # Serves custom static site & raw Markdown directly
├── README.md                   # Auto-indexed purple-team archive overview
├── site/                       # CSS design system, grid-locked SVG ASCII, writeups.json & reader logic
├── web/                        # Web exploitation, recon, SQLi, race conditions
├── soc-blue-team/              # SOC triage, SIEM, log analysis, incident response
├── osint-ai/                   # OSINT / SOCMINT investigations & LLM security
├── assets/                     # Evidence screenshots, Athena cutout & README banners
└── scripts/
    └── sync_from_obsidian.py   # Auto-discovers labs, builds site/writeups.json & updates README.md
```

---

## Companion Defensive Labs & Benchmarks

Alongside TryHackMe write-ups, I build practical SOC, detection engineering, and AI-security repositories:

### Public Repositories
- **[`soc-realdata-rocm`](https://github.com/cygnus25/soc-realdata-rocm)** — Zero-synthetic SOC benchmarks across OTRF, EVTX, Loghub, SigmaHQ, and SpamAssassin on AMD MI300X (`ROCm 10.2` + `vLLM`)
- **[`log-triage-lora-rocm`](https://github.com/cygnus25/log-triage-lora-rocm)** — Native `bfloat16` LoRA fine-tuning pipeline and leakage audit on real Loghub + OTRF telemetry
- **[`private-log-triage`](https://github.com/cygnus25/private-log-triage)** — 3,840-call offline SOC log-triage benchmark testing prompt-injection bypasses and JSON schema reliability across 6 open-weight LLMs
- **[`sigma-rlvr-rocm`](https://github.com/cygnus25/sigma-rlvr-rocm)** — Verifiable-reward GRPO/RLVR post-training for Sigma detection rules on real Windows telemetry
- **[`sigma-rocm-bench`](https://github.com/cygnus25/sigma-rocm-bench)** — Execution-verified Sigma YAML rule generator & false-positive tuning benchmark
- **[`phish-triage-rocm`](https://github.com/cygnus25/phish-triage-rocm)** — Offline Tier-1 `.eml` header analyzer and hybrid LLM phishing triage benchmark
- **[`sigma-copilot-local`](https://github.com/cygnus25/sigma-copilot-local)** — Offline Sigma detection engineering CLI copilot using Ollama + `pySigma` verification
- **[`soc-detection-casework-lab`](https://github.com/cygnus25/soc-detection-casework-lab)** — 5 Sigma v2 rules compiled to Sentinel KQL, Splunk SPL & Lucene across 213 real Windows EVTX records with NIST SP 800-61 case reports
- **[`phishing-analysis-workbench`](https://github.com/cygnus25/phishing-analysis-workbench)** — Offline Python stdlib `.eml` triage workbench (SPF/DKIM/DMARC, defanged URLs, attachment SHA-256, 170 checks)
- **[`helpdesk-diagnostics-toolkit`](https://github.com/cygnus25/helpdesk-diagnostics-toolkit)** — Read-only PowerShell endpoint diagnostics script and 5 Tier-1 ITIL Service Desk SOP runbooks

### Private / Local Workbenches
- **`soc-alert-triage-workbench`** — Structured L1 alert triage workflow, IOC enrichment checklist, and case prioritisation
- **`noc-fault-triage-lab`** — Baseline network monitoring, log inspection, and disciplined escalation hand-offs
- **`active-directory-helpdesk-lab`** — Offline Tier-1 AD/DNS/GPO planning and guarded PowerShell provisioning lab

---

## Sync Workflow (Obsidian → GitHub)

Notes are authored privately in Obsidian and exported into GitHub-ready Markdown with zero manual manifest edits. Running `scripts/sync_from_obsidian.py` auto-discovers completed `type: lab` notes, strips private frontmatter/wikilinks, copies slugified screenshots into `assets/`, wraps every `THM{...}` / `HTB{...}` flag in a collapsible `[ REDACTED // Reveal flag ]` spoiler toggle, rebuilds `site/writeups.json`, and updates the Write-Up Index tables in `README.md`:

```bash
python scripts/sync_from_obsidian.py --vault "/path/to/your/obsidian-vault"
```

---

> [!NOTE]
> All labs documented in this repository were completed in authorised, isolated training environments.
