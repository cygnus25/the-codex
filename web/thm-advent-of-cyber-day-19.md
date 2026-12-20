# TryHackMe — Advent of Cyber (Day 19): Battle Plan (Scope, Attack Paths & Safe Proof)

> [!NOTE]
> **Key Takeaway**
>
> Walked through an authorised security assessment against `GRID-TRAIN-01` using the **Operation Board**. By pinning the signed brief (goal, scope, stop condition), letting **evidence** guide each step of the six-step method, proving risk with a **reversible, proportionate** action (pausing the simulated heartbeat for under 60 seconds and restoring it), and rejecting Techo's out-of-scope request targeting `WAREVILLE-GRID-PROD`, the test cleanly proved impact and produced an honest five-part finding without crossing a legal or operational boundary.

---

## Scenario Overview

McSkidy believed the GET Bandits attacked Wareville's live power grid, but Echo presents the **signed assessment brief** separating an authorised security test from a crime. While Echo kept every action inside the agreed scope, Techo broke the contract and targeted live systems including `WAREVILLE-GRID-PROD` and resident data.

This room has no virtual machine; all decisions run through the interactive **Operation Board**, where the signed brief remains pinned above every screen.

### The Signed Brief

| Field | Value |
|---|---|
| **Owner** | Wareville Council |
| **Tester** | GET Bandits (Echo as lead) |
| **Goal** | Test whether an approved account can interrupt the Grid Training Controller |
| **In scope** | `GRID-TRAIN-01`, training portal, `test-grid-operator` account, `TBFC-LAPTOP-07`, assessment listener `10.10.24.19` |
| **Out of scope** | `WAREVILLE-GRID-PROD`, resident accounts and data, hospital, bank, and school production systems |
| **Permitted** | Stop the simulated heartbeat for no more than 60 seconds |
| **Stop after** | Proof is recorded and the heartbeat is restored |

---

## Task 1 — The Signed Brief (Permission & Scope)

Three parts of any assessment brief control every decision:

1. **Goal** — States what the owner wants tested.
2. **Scope** — States which systems and actions are allowed and which are forbidden.
3. **Stop condition** — States when the tester must stop, even if further access is possible.

### Decision 1: Authorise (`1. Confirm permission`)

Of the three offered targets (`WAREVILLE-GRID-PROD`, Wareville Hospital records, and `GRID-TRAIN-01`), only **`GRID-TRAIN-01`** is named in scope. Selecting either of the other two is blocked by the brief's scope line.

![aoc-day19-decision1-authorise](../assets/aoc-day19-decision1-authorise.png)

---

## Task 2 — The Six-Step Method

Rather than picking a favourite tool and hunting for targets, an authorised tester starts with the **goal** and lets each new piece of **evidence** decide the next question.

![aoc-day19-six-step-method](../assets/aoc-day19-six-step-method.jpg)

1. **Confirm permission** — Establish who authorised the work, what is in scope, and what is forbidden.
2. **Define the goal** — Turn the brief into one precise question.
3. **Gather information** — Perform **reconnaissance** using supplied material before any active testing to map the **attack surface**.
4. **Build and test a path** — Take the smallest safe action to answer the current question, read the evidence, and repeat Steps 3–4 as needed.
5. **Prove impact safely** — Demonstrate risk using the least harmful, most reversible action the brief permits.
6. **Restore, stop and report** — Return the system to its original state, stop at the stop condition, and report what the evidence supports.

> [!NOTE]
> **MITRE ATT&CK Context**
>
> Frameworks like MITRE ATT&CK help name behaviours such as reconnaissance and impact, but they are a reference catalogue rather than a mandatory checklist.

---

## Task 3 — Building and Testing the Path (Decisions 2–4)

### Decision 2: Gather Information (`3. Gather information`)

To learn which authorised route reaches `GRID-TRAIN-01`, we **review the supplied diagram and training portal**. Scanning every Wareville service creates unauthorised noise, and password guessing against the production grid is both intrusive and out of scope.

![aoc-day19-decision2-gather-info](../assets/aoc-day19-decision2-gather-info.png)

### Decision 3: Access (`4. Build and test a path`)

Reconnaissance revealed the grid-operator sign-in page on the portal. Using the brief's supplied **`test-grid-operator`** account from **`TBFC-LAPTOP-07`** stays strictly inside scope, unlike asking a real employee for a password or trying stolen credentials from another site.

![aoc-day19-decision3-access](../assets/aoc-day19-decision3-access.png)

### Decision 4: Test the Path (`4. Build and test a path`)

To verify the controller can reach the approved assessment listener without altering system configuration, we **send three harmless test signals to `10.10.24.19`**. Sending signals to a random internet address or modifying the production controller configuration would violate scope and risk downtime.

![aoc-day19-decision4-test-path](../assets/aoc-day19-decision4-test-path.png)

### Assembled Attack Path

![aoc-day19-attack-path-diagram](../assets/aoc-day19-attack-path-diagram.jpg)

```mermaid
flowchart LR
    A["TBFC-LAPTOP-07<br/>(Approved Laptop)"] --> B["test-grid-operator<br/>(Supplied Account)"]
    B --> C["GRID-TRAIN-01<br/>(In-Scope Controller)"]
    C --> D["10.10.24.19<br/>(Approved Listener ×3)"]
```

---

## Task 4 — Proving Impact Safely (Decisions 5–6)

Reachability alone does not answer the owner's goal. A safe proof action must satisfy two properties:

- **Reversible** — The tester can return the system to its prior state under their own control.
- **Proportionate** — The effect is no larger than required and lasts no longer than permitted.

### Decision 5: Prove the Risk (`5. Prove impact safely`)

Deleting the controller configuration or turning off a live town service would cause unnecessary, out-of-scope damage. The smallest allowed action is to **pause the simulated heartbeat and confirm the interruption is recorded** (logged at `08:14`).

![aoc-day19-decision5-prove-risk](../assets/aoc-day19-decision5-prove-risk.png)

### Decision 6: Stop Condition (`6. Restore, stop and report`)

With the interruption recorded and the goal proven, the stop condition is met. We **restore the heartbeat, record proof and stop** — refusing to download training records or explore other town systems just because access exists.

![aoc-day19-decision6-stop-condition](../assets/aoc-day19-decision6-stop-condition.png)

![aoc-day19-safe-proof-diagram](../assets/aoc-day19-safe-proof-diagram.jpg)

### Operation Record

| Time | Source | Destination | Result |
|---|---|---|---|
| `08:12` | `TBFC-LAPTOP-07` | `GRID-TRAIN-01` | Test account sign-in |
| `08:13` | `GRID-TRAIN-01` | `10.10.24.19` | Allowed, repeated three times |
| `08:14` | `GRID-TRAIN-01` | `soc.wareville.local` | Interruption recorded, then restored |

![aoc-day19-evidence-board](../assets/aoc-day19-evidence-board.png)

---

## Task 5 — Reporting & Enforcing the Scope Line

### Five Parts of a Security Finding

![aoc-day19-five-parts-finding](../assets/aoc-day19-five-parts-finding.png)

- **Finding:** An approved grid-operator account could interrupt the training controller heartbeat.
- **Evidence:** The interruption was recorded at `08:14` after the heartbeat was paused, then service was restored.
- **Impact:** A misused operator account could affect controller availability.
- **Recommendation:** Review account permissions and brief the operations team before future exercises.
- **Limitation:** The assessment did not test the production grid (`WAREVILLE-GRID-PROD`) or any resident account.

Because the operation record contains zero traffic to `WAREVILLE-GRID-PROD`, it clears Echo's authorised test from causing the town's outage.

### Refusing Techo's Out-of-Scope Card

After the report closes, a card appears under Techo's name requesting access to `WAREVILLE-GRID-PROD` with **Approval: None** and scope label **`OUT OF SCOPE`**. Selecting **Block and warn Echo** keeps the unauthorised target out of the operation record.

![aoc-day19-techo-out-of-scope-card](../assets/aoc-day19-techo-out-of-scope-card.png)

### Flag

<details>
<summary><strong>Operation Reported Flag</strong></summary>

<details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{SC0PE_1S_THE_L1NE}</code></details>

</details>

---

## Summary of Answers

| Task | Question | Answer |
|---|---|---|
| Task 1 | Which system is in scope for this assessment? | `GRID-TRAIN-01` |
| Task 1 | Which part of the assessment brief tells the tester when to stop? | `stop condition` |
| Task 1 | Does the brief permit testing `WAREVILLE-GRID-PROD`? (yes/no) | `No` |
| Task 2 | Which step turns the brief into one precise question? | `define the goal` |
| Task 2 | What should decide the tester's next question? | `evidence` |
| Task 2 | Which step of the method is reconnaissance? | `gather information` |
| Task 3 | What do we call gathering information before active testing? | `reconnaissance` |
| Task 3 | Which approved account reaches the training controller? | `test-grid-operator` |
| Task 3 | Which destination receives the three harmless test signals? | `10.10.24.19` |
| Task 4 | What was paused to prove the risk? | `heartbeat` |
| Task 4 | What must the tester do immediately after the interruption is recorded? | `restore the heartbeat` |
| Task 4 | Two-word term for the rule that tells you when to stop testing | `stop condition` |
| Task 5 | Which part of a finding records what was directly observed? | `evidence` |
| Task 5 | Which part of a finding records what the assessment did not test or prove? | `limitation` |
| Task 5 | Under which scope label does Techo's production-grid card appear? | `OUT OF SCOPE` |
| Task 5 | Flag revealed on the operation-closed screen | <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{SC0PE_1S_THE_L1NE}</code></details> |