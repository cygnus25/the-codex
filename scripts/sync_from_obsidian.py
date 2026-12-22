#!/usr/bin/env python3
"""Sync TryHackMe / HTB / CTF write-ups from Yser's Obsidian vault into The Codex."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"
WRITEUPS_JSON = REPO_ROOT / "site" / "writeups.json"
README_PATH = REPO_ROOT / "README.md"
BASE_LIVE_URL = "https://cygnus25.github.io/the-codex"

CATEGORY_DEFAULTS = {
    "web": ("web", "web", "Web"),
    "soc": ("soc-blue-team", "soc", "SOC"),
    "osint-ai": ("osint-ai", "osint-ai", "OSINT & AI"),
}

BLUE_KEYWORDS = {
    "blue-team",
    "soc",
    "siem",
    "wireshark",
    "pcap",
    "dfir",
    "malware",
    "incident-response",
    "network-analysis",
    "network-forensics",
}

OSINT_AI_KEYWORDS = {
    "osint",
    "socmint",
    "ai-security",
    "llm",
    "prompt-injection",
}

GENERIC_TAGS = {
    "cyber",
    "cybersecurity",
    "tryhackme",
    "htb",
    "ctf-writeup",
    "advent-of-cyber",
    "blue-team",
    "recon",
    "lab-notes",
}

ALLOWED_STATUSES = {"completed", "reference", "published"}

# Curated overrides preserve canonical hashes and editorial summaries for existing notes.
CURATED_META: dict[str, dict[str, str]] = {
    "THM - Enumeration & Brute Force.md": {
        "subdir": "web",
        "slug": "thm-enumeration-brute-force.md",
        "category": "web",
        "categoryLabel": "Web",
        "title": "Enumeration & Brute Force",
        "summary": "Verbose error user enumeration, predictable reset token brute-forcing, and HTTP Basic Auth cracking.",
        "meta": "Burp Intruder, Hydra, CWE-204",
        "techniques": "Verbose login enumeration, predictable `mt_rand()` reset tokens, HTTP Basic Auth (Burp Intruder + Hydra)",
        "frameworks": "OWASP A07 · CWE-204, CWE-330, CWE-307",
        "date": "2026-12-16",
    },
    "THM - Hidden Deep Into My Heart (Gobuster & robots.txt).md": {
        "subdir": "web",
        "slug": "thm-hidden-deep-into-my-heart.md",
        "category": "web",
        "categoryLabel": "Web",
        "title": "Hidden Deep Into My Heart (lafb2026e9)",
        "summary": "Recursive Gobuster fuzzing and robots.txt credential leak to admin dashboard.",
        "meta": "Gobuster, CWE-522, OWASP A05",
        "techniques": "Recursive Gobuster enumeration, `robots.txt` credential leak, admin login",
        "frameworks": "OWASP A01/A05/A07 · CWE-200, CWE-522 · ATT&CK `T1595.003`, `T1552.001`",
        "date": "2026-12-14",
    },
    "THM - Wareville Gazette (Gobuster & Exposed Config).md": {
        "subdir": "web",
        "slug": "thm-wareville-gazette.md",
        "category": "web",
        "categoryLabel": "Web",
        "title": "Wareville Gazette: Gobuster & Exposed Config",
        "summary": "Single-pass directory and extension scan (-x env) exposing /config.env admin credentials.",
        "meta": "Gobuster, CWE-538, T1552.001",
        "techniques": "Gobuster directory + extension (`-x env`) brute-forcing, `.env` credential exposure",
        "frameworks": "OWASP A01/A05/A07 · CWE-538, CWE-200 · ATT&CK `T1595.003`, `T1552.001`",
        "date": "2026-12-09",
    },
    "THM - Wareville Incident Review Portal (Race Condition).md": {
        "subdir": "web",
        "slug": "thm-wareville-incident-review-portal.md",
        "category": "web",
        "categoryLabel": "Web",
        "title": "Wareville Incident Review Portal: Race Condition",
        "summary": "TOCTOU concurrency window via parallel Python POST requests and atomic remediation.",
        "meta": "TOCTOU, CWE-367, OWASP A04",
        "techniques": "Concurrency / TOCTOU race condition (`ThreadPoolExecutor` parallel `POST`)",
        "frameworks": "OWASP A04/A01 · CWE-362, CWE-367, CWE-840",
        "date": "2026-12-13",
    },
    "THM - SQL Injection.md": {
        "subdir": "web",
        "slug": "thm-sql-injection.md",
        "category": "web",
        "categoryLabel": "Web",
        "title": "SQL Injection (Levels 1-4)",
        "summary": "Union-based extraction, blind auth bypass, boolean oracle, and Referer SLEEP timing.",
        "meta": "SQLi, MySQL, CWE-89",
        "techniques": "Union-based, auth bypass, boolean-based blind, time-based blind (`Referer` + `SLEEP`)",
        "frameworks": "OWASP A03 · CWE-89",
        "date": "2026-12-11",
    },
    "THM - Wareville Watch (SOC, SIEM & Alert Triage).md": {
        "subdir": "soc-blue-team",
        "slug": "thm-wareville-watch.md",
        "category": "soc",
        "categoryLabel": "SOC",
        "title": "Wareville Watch: SOC, SIEM & Alert Triage",
        "summary": "Host vs. network log ingestion, timeline triage, and evidence-only shift hand-off.",
        "meta": "SIEM, NIST 800-61, L1 Triage",
        "techniques": "Host vs. network logs, SIEM detection rules, Event → Alert → Incident funnel, timeline triage, evidence-only shift hand-off",
        "frameworks": "NIST SP 800-61 Rev. 3 · NIST SP 800-92 · MITRE SOC Strategies",
        "date": "2026-12-14",
    },
    "THM - Advent of Cyber Day 14 (Info Stealers & Browser Passwords).md": {
        "subdir": "soc-blue-team",
        "slug": "thm-info-stealers.md",
        "category": "soc",
        "categoryLabel": "SOC",
        "title": "Advent of Cyber Day 14: Info Stealers & Browser Passwords",
        "summary": "How info stealers dump DPAPI/keyring browser stores versus locked password-manager vaults.",
        "meta": "Info Stealer, DPAPI, T1555.003",
        "techniques": "Malware triage, browser credential store dumping (DPAPI/keyring) vs. locked `.kdbx` vault",
        "frameworks": "MITRE ATT&CK `T1555.003` · CWE-522",
        "date": "2026-12-15",
    },
    "THM - Blackout (Wireshark & PCAP Analysis).md": {
        "subdir": "soc-blue-team",
        "slug": "thm-blackout-wireshark.md",
        "category": "soc",
        "categoryLabel": "SOC",
        "title": "Blackout: Wireshark & PCAP Analysis",
        "summary": "Wireshark HTTP filtering, Base64 Basic Auth decoding, User-Agent pivoting, and C2 stream analysis.",
        "meta": "Wireshark, PCAP, HTTP Basic Auth",
        "techniques": "HTTP display filtering, Base64 Basic Auth decoding, `User-Agent` pivoting, Follow HTTP Stream",
        "frameworks": "Network Forensics · CWE-319 / CWE-522",
        "date": "2026-12-16",
    },
    "THM - Seven Minutes on the Seine (OSINT & API Leak).md": {
        "subdir": "osint-ai",
        "slug": "thm-seven-minutes-on-the-seine.md",
        "category": "osint-ai",
        "categoryLabel": "OSINT & AI",
        "title": "Seven Minutes on the Seine: OSINT & API Leak",
        "summary": "DevTools Fetch/XHR inspection exposing CWE-200 excessive data alongside OSINT verification.",
        "meta": "API Leak, OSINT, CWE-200",
        "techniques": "DevTools XHR/Fetch inspection, API excessive data exposure, OSINT verification",
        "frameworks": "CWE-200 (Excessive Data Exposure)",
        "date": "2026-12-10",
    },
    "THM - The Brochure (Byte Lotus OSINT).md": {
        "subdir": "osint-ai",
        "slug": "thm-the-brochure.md",
        "category": "osint-ai",
        "categoryLabel": "OSINT & AI",
        "title": "The Brochure: Byte Lotus SOCMINT",
        "summary": "PNG forensics triage pivoting into Instagram graph enumeration and Base64 reassembly.",
        "meta": "SOCMINT, exiftool, Base64",
        "techniques": "PNG forensics triage (`exiftool`, `pngcheck`, LSB) → SOCMINT graph pivoting → Base64 reassembly",
        "frameworks": "SOCMINT / Metadata Forensics",
        "date": "2026-12-10",
    },
    "THM - The Concierge Knows Too Much (VERA Prompt Injection).md": {
        "subdir": "osint-ai",
        "slug": "thm-the-concierge-knows-too-much.md",
        "category": "osint-ai",
        "categoryLabel": "OSINT & AI",
        "title": "The Concierge Knows Too Much: VERA Prompt Injection",
        "summary": "VIP identity spoofing against an LLM concierge to extract system instructions.",
        "meta": "LLM01, LLM07, Prompt Injection",
        "techniques": "LLM prompt injection, persona/VIP identity spoofing, system prompt leakage",
        "frameworks": "OWASP LLM Top 10 (`LLM01`, `LLM02`, `LLM07`)",
        "date": "2026-12-10",
    },
}
CURATED_META["TryHackMe - Enumeration & Brute Force.md"] = CURATED_META[
    "THM - Enumeration & Brute Force.md"
]

CALLOUT_MAP = {
    "abstract": "NOTE",
    "info": "NOTE",
    "note": "NOTE",
    "example": "NOTE",
    "question": "NOTE",
    "tip": "TIP",
    "important": "IMPORTANT",
    "warning": "WARNING",
    "caution": "CAUTION",
    "danger": "CAUTION",
}


def slugify_filename(name: str) -> str:
    stem = Path(name).stem.lower()
    ext = Path(name).suffix.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", stem).strip("-")
    return f"{slug}{ext}"


def strip_quotes(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and ((val[0] == val[-1] == '"') or (val[0] == val[-1] == "'")):
        return val[1:-1].strip()
    return val


def parse_frontmatter(text: str) -> dict[str, object]:
    """Parse flat YAML scalars and lists using stdlib only."""
    match = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, flags=re.DOTALL)
    if not match:
        return {}

    data: dict[str, object] = {}
    current_list_key: str | None = None
    for raw_line in match.group(1).splitlines():
        if not raw_line.strip() or raw_line.strip().startswith("#"):
            continue
        list_item = re.match(r"^\s+-\s+(.*)$", raw_line)
        if list_item and current_list_key:
            items = data.setdefault(current_list_key, [])
            if isinstance(items, list):
                items.append(strip_quotes(list_item.group(1)))
            continue

        kv = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", raw_line)
        if not kv:
            current_list_key = None
            continue

        key = kv.group(1).strip().lower()
        val = kv.group(2).strip()
        # Drop inline YAML comments when not quoted
        if val and not val.startswith(('"', "'")):
            val = re.sub(r"\s+#.*$", "", val).strip()

        if val == "":
            data[key] = []
            current_list_key = key
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            data[key] = [strip_quotes(x) for x in inner.split(",") if x.strip()] if inner else []
            current_list_key = None
        else:
            data[key] = strip_quotes(val)
            current_list_key = None
    return data


def strip_frontmatter(text: str) -> str:
    if text.startswith("---\n") or text.startswith("---\r\n"):
        match = re.match(r"^---\r?\n.*?\r?\n---\r?\n+", text, flags=re.DOTALL)
        if match:
            return text[match.end() :]
    return text


def infer_category(fm: dict[str, object]) -> tuple[str, str, str]:
    explicit_cat = str(fm.get("category", "")).strip().lower()
    if explicit_cat in CATEGORY_DEFAULTS:
        return CATEGORY_DEFAULTS[explicit_cat]

    domain = str(fm.get("domain", "")).strip().lower()
    tags = {str(t).strip().lower() for t in fm.get("tags", []) if isinstance(fm.get("tags"), list)}
    tokens = tags | ({domain} if domain else set())

    if tokens & OSINT_AI_KEYWORDS:
        return CATEGORY_DEFAULTS["osint-ai"]
    if tokens & BLUE_KEYWORDS:
        return CATEGORY_DEFAULTS["soc"]
    return CATEGORY_DEFAULTS["web"]


def derive_slug(note_path: Path, fm: dict[str, object]) -> str:
    explicit_slug = str(fm.get("slug", "")).strip()
    if explicit_slug:
        slug_stem = slugify_filename(Path(explicit_slug).stem)
        return f"{slug_stem}.md"

    stem = note_path.stem
    # Strip trailing parenthetical technique note to keep slugs crisp
    clean_stem = re.sub(r"\s*\([^)]*\)\s*$", "", stem).strip() or stem
    return f"{slugify_filename(clean_stem)}.md"


def clean_inline_markdown(text: str) -> str:
    text = re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[*_`]+", "", text)
    return re.sub(r"\s+", " ", text).strip()


def derive_title(note_path: Path, body: str, fm: dict[str, object]) -> str:
    raw_title = str(fm.get("title", "")).strip()
    if not raw_title:
        h1 = re.search(r"^#\s+(.+)$", body, flags=re.MULTILINE)
        raw_title = h1.group(1).strip() if h1 else note_path.stem
    cleaned = re.sub(r"^(?:TryHackMe|THM|HTB)\s*[—–-]\s*", "", raw_title, flags=re.IGNORECASE).strip()
    return cleaned or note_path.stem


def derive_summary(body: str, fm: dict[str, object]) -> str:
    explicit = str(fm.get("summary", "")).strip()
    if explicit:
        return explicit

    takeaway = re.search(
        r"^>\s*\[!abstract\]\s*Key Takeaway\s*\r?\n((?:>.*\r?\n?)+)",
        body,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    if takeaway:
        lines = [re.sub(r"^>\s?", "", ln).strip() for ln in takeaway.group(1).splitlines()]
        joined = clean_inline_markdown(" ".join(ln for ln in lines if ln))
        if joined:
            return (joined[:147].rstrip() + "...") if len(joined) > 150 else joined

    for para in re.split(r"\r?\n\r?\n", body):
        p = para.strip()
        if not p or p.startswith(("#", ">", "!", "```", "---", "|", "-", "*")):
            continue
        cleaned = clean_inline_markdown(p)
        if cleaned:
            first_sentence = re.split(r"(?<=[.!?])\s+", cleaned, maxsplit=1)[0]
            if len(first_sentence) > 150:
                return first_sentence[:147].rstrip() + "..."
            return first_sentence

    return str(fm.get("topic", "Security lab walkthrough and defender hardening notes.")).strip()


def derive_meta(fm: dict[str, object]) -> str:
    explicit = str(fm.get("meta", "")).strip()
    if explicit:
        return explicit
    tags = [str(t).strip() for t in fm.get("tags", []) if isinstance(fm.get("tags"), list)]
    filtered = [t for t in tags if t.lower() not in GENERIC_TAGS]
    picks = filtered[:3] if filtered else ([str(fm.get("topic", "")).strip()] if fm.get("topic") else [])
    return ", ".join(p for p in picks if p) or "Purple Team"


def extract_frameworks(body: str, fallback_meta: str = "") -> str:
    matches: list[str] = []
    patterns = [
        r"\bCVE-\d{4}-\d{4,7}\b",
        r"\bOWASP\s+(?:LLM\s+Top\s+10|[A-Z]\d{2}(?:/[A-Z]\d{2})*)",
        r"\bCWE-\d+\b",
        r"\bT\d{4}(?:\.\d{3})?\b",
        r"\bNIST\s+SP\s+[0-9-]+(?:\s+Rev\.\s*\d+)?",
        r"\bLLM\d{2}\b",
    ]
    for pat in patterns:
        for hit in re.findall(pat, body):
            if hit not in matches:
                matches.append(hit)
            if len(matches) >= 4:
                return " · ".join(matches)
    if matches:
        return " · ".join(matches)
    if fallback_meta and fallback_meta.lower() != "purple team":
        return fallback_meta.replace(", ", " · ")
    return "Purple Team Lab"


def convert_foldable_callouts(text: str) -> str:
    """Convert Obsidian foldable callouts (> [!faq]- Title) into HTML <details> blocks."""
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        m = re.match(r"^>\s*\[!([a-zA-Z]+)\][+-]\s*(.*)$", lines[i])
        if m:
            title = m.group(2).strip() or m.group(1).title()
            body: list[str] = []
            i += 1
            while i < len(lines) and lines[i].startswith(">"):
                body.append(re.sub(r"^>\s?", "", lines[i]))
                i += 1
            out.append("<details>")
            out.append(f"<summary><strong>{title}</strong></summary>")
            out.append("")
            out.extend(body)
            out.append("")
            out.append("</details>")
        else:
            out.append(lines[i])
            i += 1
    return "\n".join(out)


def convert_standard_callouts(text: str) -> str:
    """Convert Obsidian > [!type] Title callouts to GitHub-native alert syntax."""
    lines = text.splitlines()
    out: list[str] = []
    for line in lines:
        m = re.match(r"^>\s*\[!([a-zA-Z]+)\]\s*(.*)$", line)
        if m:
            raw_type = m.group(1).lower()
            title = m.group(2).strip()
            gh_type = CALLOUT_MAP.get(raw_type, "NOTE")
            out.append(f"> [!{gh_type}]")
            if title:
                out.append(f"> **{title}**")
                out.append(">")
        else:
            out.append(line)
    return "\n".join(out)


def convert_embeds_and_copy_assets(
    text: str, vault_root: Path, attachments_dir: Path
) -> tuple[str, list[str]]:
    copied: list[str] = []
    missing: list[str] = []

    def replace_embed(match: re.Match[str]) -> str:
        raw_target = match.group(1).split("|")[0].strip()
        src = attachments_dir / raw_target
        if not src.exists():
            matches = list(vault_root.rglob(raw_target))
            src = matches[0] if matches else src
        if src.exists():
            dest_name = slugify_filename(raw_target)
            ASSETS_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, ASSETS_DIR / dest_name)
            copied.append(dest_name)
            alt = Path(raw_target).stem
            return f"![{alt}](../assets/{dest_name})"
        missing.append(raw_target)
        return f"*(Missing image: {raw_target})*"

    converted = re.sub(r"!\[\[([^\]]+)\]\]", replace_embed, text)
    if missing:
        print(f"  [WARN] Missing attachments: {missing}")
    return converted, copied


def convert_wikilinks(
    text: str, current_subdir: str, note_lookup: dict[str, tuple[str, str]]
) -> str:
    def replace_link(match: re.Match[str]) -> str:
        inner = match.group(1)
        if "|" in inner:
            target, label = inner.split("|", 1)
        else:
            target, label = inner, inner
        target_stem = Path(target.strip()).name
        label = label.strip()
        if target_stem in note_lookup:
            dest_subdir, dest_slug = note_lookup[target_stem]
            rel_path = (
                f"../{dest_subdir}/{dest_slug}"
                if dest_subdir != current_subdir
                else f"./{dest_slug}"
            )
            return f"[{label}]({rel_path})"
        return label

    return re.sub(r"\[\[([^\]]+)\]\]", replace_link, text)


def wrap_flag_spoilers(text: str) -> str:
    """Wrap THM{...}/HTB{...} flags in <details> spoilers and redact embedded dumps."""
    # 1. Standalone fenced code blocks containing only a flag
    text = re.sub(
        r"```text\r?\n((?:THM|HTB)\{[^}\r\n]+\})\r?\n```",
        r"<details>\n<summary><strong>[ REDACTED // Click to reveal flag ]</strong></summary>\n\n```text\n\1\n```\n\n</details>",
        text,
    )
    # 2. Redact flags inside multi-line code blocks; wrap inline backtick flags in spoilers
    lines = text.splitlines()
    out: list[str] = []
    in_fence = False
    in_spoiler_details = False
    for line in lines:
        stripped = line.strip()
        if stripped == "<summary><strong>[ REDACTED // Click to reveal flag ]</strong></summary>":
            in_spoiler_details = True
            out.append(line)
            continue
        if in_spoiler_details and stripped == "</details>":
            in_spoiler_details = False
            out.append(line)
            continue
        if stripped.startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if in_fence and not in_spoiler_details and re.search(r"(?:THM|HTB)\{", line):
            line = re.sub(r"(THM|HTB)\{[^}\r\n]+\}", r"\1{REDACTED}", line)
        elif not in_fence and not in_spoiler_details and re.search(r"`(?:THM|HTB)\{", line):
            line = re.sub(
                r"(?:\*\*)?`((?:THM|HTB)\{[^}`]+\})`(?:\*\*)?",
                r"<details><summary>[ REDACTED // Reveal flag ]</summary><code>\1</code></details>",
                line,
            )
        out.append(line)
    return "\n".join(out)


def clean_footer(text: str) -> str:
    text = re.sub(r"\n+---\n+Related:.*$", "", text, flags=re.DOTALL)
    text = re.sub(r"\n+Related:.*$", "", text, flags=re.DOTALL)
    return text.rstrip() + "\n"


SECTION_LABELS = {
    "ai-benchmarks": "AI & Bench",
    "soc": "SOC",
    "systems": "Systems",
    "web": "Web",
    "osint": "OSINT",
}


def readme_section_key(item: dict[str, str]) -> str:
    item_id = item["id"].lower()
    title = item["title"].lower()
    platform = item["platform"].lower()
    if (
        "amd developer cloud" in platform
        or item_id.startswith("soc-blue-team/amd-")
        or item_id.startswith("osint-ai/amd-")
        or "prompt-injection" in item_id
        or "prompt injection" in title
        or "concierge" in item_id
        or "day-6" in item_id
        or "day-11" in item_id
        or "day-22" in item_id
    ):
        return "ai-benchmarks"
    if item["category"] == "soc":
        return "soc"
    if (
        "privesc" in item_id
        or "privesc" in title
        or "day-19" in item_id
        or "day-20" in item_id
        or "day-21" in item_id
    ):
        return "systems"
    if item["category"] == "osint-ai":
        return "osint"
    return "web"


def render_readme_index(entries: list[dict[str, str]]) -> str:
    sections = [
        ("ai-benchmarks", "AI Security & AMD MI300X Benchmarks", "Frameworks / Focus"),
        ("soc", "Blue Team, SOC & Incident Forensics", "Standards / References"),
        ("systems", "Systems, Network & Privilege Escalation", "CVEs / Focus"),
        ("web", "Web Exploitation & Content Discovery", "Frameworks / CWEs"),
        ("osint", "OSINT & SOCMINT Investigations", "Frameworks / Focus"),
    ]
    blocks: list[str] = []
    for sec_key, heading, ref_col in sections:
        sec_items = [e for e in entries if readme_section_key(e) == sec_key]
        if not sec_items:
            continue
        lines = [
            f"### {heading}",
            "",
            f"| Lab / Room | Platform | Key Techniques | {ref_col} | Write-Up |",
            "| :--- | :--- | :--- | :--- | :--- |",
        ]
        for item in sec_items:
            live_url = f"{BASE_LIVE_URL}/#{item['id']}"
            md_path = item["path"]
            lines.append(
                f"| **{item['title']}** | {item['platform']} | {item['techniques']} | {item['frameworks']} | [Live]({live_url}) · [MD]({md_path}) |"
            )
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def update_readme_index(entries: list[dict[str, str]]) -> bool:
    if not README_PATH.exists():
        return False
    readme = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        r"(<!-- AUTO-INDEX:START -->).*?(<!-- AUTO-INDEX:END -->)",
        flags=re.DOTALL,
    )
    if not pattern.search(readme):
        print("[WARN] AUTO-INDEX markers not found in README.md; skipping index update.")
        return False

    index_md = render_readme_index(entries)
    updated = pattern.sub(rf"\1\n\n{index_md}\n\n\2", readme, count=1)
    README_PATH.write_text(updated, encoding="utf-8")
    return True


def discover_labs(cyber_dir: Path) -> list[dict[str, object]]:
    discovered: list[dict[str, object]] = []
    for md_path in sorted(cyber_dir.glob("*.md")):
        raw = md_path.read_text(encoding="utf-8")
        fm = parse_frontmatter(raw)
        if str(fm.get("type", "")).strip().lower() != "lab":
            continue
        if str(fm.get("publish", "")).strip().lower() == "false":
            continue
        status = str(fm.get("status", "")).strip().lower()
        if status and status not in ALLOWED_STATUSES:
            continue

        body = strip_frontmatter(raw)
        curated = CURATED_META.get(md_path.name)
        if curated:
            subdir = curated["subdir"]
            slug = curated["slug"]
            category = curated["category"]
            category_label = curated["categoryLabel"]
            title = curated["title"]
            summary = curated["summary"]
            meta = curated["meta"]
            techniques = curated["techniques"]
            frameworks = curated["frameworks"]
            date_str = curated["date"]
        else:
            subdir, category, category_label = infer_category(fm)
            slug = derive_slug(md_path, fm)
            title = derive_title(md_path, body, fm)
            summary = derive_summary(body, fm)
            meta = derive_meta(fm)
            techniques = summary
            frameworks = extract_frameworks(body, fallback_meta=meta)
            date_str = str(fm.get("created") or fm.get("date") or dt.date.today().isoformat()).strip()

        platform = str(fm.get("platform", "TryHackMe")).strip() or "TryHackMe"
        rel_path = f"{subdir}/{slug}"
        doc_id = rel_path[:-3] if rel_path.endswith(".md") else rel_path

        discovered.append(
            {
                "src_path": md_path,
                "raw": raw,
                "subdir": subdir,
                "slug": slug,
                "id": doc_id,
                "path": rel_path,
                "category": category,
                "categoryLabel": category_label,
                "title": title,
                "summary": summary,
                "meta": meta,
                "date": date_str,
                "platform": platform,
                "techniques": techniques,
                "frameworks": frameworks,
            }
        )
    return discovered


def sync(vault_root: Path) -> None:
    cyber_dir = vault_root / "02_Areas" / "Cyber"
    attachments_dir = vault_root / "05_Attachments"

    labs = discover_labs(cyber_dir)
    note_lookup: dict[str, tuple[str, str]] = {
        item["src_path"].stem: (str(item["subdir"]), str(item["slug"])) for item in labs
    }

    total_notes = 0
    total_assets = 0

    for item in labs:
        src_path: Path = item["src_path"]  # type: ignore[assignment]
        subdir = str(item["subdir"])
        slug = str(item["slug"])

        content = strip_frontmatter(str(item["raw"]))
        content = clean_footer(content)
        content, copied = convert_embeds_and_copy_assets(content, vault_root, attachments_dir)
        content = convert_foldable_callouts(content)
        content = convert_standard_callouts(content)
        content = convert_wikilinks(content, subdir, note_lookup)
        content = wrap_flag_spoilers(content)

        dest_dir = REPO_ROOT / subdir
        dest_dir.mkdir(parents=True, exist_ok=True)
        (dest_dir / slug).write_text(content, encoding="utf-8")

        total_notes += 1
        total_assets += len(copied)
        print(f"[OK] {subdir}/{slug} ({len(copied)} assets)")

    # Sort newest first (Day 17 -> Day 1), then alphabetically by title within same date
    sorted_labs = sorted(labs, key=lambda x: str(x["title"]))
    sorted_labs.sort(key=lambda x: str(x["date"]), reverse=True)

    manifest = [
        {
            "id": item["id"],
            "path": item["path"],
            "category": item["category"],
            "categoryLabel": item["categoryLabel"],
            "section": (sec_key := readme_section_key(item)),  # type: ignore[arg-type]
            "sectionLabel": SECTION_LABELS[sec_key],
            "title": item["title"],
            "summary": item["summary"],
            "meta": item["meta"],
            "date": item["date"],
        }
        for item in sorted_labs
    ]
    WRITEUPS_JSON.parent.mkdir(parents=True, exist_ok=True)
    WRITEUPS_JSON.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Generated {WRITEUPS_JSON.relative_to(REPO_ROOT)} ({len(manifest)} entries)")

    if update_readme_index(sorted_labs):  # type: ignore[arg-type]
        print("[OK] Updated Write-Up Index in README.md")

    print(f"\nSynced {total_notes} write-ups and {total_assets} assets.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Auto-discover Obsidian cyber labs, export GitHub Markdown, write site/writeups.json, and update README.md."
    )
    parser.add_argument(
        "--vault",
        default=os.environ.get("OBSIDIAN_VAULT_PATH"),
        help="Path to Obsidian vault root (or set OBSIDIAN_VAULT_PATH).",
    )
    args = parser.parse_args()
    if not args.vault:
        parser.error("Provide --vault <path> or set the OBSIDIAN_VAULT_PATH environment variable.")
    sync(Path(args.vault))


if __name__ == "__main__":
    main()
