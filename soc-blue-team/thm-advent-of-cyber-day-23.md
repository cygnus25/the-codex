# TryHackMe: Advent of Cyber Day 23 - IAM Home Alone (AWS Role Chaining)

Techo locked the primary accounts out of the Wareville Power Plant AWS environment (`767398009936`, `us-east-1`), leaving them with no attached policies or group memberships. A forgotten temporary IAM user still carried `TempUserPolicy`, which allowed chaining `sts:AssumeRole` across two roles (`PowerPlantAuditRole` -> `PowerPlantOpsRole`), reading a plaintext password from S3, and invoking the `PowerPlantUnlock` Lambda function to unlock all five plant systems and retrieve the flag.

> [!NOTE]
> **Escalation Chain in One Line**
>
> Temp IAM User (`TempUserPolicy`) -> `sts:AssumeRole` `PowerPlantAuditRole` (`s3:ListBucket`, `s3:GetObject`) -> `wareville-powerplant-vault-767398009936` (`password.txt` + `ops-access.txt`) -> `PowerPlantOpsRole` (`lambda:InvokeFunction`) -> `PowerPlantUnlock` with `{"password": "TechoWasHere99"}`.

```mermaid
flowchart LR
    A["Temp IAM User<br/>TempUserPolicy<br/>(sts:AssumeRole)"] --> B["PowerPlantAuditRole<br/>PowerPlantAuditAccess<br/>(s3:ListBucket, s3:GetObject)"]
    B --> C["S3 Vault Bucket<br/>wareville-powerplant-vault-<br/>767398009936"]
    C --> D["password.txt: TechoWasHere99<br/>ops-access.txt: PowerPlantOpsRole"]
    D --> E["PowerPlantOpsRole<br/>PowerPlantOpsAccess<br/>(lambda:InvokeFunction)"]
    E --> F["Lambda: PowerPlantUnlock<br/>5/5 Systems UNLOCKED + Flag"]
```

---

## Step 1: Enumerating the 6 IAM Users and `TempUserPolicy`

Opening **IAM -> Users** in the AWS Console (`us-east-1`) shows **6** IAM users in account `767398009936`. The locked-out operator accounts have no attached policies and no group assignments.

Inspecting the provided temporary user's **Permissions** tab shows a single customer-managed policy attached directly: `TempUserPolicy` (*"This is just temporary."*). Expanding the JSON exposes the initial pivot:

![aoc-day23-temp-user-policy](../assets/aoc-day23-temp-user-policy.png)

- `IAMInspectRoleAPolicy` allows `iam:ListRolePolicies` and `iam:GetRolePolicy` on `arn:aws:iam::767398009936:role/PowerPlantAuditRole`.
- `AssumeRoleA` allows `sts:AssumeRole` on `arn:aws:iam::767398009936:role/PowerPlantAuditRole`.
- A following statement allows `sts:GetCallerIdentity`.

That gives both the name of the first target role (`PowerPlantAuditRole`) and explicit permission to inspect and assume it.

---

## Step 2: Inspecting and Assuming `PowerPlantAuditRole`

Navigating to **IAM -> Roles -> `PowerPlantAuditRole`** reveals one customer inline policy named `PowerPlantAuditAccess`:

![aoc-day23-audit-role-policy](../assets/aoc-day23-audit-role-policy.png)

```json
{
  "Action": [
    "s3:ListBucket",
    "s3:GetObject"
  ],
  "Resource": [
    "arn:aws:s3:::wareville-powerplant-vault-767398009936",
    "arn:aws:s3:::wareville-powerplant-vault-767398009936/*"
  ],
  "Effect": "Allow",
  "Sid": "S3ReadVault"
}
```

The visible JSON also includes `S3ListOwnBuckets` above `S3ReadVault` and a `cloudshell:*` block below it. Switching into this role via the console's **Switch Role** menu (Account ID `767398009936`, Role `PowerPlantAuditRole`) temporarily replaces the temp user's permissions with `PowerPlantAuditAccess`.

---

## Step 3: Dumping the S3 Vault (`wareville-powerplant-vault-767398009936`)

Opening **S3** as `PowerPlantAuditRole` shows a single bucket, `wareville-powerplant-vault-767398009936`, holding 4 `.txt` objects (all last modified `December 24, 2026, 13:10:52 UTC+13:00`):

![aoc-day23-s3-vault-objects](../assets/aoc-day23-s3-vault-objects.png)

| Object | Size | Role in the Escalation |
|---|---|---|
| `ops-access.txt` | `105.0 B` | Names the second role: `PowerPlantOpsRole` |
| `password.txt` | `15.0 B` | Contains the Lambda access code: `TechoWasHere99` |
| `powerplant-status.txt` | `90.0 B` | Status log (not downloaded in this run) |
| `techo-notes.txt` | `127.0 B` | Notes (not downloaded in this run) |

Downloaded file contents:

**`ops-access.txt`**
```text
Ops role for PowerPlant systems: PowerPlantOpsRole
Assume it if you actually need to touch the controls.
```

**`password.txt`**
```text
TechoWasHere99
```

Both secrets needed for the next hop sit as plaintext objects in a bucket readable by an audit role.

---

## Step 4: Pivoting to `PowerPlantOpsRole`

Back in **IAM -> Roles**, `PowerPlantOpsRole` carries the customer inline policy `PowerPlantOpsAccess`:

![aoc-day23-ops-role-policy](../assets/aoc-day23-ops-role-policy.png)

- `ListFunctions` allows `lambda:ListFunctions` on `*`.
- `ReadAndInvokeLabLambdaOnly` allows `lambda:GetFunction`, `lambda:GetFunctionConfiguration`, and `lambda:InvokeFunction` on `arn:aws:lambda:us-east-1:767398009936:function:PowerPlantUnlock`.

Using **Switch Role** a second time swaps into `PowerPlantOpsRole` (`767398009936`), labeled `Second Escalation` in the console bar:

![aoc-day23-switch-role-ops](../assets/aoc-day23-switch-role-ops.png)

---

## Step 5: Invoking `PowerPlantUnlock` (Empty Test vs. Vault Password)

Opening **Lambda -> Event Functions** lists 4 functions in `us-east-1`:

![aoc-day23-lambda-functions](../assets/aoc-day23-lambda-functions.png)

| Function name | Runtime | Last modified |
|---|---|---|
| `Room9923-BoundaryApplicator-767398009936` | Python 3.14 | 7 hours ago |
| `PowerPlantUnlock` | Python 3.14 | 7 hours ago |
| `StackSet-CleanBaseline-fbf028c4--RetentionFunction-xjCwFth31pYV` | Python 3.11 | 6 months ago |
| `Room9923-SeedVault-767398009936` | Python 3.14 | 7 hours ago |

Note that `Room9923-BoundaryApplicator-767398009936`, `Room9923-SeedVault-767398009936`, and `StackSet-CleanBaseline-...` are lab infrastructure functions; `PowerPlantOpsAccess` explicitly scopes invocation to `PowerPlantUnlock`.

### Baseline Invocation (Empty Payload `{}`)

Creating a private test event named `PowerPlantTest` with an empty JSON object `{}` and invoking `PowerPlantUnlock` confirms the function expects an access code:

![aoc-day23-lambda-test-event](../assets/aoc-day23-lambda-test-event.png)

```json
{
  "status": "ACCESS DENIED",
  "message": "Invalid or missing access code. PowerPlant systems remain locked.",
  "components": [
    "[ ] Reactor Core - LOCKED",
    "[ ] Cooling System - LOCKED",
    "[ ] Turbine Control - LOCKED",
    "[ ] Main Gate - LOCKED",
    "[ ] Security Doors - LOCKED"
  ]
}
```

Execution metrics: `Duration: 1.86 ms`, `Billed Duration: 503 ms`, `Init Duration: 500.69 ms`, `Max Memory Used: 92 MB / 128 MB` (`RequestId: 693ff479-3f9e-4a5b-ac1a-205cf8219353`).

### Authenticated Invocation (`password.txt` Value)

Updating `PowerPlantTest` with the password from S3:

```json
{
  "password": "TechoWasHere99"
}
```

Re-invoking `PowerPlantUnlock` unlocks all 5 components and returns the flag (`Duration: 276.65 ms`, `Billed Duration: 823 ms`, `Init Duration: 545.72 ms`, `Max Memory Used: 94 MB / 128 MB`, `RequestId: 6ebbcb9f-8a47-4a99-b672-4ee27f2f8390`):

```json
{
  "status": "ACCESS GRANTED",
  "components": [
    "[X] Reactor Core - UNLOCKED",
    "[X] Cooling System - UNLOCKED",
    "[X] Turbine Control - UNLOCKED",
    "[X] Main Gate - UNLOCKED",
    "[X] Security Doors - UNLOCKED"
  ],
  "flag": "THM{REDACTED}"
}
```

**Captured Flag:** <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{th3_f1n4l_sh0wd0wn}</code></details>

---

## Evidence Gaps and What Was Not Captured

- **Temporary IAM username & IAM Users list:** The exact username of the temp account and a screenshot of the 6 IAM users list were not saved. Only the attached `TempUserPolicy` JSON and account ID (`767398009936`) were captured.
- **Role trust policies:** Trust relationship JSONs for `PowerPlantAuditRole` and `PowerPlantOpsRole` were verified via the console workflow rather than saved as screenshots.
- **Other S3 files:** `powerplant-status.txt` (`90.0 B`) and `techo-notes.txt` (`127.0 B`) were visible in the bucket listing but not downloaded.
- **First role switch screenshot:** Only the second Switch Role form (`PowerPlantOpsRole`) was screenshotted, not the earlier switch to `PowerPlantAuditRole`.

---

## Fixes That Prevent This Escalation Chain

1. **Remove stale temporary identities.** Decommission service and temporary IAM users (`TempUserPolicy` literally states *"This is just temporary."*) on an automated schedule, or replace long-lived IAM users with short-lived federated sessions (IAM Identity Center).
2. **Never store credentials or operational passwords in S3.** Move secrets like `password.txt` into AWS Secrets Manager or SSM Parameter Store (`SecureString`), encrypted with KMS and scoped to the specific Lambda execution role rather than a broad audit role.
3. **Restrict role assumption chains.** Avoid pointing an audit role to sensitive operational roles via plaintext hints. Add explicit `Condition` blocks on trust policies (e.g., `aws:MultiFactorAuthPresent`, source IP, or `aws:PrincipalTag`) and monitor unexpected `AssumeRole` sequences in CloudTrail.
4. **Apply least privilege to `cloudshell:*` and `lambda:ListFunctions`.** Audit inline policies regularly with IAM Access Analyzer (`Unused access`) and remove wildcards where exact ARNs or read-only scopes suffice.

---

## Summary of Answers

| Question | Answer |
|---|---|
| How many IAM users are there in total in this account? | `6` |
| What is the name of the first role you found? | `PowerPlantAuditRole` |
| What is the access code you found inside the vault? | `TechoWasHere99` |
| What is the name of the second role, the one found in the vault file? | `PowerPlantOpsRole` |
| What is the flag returned once the Power Plant is unlocked? | <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{th3_f1n4l_sh0wd0wn}</code></details> |

---

## Recommended Rooms

- **[Security Principles](https://tryhackme.com/room/securityprinciples)**: covers least privilege and the foundational rules that keep identity access under control.
- **[Cloud Security Pitfalls](https://tryhackme.com/room/cloudsecuritypitfalls)**: covers the most common cloud misconfigurations and how defenders detect them.