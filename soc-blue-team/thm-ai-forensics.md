# THM — AI Forensics (Scikit-Learn Log & File Anomaly Triage)

> [!NOTE]
> **Key Takeaway**
>
> Pairing two `scikit-learn` triage scripts (`classify_logs.py` and `file_anomalies.py`) with manual forensic verification reconstructed a full five-phase espionage intrusion against RobbCo: a phishing attachment (`/home/j.morgan/Documents/Invoices/invoice_Q1_2075.ods`) sent by `akeane@poseidonenergy.net` harvested host recon to `/tmp/invoice_dump.txt`, enabling SSH login as `j.morgan` at `03:01:02`, `sudo nano` SSH key injection into `r.house`, disguised persistence (`/usr/local/bin/sysmon`), and Base64-staged IP theft in `/dev/shm/.core_dump_2025.tgz.enc`—while also demonstrating why human validation is mandatory when ML misclassifies legitimate source code as suspicious.

---

## Lab Overview

- **Platform:** TryHackMe — *AI Forensics* (`DFIR-AI-v2.6`)
- **Domain:** Blue Team / AI-Assisted Digital Forensics & Incident Response (DFIR)
- **Scenario:** RobbCo SOC alerted founder Robb House (`r.house`) to off-hours authentication and suspected theft of proprietary firmware/OS code (`RETROS BIOS`, `MF Boot Agent`, `UOS`).
- **ML Tooling:** Isolated Python virtual environment (`/opt/dfir-env`) running `scikit-learn` classifiers (`classify_logs.py`, `file_anomalies.py`).
- **Primary Frameworks:** MITRE ATT&CK `T1566.001` (Spearphishing Attachment) · `T1078` (Valid Accounts) · `T1098.004` (SSH Authorized Keys) · `T1036` (Masquerading) · `T1560` (Archive Collected Data)

```mermaid
flowchart LR
    A["1. Phishing Lure<br/>akeane@poseidonenergy.net<br/>email_invoice.eml"] --> B["2. Macro Recon & Exfil<br/>invoice_Q1_2075.ods<br/>-> /tmp/invoice_dump.txt"]
    B --> C["3. Off-Hours SSH Access<br/>192.168.0.100 -> j.morgan<br/>03:01:02"]
    C --> D["4. PrivEsc via Authorized Keys<br/>sudo nano /home/r.house/.ssh/authorized_keys<br/>r.house login 03:15:00"]
    D --> E["5. Disguised Persistence<br/>/usr/local/bin/sysmon<br/>+ fake boot_monitor.log"]
    E --> F["6. IP Staging & Theft<br/>/dev/shm/.core_dump_2025.tgz.enc"]
```

---

## Part 1: AI DFIR Foundations, Limitations & Ethics

Before touching the compromised host, the room establishes when ML helps DFIR—and where relying on it blindly breaks investigations or courtroom admissibility:

- **Where AI Helps:** Parallelised log/text processing, unsupervised anomaly detection (Isolation Forests, Autoencoders) for "needle in a haystack" baselines, Transformer NLP (BERT/RoBERTa) for phishing triage, CNN + Error Level Analysis (ELA) / GAN detectors for media forensics, and cross-source timeline correlation.
- **Why Metrics Matter Together:** In imbalanced DFIR datasets (e.g., 99 benign files and 1 malicious file), **accuracy** alone is misleading (predicting everything benign yields 99% accuracy). Analysts must balance **precision** (how many flagged positives are actually malicious) against **recall** (how many true positives were caught).
- **Legal & Ethical Guardrails:**
  - **Probabilistic vs. Deterministic:** ML outputs are statistical and prompt-sensitive, whereas forensics requires repeatable results.
  - **Explainability:** Black-box outputs that cannot be defended fail legal admissibility standards such as the U.S. **Daubert test**.
  - **Bias & Fairness:** Historical training skew creates real-world harm (such as higher false-positive misidentification rates for minority individuals in law-enforcement **facial recognition**).
  - **Chain of Custody & Privacy:** Cloud AI tools can break audit trails if intermediate outputs go unlogged or expose regulated data; on-premises inference and **federated learning** help preserve data privacy.

---

## Part 2: Hands-On Investigation ("The Digital Trail")

### 1. Environment Isolation & ML Log Triage
To avoid contaminating the host environment, we activated the dedicated forensic virtual environment and ran RobbCo's `scikit-learn` log classifier against `/var/log/auth.log`:

```bash
source /opt/dfir-env/bin/activate
python3 /opt/dfir-lab/classify_logs.py /var/log/auth.log
```

![thm-ai-forensics-classify-logs](../assets/thm-ai-forensics-classify-logs.png)

The model flagged three off-hours SSH events from **`192.168.0.100`**:
- `Jan 15 03:00:01` — `Failed password for invalid user admin from 192.168.0.100 port 22 ssh2`
- `Jan 15 03:01:02` — `Accepted password for j.morgan from 192.168.0.100 port 22 ssh2` *(initial foothold)*
- `Jan 15 03:15:00` — `Accepted publickey for r.house from 192.168.0.100 port 22 ssh2` *(privileged escalation)*

---

### 2. Supervised File Anomaly Detection (Including False Positives)
Next, we ran `file_anomalies.py` across high-priority directories (`/opt/robbco`, `/tmp`, `/dev/shm`, `/usr/local/bin`) to surface files with anomalous paths, sizes, permissions, or entropy:

```bash
python3 /opt/dfir-lab/file_anomalies.py
```

![thm-ai-forensics-file-anomalies](../assets/thm-ai-forensics-file-anomalies.png)

| Index | Flagged Path | Size | Entropy | Human Verdict |
|---|---|---|---|---|
| `0` | `/opt/robbco/sys/boot_monitor.log` | `59` | `4.535458` | **Malicious decoy** — fabricated telemetry justifying `sysmon` |
| `1` | `/opt/robbco/engineering/MFBootAgent/mfboot_main.c` | `97` | `5.122591` | **False positive** — legitimate RobbCo proprietary source code |
| `2` | `/opt/robbco/firmware/RETROS_BIOS/core.asm` | `54` | `4.358886` | **False positive** — legitimate RobbCo proprietary firmware |
| `3` | `/tmp/dock-replace.log` | `235` | `4.849150` | Auxiliary `/tmp` log artefact |
| `4` | `/tmp/.syncd` | `87` | `4.492156` | **Malicious** — stage-1 dropper pulling `http://10.0.0.66/payload.sh` |
| `5` | `/tmp/.x` | `52` | `4.411602` | **Malicious** — user-context reverse shell (`10.0.0.66:4444`) |
| `6` | `/tmp/invoice_dump.txt` | `709` | `4.653766` | **Malicious** — recon output dumped by phishing attachment |
| `10` | `/dev/shm/.core_dump_2025.tgz.enc` | `369` | `5.766267` | **Malicious** — Base64-encoded stolen source archive in shared memory |
| `14` | `/usr/local/bin/sysmon` | `52` | `4.411602` | **Malicious** — disguised root-level reverse shell (`10.0.0.66:5555`) |

> [!WARNING]
> **Human Validation Catch**
>
> Notice indices `1` and `2` (`mfboot_main.c` and `core.asm`): the supervised classifier flagged RobbCo's own proprietary source code as anomalous. Treating ML output as definitive without inspecting the files would misclassify victim IP as malware.

---

### 3. Phase I — Initial Access (Phishing Lure & Recon Exfiltration)
Inspecting `/tmp/invoice_dump.txt` pointed back to `invoice_Q1_2075.ods` under `j.morgan`'s `~/Documents/Invoices/` directory. Checking that file revealed the embedded shell payload harvesting `.bash_history`, `who`, `.ssh/config`, `.ssh/id_*` listings, and valid `/etc/passwd` accounts before exfiltrating to `http://192.168.0.100:8080/collect.php`:

![thm-ai-forensics-malicious-ods](../assets/thm-ai-forensics-malicious-ods.png)

To confirm the delivery vector, we searched `j.morgan`'s mail spool for email addresses:

```bash
grep -R -nE "[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+" /home/j.morgan/Mail
```

![thm-ai-forensics-phishing-email](../assets/thm-ai-forensics-phishing-email.png)

`/home/j.morgan/Mail/inbox/email_invoice.eml` confirmed the phishing sender: **`"A. Keane" <akeane@poseidonenergy.net>`** targeting `j.morgan@robbco.com`.

---

### 4. Phase II & III — Tooling & Privilege Escalation
Once inside `j.morgan` at `03:01:02`, the attacker staged `/tmp/.syncd` (retrieving `http://10.0.0.66/payload.sh`) and `/tmp/.x` (reverse shell to `10.0.0.66:4444`).

To determine how the attacker pivoted to `r.house` by `03:15:00`, we inspected `/home/j.morgan/.bash_history`:

```bash
cat /home/j.morgan/.bash_history
```

![thm-ai-forensics-bash-history](../assets/thm-ai-forensics-bash-history.png)

No kernel exploit was needed—`j.morgan` had legitimate `sudo` access used to run:

```bash
sudo nano /home/r.house/.ssh/authorized_keys
```

Planting an attacker SSH public key into `r.house`'s `authorized_keys` explains the `Accepted publickey for r.house` entry 14 minutes after initial login.

---

### 5. Phase IV & V — Disguised Persistence & Source Code Theft
Operating as `r.house`, the attacker established stealthy persistence and staged RobbCo's intellectual property:

- **Persistence via Masquerading (`T1036`):** Replaced/planted `/usr/local/bin/sysmon` (outbound reverse shell to `10.0.0.66:5555`) alongside fabricated telemetry in `/opt/robbco/sys/boot_monitor.log` to make `sysmon` appear legitimate during cursory checks.
- **IP Staging (`T1560`):** Compressed and Base64-encoded RobbCo's proprietary source code into shared memory at `/dev/shm/.core_dump_2025.tgz.enc` (high entropy `5.766267`). Unpacking confirms the exfiltration payload:

```bash
base64 -d /dev/shm/.core_dump_2025.tgz.enc > /tmp/stolen.tar.gz
tar -xzvf /tmp/stolen.tar.gz -C /tmp/stolen_source
```

---

## Verified Investigation Answers (Task 5 — The Digital Trail)

| Question | Verified Answer |
|---|---|
| At what time does the attacker successfully log in as `j.morgan`? | `03:01:02` |
| What attack method was used to gain initial access? | `Phishing` |
| Can you find the attacker's email address? | `akeane@poseidonenergy.net` |
| What command did the attacker run as `j.morgan` to gain access to the `r.house` account? | `sudo nano /home/r.house/.ssh/authorized_keys` |
| What is the full path of the archive used to steal RobbCo's source code? | `/dev/shm/.core_dump_2025.tgz.enc` |

---

## Defender Hardening & Takeaways

- **Restrict `sudo` & Protect `.ssh/authorized_keys`:** Audit sudoers policies so standard users cannot edit another account's SSH configuration or invoke editors (`nano`/`vim`) with elevated privileges; monitor `authorized_keys` modifications with `auditd`.
- **Disable Office Macros & Enforce Email Auth:** Block active macro execution on untrusted LibreOffice/Office attachments and enforce SPF/DKIM/DMARC + attachment sandboxing at the mail gateway.
- **Monitor Volatile Staging & Masqueraded Binaries:** Alert on executable files or scripts dropped in `/tmp` and `/dev/shm`, and verify integrity/hashes of binaries in `/usr/local/bin`.
- **Keep AI Outputs Grounded:** Pair ML anomaly detectors with explainable features, log all triage inputs/outputs for chain of custody, and verify every high-severity hit against raw host artefacts.