# TryHackMe — Advent of Cyber (Day 20): Casing the Joint (Nmap, Banner Grabbing & Port Knocking)

> [!NOTE]
> **Key Takeaway**
>
> Mapped Wareville's seized power grid server (`10.144.154.64`) methodically from default TCP scanning to a hidden, firewall-gated control channel. A full 65,535-port scan exposed **`1225/tcp` (filtered)**, HTML source inspection on port `80` revealed a **UDP relay on port `40311`**, version scanning fingerprinted **`GridManager/1.6.1`** on port `8080`, raw netcat banner grabbing on port `3000` leaked Techo's comms flag, and a UDP script/version scan on `40311/udp` uncovered the exact port-knock sequence **`24, 12, 2026`** that unlocked port `1225/tcp` and yielded the final proof-of-access flag.

---

## Scenario Overview

It is Week 3 of Advent of Cyber 2026. Techo has seized Wareville's power grid control server (`10.144.154.64`) and cut power across the town. Before McSkidy and Echo can reclaim the grid, they need full network reconnaissance on the target to locate the Bandits' hidden control channel.

```mermaid
flowchart LR
    A["1. Default & Full TCP Scan<br/>nmap / nmap -p-"] --> B["Open: 22, 80, 3000, 8080<br/>Filtered: 1225/tcp"]
    B --> C["2. Web Source (Port 80)<br/>Hint: UDP 40311"]
    B --> D["3. Version Scan (Port 8080)<br/>GridManager/1.6.1"]
    B --> E["4. Banner Grab (Port 3000)<br/>Techo-Relay v3.1 + Flag 1"]
    C --> F["5. UDP Scan (40311/udp)<br/>Knock: 24, 12, 2026"]
    F --> G["6. Port Knock + nc 1225<br/>Control Channel Unlocked + Flag 2"]
```

### Target Details

| Field | Value |
|---|---|
| **Target IP** | `10.144.154.64` |
| **Title** | `AOC_2026_Nmap_v6` |
| **Tools Used** | `nmap`, `curl`, browser (`view-source`), `nc` (netcat) |

---

## Step 1 — Default & Full TCP Port Scans

Start with Nmap's default scan, which probes the 1,000 most common TCP ports:

```bash
nmap 10.144.154.64
```

![aoc-day20-nmap-default-scan](../assets/aoc-day20-nmap-default-scan.png)

Four open TCP ports respond:

| Port | State | Service (Nmap Guess) |
|---|---|---|
| `22/tcp` | `open` | `ssh` |
| `80/tcp` | `open` | `http` |
| `3000/tcp` | `open` | `ppp` |
| `8080/tcp` | `open` | `http-proxy` |

To catch services outside the top 1,000 ports, scan all 65,535 TCP ports with `-p-`:

```bash
nmap -p- 10.144.154.64
```

![aoc-day20-nmap-full-tcp-scan](../assets/aoc-day20-nmap-full-tcp-scan.png)

The full sweep reveals a fifth port of interest: **`1225/tcp` (`filtered`, `slinkysearch`)**. Unlike the 65,530 `closed` ports (which actively returned a TCP `RST`), `1225/tcp` is silently gated by a firewall rule—a strong candidate for the hidden control channel.

---

## Step 2 — Reading the Power Grid Operations Dashboard (Port 80)

Checking the web service in a browser or with `curl` reveals the tampered Wareville Power Grid Operations Dashboard:

```bash
curl http://10.144.154.64
```

![aoc-day20-web-dashboard](../assets/aoc-day20-web-dashboard.png)

![aoc-day20-curl-dashboard](../assets/aoc-day20-curl-dashboard.png)

Inspecting the raw HTML source (`view-source:http://10.144.154.64/`) exposes an HTML comment left behind on line 26:

```html
<!-- grid relay still broadcasting on UDP 40311, kill it later -->
```

![aoc-day20-view-source](../assets/aoc-day20-view-source.jpg)

---

## Step 3 — Service & Version Detection (Port 8080)

The default scan only guesses service names from well-known port numbers. Adding `-sV` sends service probes to identify the real software and version string on port `8080`:

```bash
nmap -sV -p 8080 10.144.154.64
```

![aoc-day20-nmap-sv-8080](../assets/aoc-day20-nmap-sv-8080.png)

The server returns:

- **`8080/tcp open http-proxy GridManager/1.6.1`**

From the raw HTTP fingerprint, the page responds with `Server: GridManager/1.6.1` and serves the Wareville Power Grid management console. In a real assessment, an exact version string like this is the starting point for CVE and patch-status checks.

---

## Step 4 — Banner Grabbing Port 3000 with Netcat

Some services announce sensitive data immediately on connection. Using `nc` (netcat) to grab the raw banner from port `3000`:

```bash
nc 10.144.154.64 3000
```

![aoc-day20-nc-port-3000](../assets/aoc-day20-nc-port-3000.png)

The port is not `ppp` at all (Nmap's default guess)—it is **`Techo-Relay v3.1`**, a crew-only comms daemon that immediately leaks the first flag in its greeting banner:

<details>
<summary><strong>Techo-Relay Banner Flag (Port 3000)</strong></summary>

<details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{b4nd1t_c0mms_l3ak3d}</code></details>

</details>

---

## Step 5 — UDP Scanning the Grid Relay Beacon (Port 40311)

Because UDP is connectionless (no three-way handshake), Nmap requires elevated privileges to send raw UDP probes and combines well with version detection (`-sV`) and default scripts (`-sC`):

```bash
sudo nmap -sUVC -p 40311 10.144.154.64
```

![aoc-day20-nmap-udp-40311](../assets/aoc-day20-nmap-udp-40311.png)

The `GRID RELAY BEACON` replies on `40311/udp` with the unlock instructions for the filtered control channel:

```text
**** GRID RELAY BEACON ****
Wareville Power-Grid Relay Frequency 40311
have found the grid relay broadcast!
control channel is locked down.
open the control channel (port 1225),
knock in order: 24, 12, 2026
**** END TRANSMISSION ****
```

---

## Step 6 — Port Knocking to Unlock Port 1225

Port knocking keeps a port firewalled until a client hits a predefined sequence of closed ports in exact order within a time window. Chaining three fast Nmap probes with `&&` ensures strict sequential execution:

```bash
nmap -Pn -n -p 24 10.144.154.64 && nmap -Pn -n -p 12 10.144.154.64 && nmap -Pn -n -p 2026 10.144.154.64
```

![aoc-day20-port-knock-sequence](../assets/aoc-day20-port-knock-sequence.png)

- **`-Pn`** skips host discovery so each probe fires immediately.
- **`-n`** skips reverse DNS lookup so latency stays minimal (each scan completed in `~0.12–0.14s`).
- **`&&`** guarantees port `12` is only hit after `24`, and `2026` only after `12`.

---

## Step 7 — Connecting to the Unlocked Control Channel (Port 1225)

Re-scanning port `1225` confirms the firewall rule opened it for our IP:

```bash
nmap -p 1225 10.144.154.64
```

![aoc-day20-nmap-1225-open](../assets/aoc-day20-nmap-1225-open.png)

Result: **`1225/tcp open slinkysearch`**. Connecting with netcat retrieves the proof-of-access flag:

```bash
nc 10.144.154.64 1225
```

![aoc-day20-nc-port-1225-flag](../assets/aoc-day20-nc-port-1225-flag.png)

<details>
<summary><strong>Final Flag (Port 1225)</strong></summary>

<details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{f0und_th3_w4y_1n}</code></details>

</details>

---

## Summary of Answers

| Question | Answer |
|---|---|
| How many TCP ports were open on the initial nmap scan? | `4` |
| What version string does the service on port 8080 report? | `GridManager/1.6.1` |
| What flag does the Techo-relay service on port 3000 reveal in its banner? | <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{b4nd1t_c0mms_l3ak3d}</code></details> |
| What is the port-knock sequence broadcast by the Techo-relay on UDP 40311? | `24, 12, 2026` |
| Which TCP port opens after a successful knock? | `1225` |
| What is the final flag from the uncovered service? | <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{f0und_th3_w4y_1n}</code></details> |

---

## Recommended Rooms

- **[Nmap](https://tryhackme.com/room/nmap04)** *(Recommended by this room)* — Full deep dive into Nmap scan types, timing, output formats, and NSE scripts.
- **Nmap Live Host Discovery** — Learn ARP, ICMP, TCP, and UDP host discovery techniques behind `-Pn` and ping sweeps.
- **Nmap Basic Port Scans** — Understand TCP Connect (`-sT`), SYN (`-sS`), and UDP (`-sU`) scan mechanics in detail.
- **Nmap Advanced Port Scans** — Cover Null, FIN, Xmas, Maimon, ACK, Window, and Custom scans for firewall evasion and mapping.
- **Network Services** — Practice enumerating real services beyond port guesses (SMB, Telnet, FTP, and banner grabbing).
- **Passive Reconnaissance** & **Active Reconnaissance** — Build the habit of pairing `curl`/`view-source` inspection with active network probing.