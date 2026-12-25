# My v2 SOC LoRA Flagged 350 out of 350 Clean Windows Logs as Malicious

In v2 of `log-triage-lora-rocm`, removing the `Source:` header and splitting `OTRF` by `.zip` archive still left `99.7%` binary F1 and `0.8%` FPR. I flagged a remaining suspicion in that postmortem: every Windows event came from `OTRF` (malicious), and every Apache and Linux event came from `Loghub` (benign).

In v3, I tested that exact hypothesis by feeding the v2-style model real benign Windows 2022 Active Directory Sysmon logs (`NextronSystems/evtx-baseline` `v0.8.5`). It flagged **`350/350` benign Windows logs as malicious (`100.0%` FPR, `0` true negatives)**.

- **Public Repo:** [cygnus25/log-triage-lora-rocm](https://github.com/cygnus25/log-triage-lora-rocm) (commits `7d66419`, `aec679a`)
- **Prior Note:** [AMD - LoRA Fine-Tuning Postmortem (Shortcut Leak vs. Unseen OTRF Captures)](./amd-lora-shortcut-leak-postmortem.md)

## How the v3 and v3.1 Causal Ablations Were Built

- **Hardware and Stack:** `1× AMD Instinct MI300X VF` (`192 GB` HBM3, `ROCm 10.2`, `$1.99/GPU/hr`), `rocm/pytorch:latest` (`torch 2.15.0+rocm10.2.0`, `transformers 5.27.1`, `peft 0.22.0`).
- **Host-OS-disjoint benign Windows baseline:** `NextronSystems/evtx-baseline` `v0.8.5` (`win10_client` strictly for training, `win2022_ad` + `win2022_srv` strictly for held-out evaluation).
- **Attack captures:** `OTRF/Security-Datasets` (globally deduplicated by `.zip` filename after catching `empire_wmic_add_user_backdoor.zip` duplicated across tactic folders), plus `sbousseaden/EVTX-ATTACK-SAMPLES` as a separate cross-dataset OOD test set.
- **Host and domain scrubbing:** Dropped `Hostname`, `Computer`, `User`, `Domain`, and `UtcTime`, and replaced lab tokens (`theshire.local`, `mordordc`, `workstation*`) with `HOST` in free text.
- **Strict EventID intersection (v3.1):** Explicitly scanned `Sysmon`, `Security.evtx`, and `PowerShell%4Operational.evtx`, then restricted Windows evaluation strictly to EventIDs present in all four buckets (Win10 train benign, Win2022 AD eval benign, OTRF train, OTRF eval): `{1, 10, 11, 12, 13, 4688}`.

## v3 Quantified the Exact Windows-vs-Linux Format Shortcut

The only training difference between `v2-linux-benign-lora-7b` (`67.7s`, `$0.037`) and `v3-win-controlled-lora-7b` (`111.0s`, `$0.061`) was adding `345` real `win10_client` benign Sysmon events.

| Variant | Slice | `n` | Acc | F1 | Precision | Recall | FPR | MITRE | TP / FP / FN / TN |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `base-7b` | `windows_controlled` | 527 | 67.4% | 5.5% | 100.0% | 2.8% | 0.00% | 0.0% | `5 / 0 / 172 / 350` |
| `v2-linux-benign-lora-7b` | `windows_controlled` | 527 | 32.8% | 49.4% | 33.1% | 97.7% | 100.00% | 25.4% | `173 / 350 / 4 / 0` |
| `v3-win-controlled-lora-7b` | `windows_controlled` | 527 | 90.3% | 85.7% | 85.0% | 86.4% | 7.71% | 32.8% | `153 / 27 / 24 / 323` |
| `v2-linux-benign-lora-7b` | `windows_ood_evtx` | 424 | 17.5% | 29.7% | 17.5% | 100.0% | 100.00% | 17.6% | `74 / 350 / 0 / 0` |
| `v3-win-controlled-lora-7b` | `windows_ood_evtx` | 424 | 83.3% | 45.0% | 52.7% | 39.2% | 7.43% | 5.4% | `29 / 26 / 45 / 324` |
| `v3-win-controlled-lora-7b` | `linux_ssh` | 136 | 100.0% | 100.0% | 100.0% | 100.0% | 0.00% | 100.0% | `28 / 0 / 0 / 108` |
| `v3-win-controlled-lora-7b` | `combined` | 663 | 92.3% | 87.7% | 87.0% | 88.3% | 5.90% | 41.5% | `181 / 27 / 24 / 431` |

All three variants produced `100.0%` valid JSON. Adding `345` benign Windows events cut Windows FPR by `13x` (`100.00%` to `7.71%`, `350` to `27` FPs) without hurting `linux_ssh` (`100.0%` F1, `0.00%` FPR).

## v3.1 Closed the Remaining EventID Gap

In v3, `23/177` `otrf_test` rows came from EventIDs (`4688`, `4104`, `5145`, `5140`, `23`) absent from the benign Sysmon file. Adding `Security.evtx` and `PowerShell%4Operational.evtx` and enforcing a strict four-way EventID intersection (`{1, 10, 11, 12, 13, 4688}`) produced `v3.1-eid-strict-lora-7b` (`124.7s`, `$0.069`):

| Variant | Slice | `n` | Acc | F1 | Precision | Recall | FPR | MITRE | TP / FP / FN / TN |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `base-7b` | `windows_eid_strict` | 704 | 77.1% | 4.7% | 80.0% | 2.4% | 0.19% | 0.0% | `4 / 1 / 160 / 539` |
| `v3.1-eid-strict-lora-7b` | `windows_eid_strict` | 704 | 95.3% | 89.6% | 92.8% | 86.6% | 2.04% | 24.4% | `142 / 11 / 22 / 529` |
| `base-7b` | `windows_ood_eid_strict` | 633 | 87.5% | 27.5% | 93.8% | 16.1% | 0.19% | 5.4% | `15 / 1 / 78 / 539` |
| `v3.1-eid-strict-lora-7b` | `windows_ood_eid_strict` | 633 | 89.7% | 54.5% | 78.0% | 41.9% | 2.04% | 8.6% | `39 / 11 / 54 / 529` |
| `v3.1-eid-strict-lora-7b` | `linux_ssh` | 136 | 100.0% | 100.0% | 100.0% | 100.0% | 0.00% | 100.0% | `28 / 0 / 0 / 108` |
| `v3.1-eid-strict-lora-7b` | `combined_strict` | 840 | 96.1% | 91.2% | 93.9% | 88.5% | 1.70% | 35.4% | `170 / 11 / 22 / 637` |

### Per-EventID Generalization Exposed Where LoRA Actually Transfers

| EventID | ID `n` | ID F1 | ID FPR | ID TP / FP | OOD `n` | OOD F1 | OOD FPR | OOD TP / FP |
| :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: | :--- |
| `1` (Sysmon Proc Create) | 94 | 57.1% | 1.11% | `2 / 1` | 139 | 59.2% | 1.11% | `21 / 1` |
| `10` (Process Access) | 134 | 85.0% | 2.22% | `34 / 2` | 104 | 76.9% | 2.22% | `10 / 2` |
| `11` (File Create) | 102 | 66.7% | 0.00% | `6 / 0` | 100 | 46.2% | 0.00% | `3 / 0` |
| `12` (Registry Create/Del) | 140 | 96.1% | 3.33% | `49 / 3` | 92 | 33.3% | 3.33% | `1 / 3` |
| `13` (Registry Value Set) | 134 | 95.7% | 4.44% | `44 / 4` | 108 | 30.8% | 4.44% | `4 / 4` |
| `4688` (Security Proc Create) | 100 | 77.8% | 1.11% | `7 / 1` | 90 | n/a (0 atk) | 1.11% | `0 / 1` |

## What Held Up and What Still Limits Production Use

- **Process access (`EID 10`) transferred best across independent datasets:** `85.0%` ID F1 dropped only `8.1` points to `76.9%` OOD F1.
- **Registry events (`EID 12/13`) did not generalize as cleanly:** `96.1%` / `95.7%` ID F1 fell to `33.3%` / `30.8%` OOD F1, showing the LoRA still latched onto `OTRF`-specific registry patterns.
- **MITRE exact match remains low on unseen Windows attacks:** `24.4%` ID and `8.6%` OOD (`35.4%` combined including `100.0%` on SSH `T1110`).
- **Lab data caveat:** All Windows corpora (`OTRF`, `evtx-baseline`, `EVTX-ATTACK-SAMPLES`) come from controlled lab hosts, not live corporate SIEM traffic.

## v3.2 Follow-Up: Multi-Dataset Training Closed Part of the OOD Gap (2026-12-25)

Adding a disjoint 50% `.evtx` file split of `EVTX-ATTACK-SAMPLES` alongside `OTRF` (`1,071` training rows, `134.6s` / `$0.0744`, `train_loss = 0.0672`) tested whether source diversity fixed the `EID 12/13` registry drop on the same shared EventIDs `{1, 10, 11, 12, 13, 4688}`:

| Test Slice | `n` | Acc | F1 | Precision | Recall | FPR | MITRE Exact | TP / FP / FN / TN |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `windows_otrf_eval` | 704 | 92.8% | 85.6% | 79.6% | 92.7% | 7.22% | 34.8% | `152 / 39 / 12 / 501` |
| `windows_evtx_holdout` | 638 | 89.5% | 68.2% | 63.7% | 73.5% | 7.59% | 46.9% | `72 / 41 / 26 / 499` |
| `linux_ssh` | 136 | 100.0% | 100.0% | 100.0% | 100.0% | 0.00% | 100.0% | `28 / 0 / 0 / 108` |

Compared to v3.1, `EVTX` holdout F1 rose from `54.5%` to `68.2%` (`+13.7` pp, recall `41.9% -> 73.5%`, MITRE exact `8.6% -> 46.9%`). `EID 1` holdout jumped `59.2% -> 87.5%` and `EID 11` jumped `46.2% -> 68.6%`. The trade-off was higher false positives on clean Win2022 AD logs (`2.04% -> 7.59%` FPR, concentrated in `EID 12/13` at `11.1%` to `17.8%` FPR), and `EID 12` holdout still scored `0.0%` F1 (`0/5` TP).