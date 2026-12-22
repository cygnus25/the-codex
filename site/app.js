import { ASCII_ATHENA } from "./ascii.js?v=20261215";

let WRITEUPS = [];

const COMPANION_LABS = [
  {
    name: "soc-realdata-rocm",
    desc: "Zero-synthetic SOC benchmarks across OTRF, EVTX-ATTACK-SAMPLES, Loghub, SigmaHQ, and SpamAssassin on AMD MI300X (ROCm 10.2 + vLLM).",
    url: "https://github.com/cygnus25/soc-realdata-rocm",
    visibility: "Public",
  },
  {
    name: "log-triage-lora-rocm",
    desc: "Native bfloat16 LoRA fine-tuning pipeline for Qwen2.5-7B-Instruct on real Loghub + OTRF telemetry with leakage audit.",
    url: "https://github.com/cygnus25/log-triage-lora-rocm",
    visibility: "Public",
  },
  {
    name: "private-log-triage",
    desc: "3,840-call offline SOC log-triage benchmark testing prompt-injection bypasses and JSON schema reliability across 6 open-weight LLMs.",
    url: "https://github.com/cygnus25/private-log-triage",
    visibility: "Public",
  },
  {
    name: "sigma-rlvr-rocm",
    desc: "Verifiable-reward GRPO/RLVR post-training for Sigma detection rules on real Windows telemetry (MI300X / ROCm 10.2).",
    url: "https://github.com/cygnus25/sigma-rlvr-rocm",
    visibility: "Public",
  },
  {
    name: "sigma-rocm-bench",
    desc: "Execution-verified Sigma YAML detection rule generator and false-positive tuning benchmark on AMD MI300X.",
    url: "https://github.com/cygnus25/sigma-rocm-bench",
    visibility: "Public",
  },
  {
    name: "phish-triage-rocm",
    desc: "Offline Tier-1 SOC phishing .eml header analyzer and hybrid LLM triage benchmark on AMD MI300X.",
    url: "https://github.com/cygnus25/phish-triage-rocm",
    visibility: "Public",
  },
  {
    name: "sigma-copilot-local",
    desc: "Offline Sigma detection engineering CLI copilot powered by local Ollama Q4_K_M GGUF and pySigma verification.",
    url: "https://github.com/cygnus25/sigma-copilot-local",
    visibility: "Public",
  },
  {
    name: "soc-detection-casework-lab",
    desc: "5 Sigma v2 rules compiled to Sentinel KQL, Splunk SPL & Lucene across 213 real Windows EVTX records with NIST SP 800-61 case reports.",
    url: "https://github.com/cygnus25/soc-detection-casework-lab",
    visibility: "Public",
  },
  {
    name: "phishing-analysis-workbench",
    desc: "Offline Python stdlib .eml triage workbench for SPF/DKIM/DMARC auth checks, defanged URLs, attachment SHA-256, and 170 checks.",
    url: "https://github.com/cygnus25/phishing-analysis-workbench",
    visibility: "Public",
  },
  {
    name: "helpdesk-diagnostics-toolkit",
    desc: "Read-only Windows PowerShell endpoint diagnostics script and 5 Tier-1 ITIL/Service Desk SOP runbooks.",
    url: "https://github.com/cygnus25/helpdesk-diagnostics-toolkit",
    visibility: "Public",
  },
  {
    name: "soc-alert-triage-workbench",
    desc: "Structured L1 alert investigation workflow, IOC enrichment checklist, and case prioritisation.",
    visibility: "Private",
  },
  {
    name: "noc-fault-triage-lab",
    desc: "Baseline network traffic monitoring, log inspection, and disciplined escalation hand-offs.",
    visibility: "Private",
  },
  {
    name: "active-directory-helpdesk-lab",
    desc: "Offline Tier-1 AD/DNS/GPO planning and guarded PowerShell provisioning lab.",
    visibility: "Private",
  },
];

const dateFmt = new Intl.DateTimeFormat(undefined, {
  year: "numeric",
  month: "short",
  day: "2-digit",
});

function formatDate(iso) {
  const [y, m, d] = iso.split("-").map(Number);
  return dateFmt.format(new Date(Date.UTC(y, m - 1, d)));
}

const VALID_FILTERS = ["all", "ai-benchmarks", "soc", "systems", "web", "osint", "osint-ai"];
const params = new URLSearchParams(window.location.search);
let activeCategory = VALID_FILTERS.includes(params.get("category") || "")
  ? params.get("category")
  : "all";
let searchQuery = params.get("q") || "";
let statueMode = localStorage.getItem("statueMode") === "marble" ? "marble" : "ascii";

function syncQueryUrl() {
  const next = new URLSearchParams(window.location.search);
  if (activeCategory && activeCategory !== "all") {
    next.set("category", activeCategory);
  } else {
    next.delete("category");
  }
  if (searchQuery.trim()) {
    next.set("q", searchQuery.trim());
  } else {
    next.delete("q");
  }
  const qs = next.toString();
  const url = `${window.location.pathname}${qs ? `?${qs}` : ""}${window.location.hash}`;
  history.replaceState(null, "", url);
}

/* Render ASCII as SVG with every glyph placed on an exact 6x10 grid.
 * Positions come from the grid, not from the font's advance width, so the
 * bust keeps its true proportions at any zoom, DPI scaling, or fallback font. */
function mountAscii() {
  const svg = document.getElementById("ascii-athena");
  if (!svg) return;

  const CELL_W = 6;
  const CELL_H = 10;
  const rows = ASCII_ATHENA.split("\n");
  const cols = Math.max(...rows.map((r) => r.length));
  const esc = (c) => (c === "&" ? "&amp;" : c === "<" ? "&lt;" : c === ">" ? "&gt;" : c);

  const lines = rows
    .map((row, r) => {
      const xs = [];
      let text = "";
      for (let c = 0; c < row.length; c++) {
        if (row[c] === " ") continue;
        xs.push(c * CELL_W + CELL_W / 2);
        text += esc(row[c]);
      }
      if (!text) return "";
      return `<text x="${xs.join(" ")}" y="${r * CELL_H + CELL_H * 0.8}">${text}</text>`;
    })
    .join("");

  svg.setAttribute("viewBox", `0 0 ${cols * CELL_W} ${rows.length * CELL_H}`);
  svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
  svg.innerHTML = lines;
}

/* Spring-damped pointer + scroll parallax (per emil-design-eng: never raw 1:1 mouse jump) */
function initSpringParallax() {
  const reducedMotion =
    window.matchMedia("(prefers-reduced-motion: reduce)").matches ||
    params.get("reducedMotion") === "1";
  const coarsePointer = window.matchMedia("(pointer: coarse)").matches;
  if (reducedMotion) return;

  const planes = Array.from(document.querySelectorAll("[data-depth]"));
  const hero = document.querySelector(".hero");
  if (!planes.length || !hero) return;

  let targetX = 0;
  let targetY = 0;
  let currentX = 0;
  let currentY = 0;
  let scrollY = window.scrollY;
  let heroHeight = hero.offsetHeight || 720;
  let rafId = null;

  const tick = () => {
    const dx = targetX - currentX;
    const dy = targetY - currentY;
    currentX += dx * 0.12;
    currentY += dy * 0.12;

    if (scrollY <= heroHeight * 1.25) {
      for (const plane of planes) {
        const depth = parseFloat(plane.dataset.depth || "0");
        const ty = scrollY * depth * 0.18 + currentY * depth * 18;
        const tx = currentX * depth * 20;
        plane.style.transform = `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0)`;
      }
    }

    if (Math.abs(dx) > 0.0008 || Math.abs(dy) > 0.0008) {
      rafId = window.requestAnimationFrame(tick);
    } else {
      rafId = null;
    }
  };

  const wake = () => {
    if (!rafId) rafId = window.requestAnimationFrame(tick);
  };

  window.addEventListener(
    "scroll",
    () => {
      scrollY = window.scrollY;
      wake();
    },
    { passive: true }
  );

  window.addEventListener(
    "resize",
    () => {
      heroHeight = hero.offsetHeight || 720;
    },
    { passive: true }
  );

  if (!coarsePointer) {
    window.addEventListener(
      "pointermove",
      (e) => {
        targetX = e.clientX / window.innerWidth - 0.5;
        targetY = e.clientY / window.innerHeight - 0.5;
        wake();
      },
      { passive: true }
    );
  }
}

function initToggles() {
  if (localStorage.getItem("theme") === "light") {
    document.documentElement.setAttribute("data-theme", "light");
  }

  const themeBtn = document.getElementById("theme-toggle");
  const mediumBtn = document.getElementById("medium-toggle");
  const themeColorMeta = document.querySelector('meta[name="theme-color"]');
  const figurePlane = document.getElementById("figure-plane");

  const syncTheme = () => {
    const isLight = document.documentElement.getAttribute("data-theme") === "light";
    if (themeBtn) themeBtn.textContent = isLight ? "Paper" : "Noir";
    if (themeColorMeta) themeColorMeta.setAttribute("content", isLight ? "#f2f1ec" : "#0a0a0a");
  };

  const applyMedium = (animate) => {
    const asciiEl = document.getElementById("ascii-athena");
    const marbleEl = document.getElementById("marble-athena");
    const isMarble = statueMode === "marble";
    if (mediumBtn) mediumBtn.textContent = isMarble ? "Marble" : "ASCII";

    const commit = () => {
      if (asciiEl) asciiEl.hidden = isMarble;
      if (marbleEl) marbleEl.hidden = !isMarble;
    };

    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (animate && figurePlane && !reducedMotion) {
      figurePlane.classList.add("swapping");
      window.setTimeout(() => {
        commit();
        figurePlane.classList.remove("swapping");
      }, 95);
    } else {
      commit();
    }
  };

  syncTheme();
  applyMedium(false);

  themeBtn?.addEventListener("click", () => {
    const isLight = document.documentElement.getAttribute("data-theme") === "light";
    if (isLight) {
      document.documentElement.removeAttribute("data-theme");
      localStorage.setItem("theme", "dark");
    } else {
      document.documentElement.setAttribute("data-theme", "light");
      localStorage.setItem("theme", "light");
    }
    syncTheme();
  });

  mediumBtn?.addEventListener("click", () => {
    statueMode = statueMode === "ascii" ? "marble" : "ascii";
    localStorage.setItem("statueMode", statueMode);
    applyMedium(true);
  });
}

function matchesFilter(item, filterKey) {
  if (filterKey === "all") return true;
  if (filterKey === "osint-ai") return item.category === "osint-ai";
  return (item.section || item.category) === filterKey;
}

function updateFilterCounts() {
  document.querySelectorAll("[data-count-for]").forEach((el) => {
    const key = el.getAttribute("data-count-for") || "all";
    const count = WRITEUPS.filter((item) => matchesFilter(item, key)).length;
    el.textContent = String(count);
  });
}

function renderWriteups() {
  const listEl = document.getElementById("writeup-list");
  const countEl = document.getElementById("result-count");
  if (!listEl) return;

  const q = searchQuery.trim().toLowerCase();
  const filtered = WRITEUPS.filter((item) => {
    if (!matchesFilter(item, activeCategory)) return false;
    if (!q) return true;
    return `${item.title} ${item.summary} ${item.meta} ${item.categoryLabel} ${item.sectionLabel || ""}`
      .toLowerCase()
      .includes(q);
  });

  if (countEl) {
    countEl.textContent = `${filtered.length} ${filtered.length === 1 ? "Note" : "Notes"}`;
  }

  if (filtered.length === 0) {
    listEl.innerHTML = `<li class="ledger-empty" role="status">No matching write-ups. Clear the category filter or search query.</li>`;
    return;
  }

  listEl.innerHTML = filtered
    .map(
      (item) => `
      <li class="ledger-row">
        <a class="ledger-link" href="#${item.id}" data-open-id="${item.id}">
          <span class="ledger-date">${formatDate(item.date)}</span>
          <span class="ledger-cat">${item.sectionLabel || item.categoryLabel}</span>
          <span class="ledger-main">
            <span class="ledger-title">${item.title}</span>
            <span class="ledger-desc">${item.summary}</span>
          </span>
          <span class="ledger-meta" translate="no">${item.meta}</span>
        </a>
      </li>
    `
    )
    .join("");

  listEl.querySelectorAll("[data-open-id]").forEach((link) => {
    link.addEventListener("click", (e) => {
      // Allow Cmd/Ctrl/Shift/middle-click to open in a new tab naturally
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
      e.preventDefault();
      const id = link.getAttribute("data-open-id");
      if (id) openReader(id);
    });
  });
}

function renderLabs() {
  const listEl = document.getElementById("labs-list");
  if (!listEl) return;
  listEl.innerHTML = COMPANION_LABS.map((lab) => {
    if (lab.url) {
      return `
      <li class="ledger-row">
        <a class="ledger-link ledger-lab-link" href="${lab.url}" target="_blank" rel="noopener noreferrer">
          <span class="ledger-title" translate="no">${lab.name}</span>
          <span class="ledger-desc">${lab.desc}</span>
          <span class="ledger-meta" translate="no">${lab.visibility || "Public"} &#8599;</span>
        </a>
      </li>`;
    }
    return `
      <li class="ledger-row ledger-static ledger-lab-static">
        <span class="ledger-title" translate="no">${lab.name}</span>
        <span class="ledger-desc">${lab.desc}</span>
        <span class="ledger-meta" translate="no">${lab.visibility || "Private"}</span>
      </li>`;
  }).join("");
}

function transformAlerts(html) {
  return html.replace(
    /<blockquote>\s*<p>\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*<br\s*\/?>/gi,
    (_, kind) => `<blockquote><p><strong>${kind.toUpperCase()}</strong><br>`
  );
}

async function openReader(id, pushHash = true) {
  const item = WRITEUPS.find((w) => w.id === id);
  const dialog = document.getElementById("reader-dialog");
  const contentEl = document.getElementById("reader-content");
  const pathEl = document.getElementById("reader-path");
  const rawLink = document.getElementById("reader-raw-link");
  if (!item || !dialog || !contentEl) return;

  if (pathEl) pathEl.textContent = item.path;
  if (rawLink) rawLink.setAttribute("href", `./${item.path}`);
  contentEl.innerHTML = `<p class="ledger-empty">Loading ${item.path}…</p>`;

  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;

  if (pushHash && window.location.hash !== `#${item.id}`) {
    history.pushState(null, "", `${window.location.pathname}${window.location.search}#${item.id}`);
  }

  try {
    const res = await fetch(`./${item.path}`, { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    let md = await res.text();
    md = md.replace(/\(\.\.\/assets\//g, "(./assets/");
    md = md.replace(/\]\(\.\.\/(web|soc-blue-team|osint-ai)\/([^)]+)\.md\)/g, "](#$1/$2)");
    md = md.replace(/\]\(\.\/([^)]+)\.md\)/g, `](#${item.path.split("/")[0]}/$1)`);

    if (window.marked) {
      contentEl.innerHTML = transformAlerts(window.marked.parse(md));
      const mermaidBlocks = contentEl.querySelectorAll("pre code.language-mermaid");
      if (mermaidBlocks.length && window.mermaid) {
        mermaidBlocks.forEach((codeEl) => {
          const box = document.createElement("div");
          box.className = "mermaid";
          box.textContent = codeEl.textContent || "";
          codeEl.parentElement?.replaceWith(box);
        });
        const isLight = document.documentElement.getAttribute("data-theme") === "light";
        window.mermaid.initialize({
          startOnLoad: false,
          theme: isLight ? "neutral" : "dark",
          themeVariables: isLight
            ? { primaryColor: "#e8e7e0", primaryTextColor: "#121210", lineColor: "#52514c" }
            : { primaryColor: "#191917", primaryTextColor: "#eeede8", lineColor: "#9b9a94", primaryBorderColor: "#464641" },
        });
        await window.mermaid.run({ nodes: contentEl.querySelectorAll(".mermaid") });
      }
    } else {
      const pre = document.createElement("pre");
      pre.textContent = md;
      contentEl.innerHTML = "";
      contentEl.appendChild(pre);
    }
  } catch (err) {
    contentEl.innerHTML = `<p class="ledger-empty">Could not load ${item.path} (${err.message}). <a href="./${item.path}">Open raw Markdown file</a> or refresh to retry.</p>`;
  }
}

function initFiltersAndDialog() {
  const filterBtns = Array.from(document.querySelectorAll("[data-filter]"));
  const syncFilterButtons = () => {
    filterBtns.forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.getAttribute("data-filter") === activeCategory));
    });
  };
  syncFilterButtons();

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeCategory = btn.getAttribute("data-filter") || "all";
      syncFilterButtons();
      syncQueryUrl();
      renderWriteups();
    });
  });

  const searchInput = document.getElementById("writeup-search");
  if (searchInput && searchQuery) {
    searchInput.value = searchQuery;
  }
  searchInput?.addEventListener("input", (e) => {
    searchQuery = e.target.value || "";
    syncQueryUrl();
    renderWriteups();
  });

  const dialog = document.getElementById("reader-dialog");
  document.getElementById("reader-close")?.addEventListener("click", () => dialog?.close());

  dialog?.addEventListener("close", () => {
    if (window.location.hash) {
      history.pushState(null, "", window.location.pathname + window.location.search);
    }
  });

  /* Instant keyboard shortcut: per emil-design-eng, never animate keyboard-initiated focus */
  window.addEventListener("keydown", (e) => {
    if (e.key === "/" && !dialog?.open && document.activeElement !== searchInput && searchInput) {
      e.preventDefault();
      searchInput.focus();
    }
  });

  window.addEventListener("hashchange", () => {
    const hashId = window.location.hash.replace(/^#/, "");
    if (WRITEUPS.some((w) => w.id === hashId)) {
      openReader(hashId, false);
    } else if (!hashId && dialog?.open) {
      dialog.close();
    }
  });
}

async function loadWriteups() {
  const factEl = document.getElementById("fact-count");
  const countEl = document.getElementById("result-count");
  const listEl = document.getElementById("writeup-list");

  try {
    const res = await fetch("./site/writeups.json", { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    if (!Array.isArray(data)) throw new Error("Invalid manifest");

    WRITEUPS = data;
    if (factEl) {
      factEl.textContent = `${WRITEUPS.length} ${WRITEUPS.length === 1 ? "Note" : "Notes"}`;
    }
    updateFilterCounts();
    renderWriteups();

    const initialHash = window.location.hash.replace(/^#/, "");
    if (WRITEUPS.some((w) => w.id === initialHash)) {
      openReader(initialHash, false);
    }
  } catch (err) {
    if (factEl) factEl.textContent = "Unavailable";
    if (countEl) countEl.textContent = "Unavailable";
    if (listEl) {
      listEl.innerHTML = `<li class="ledger-empty" role="status">Could not load write-ups (${err.message}). Refresh to retry.</li>`;
    }
  }
}

document.addEventListener("DOMContentLoaded", () => {
  mountAscii();
  initToggles();
  initSpringParallax();
  renderLabs();
  initFiltersAndDialog();
  loadWriteups();
});
