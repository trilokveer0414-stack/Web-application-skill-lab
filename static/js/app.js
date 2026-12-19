import { SAMPLE_PAPERS } from "./samples.js";
import { renderBarChart, renderDonutChart, renderYearChart } from "./charts.js";

const STORAGE_KEYS = {
  theme: "pyq_analyzer_theme",
  history: "pyq_analyzer_history",
};

const MAX_HISTORY_ITEMS = 15;

const state = {
  config: {
    appName: "Previous Year Question Analyzer",
    defaultTopN: 5,
    maxTopN: 10,
    maxInputChars: 100000,
  },
  lastResult: null,
  lastInput: "",
  toastTimer: null,
};

const el = {
  appTitle: document.getElementById("app-title"),
  themeToggleBtn: document.getElementById("theme-toggle-btn"),
  historyToggleBtn: document.getElementById("history-toggle-btn"),
  historyCount: document.getElementById("history-count"),
  historyDrawer: document.getElementById("history-drawer"),
  drawerBackdrop: document.getElementById("drawer-backdrop"),
  closeDrawerBtn: document.getElementById("close-drawer-btn"),
  clearHistoryBtn: document.getElementById("clear-history-btn"),
  historyList: document.getElementById("history-list"),
  sampleChips: document.getElementById("sample-chips"),
  dropZone: document.getElementById("drop-zone"),
  questionsInput: document.getElementById("questions-input"),
  fileUpload: document.getElementById("file-upload"),
  liveQuestionCount: document.getElementById("live-question-count"),
  charCount: document.getElementById("char-count"),
  topNSelect: document.getElementById("top-n-select"),
  topicHintsInput: document.getElementById("topic-hints-input"),
  clearBtn: document.getElementById("clear-btn"),
  analyzeBtn: document.getElementById("analyze-btn"),
  analyzeBtnLabel: document.getElementById("analyze-btn-label"),
  btnSpinner: document.getElementById("btn-spinner"),
  errorBanner: document.getElementById("error-banner"),
  errorMessage: document.getElementById("error-message"),
  emptyState: document.getElementById("empty-state"),
  resultsContent: document.getElementById("results-content"),
  resultsHeading: document.getElementById("results-heading"),
  resultsSubtitle: document.getElementById("results-subtitle"),
  kpiGrid: document.getElementById("kpi-grid"),
  topicsList: document.getElementById("topics-list"),
  barChartContainer: document.getElementById("bar-chart-container"),
  donutChartContainer: document.getElementById("donut-chart-container"),
  yearTrendCard: document.getElementById("year-trend-card"),
  yearChartContainer: document.getElementById("year-chart-container"),
  repeatedCard: document.getElementById("repeated-card"),
  repeatedBadge: document.getElementById("repeated-badge"),
  repeatedList: document.getElementById("repeated-list"),
  tipsList: document.getElementById("tips-list"),
  otherTopicsDetails: document.getElementById("other-topics-details"),
  otherTopicsCount: document.getElementById("other-topics-count"),
  otherTopicsList: document.getElementById("other-topics-list"),
  copyMdBtn: document.getElementById("copy-md-btn"),
  downloadCsvBtn: document.getElementById("download-csv-btn"),
  downloadJsonBtn: document.getElementById("download-json-btn"),
  printBtn: document.getElementById("print-btn"),
  toast: document.getElementById("toast"),
};

function escapeHtml(text) {
  return String(text ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function escapeRegex(str) {
  return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function highlightKeywords(text, keywords) {
  let safe = escapeHtml(text);
  if (!keywords || !keywords.length) return safe;
  const unique = [...new Set(keywords.filter((k) => k && k.length >= 2))]
    .sort((a, b) => b.length - a.length)
    .slice(0, 6);
  if (!unique.length) return safe;
  const pattern = new RegExp(`\\b(${unique.map((k) => escapeRegex(escapeHtml(k))).join("|")})\\b`, "gi");
  safe = safe.replace(pattern, "<mark>$1</mark>");
  return safe;
}

function showToast(message) {
  el.toast.textContent = message;
  el.toast.hidden = false;
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => {
    el.toast.hidden = true;
  }, 2400);
}

function setError(message) {
  if (!message) {
    el.errorBanner.hidden = true;
    el.errorMessage.textContent = "";
    return;
  }
  el.errorMessage.textContent = message;
  el.errorBanner.hidden = false;
}

function setLoading(isLoading) {
  el.analyzeBtn.disabled = isLoading;
  el.btnSpinner.hidden = !isLoading;
  const topN = Number(el.topNSelect.value) || 5;
  el.analyzeBtnLabel.textContent = isLoading ? "Analyzing…" : `Analyze Top ${topN} Topics`;
}

function updateInputMeta() {
  const text = el.questionsInput.value;
  const charLen = text.length;
  const limit = state.config.maxInputChars;

  el.charCount.textContent = `${charLen.toLocaleString()} / ${limit.toLocaleString()} chars`;
  el.charCount.classList.toggle("char-limit-warn", charLen > limit);

  const lines = text
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter((l) => l.length >= 6 && !/^[-=*_#\s]{3,}$/.test(l) && !/^-*\s*(paper|exam|year|set)?\s*(19|20)\d{2}\s*-*$/i.test(l));
  el.liveQuestionCount.textContent =
    lines.length === 1 ? "1 line detected" : `${lines.length} lines detected`;
}

/* Theme */
function initTheme() {
  const saved = localStorage.getItem(STORAGE_KEYS.theme);
  const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  const theme = saved === "dark" || saved === "light" ? saved : prefersDark ? "dark" : "light";
  document.documentElement.setAttribute("data-theme", theme);
}

function toggleTheme() {
  const current = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
  const next = current === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  localStorage.setItem(STORAGE_KEYS.theme, next);
}

/* Sample Papers */
function renderSampleChips() {
  el.sampleChips.innerHTML = SAMPLE_PAPERS.map(
    (s) => `<button type="button" class="chip-btn" data-sample-id="${escapeHtml(s.id)}">${escapeHtml(s.label)}</button>`
  ).join("");

  el.sampleChips.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-sample-id]");
    if (!btn) return;
    const sample = SAMPLE_PAPERS.find((s) => s.id === btn.dataset.sampleId);
    if (!sample) return;
    el.questionsInput.value = sample.text;
    setError("");
    updateInputMeta();
    runAnalysis();
  });
}

/* History */
function loadHistory() {
  try {
    const raw = localStorage.getItem(STORAGE_KEYS.history);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function saveHistory(items) {
  try {
    localStorage.setItem(STORAGE_KEYS.history, JSON.stringify(items.slice(0, MAX_HISTORY_ITEMS)));
  } catch {
    // Ignore storage quota errors
  }
  renderHistoryBadge(items.length);
}

function renderHistoryBadge(count) {
  if (count > 0) {
    el.historyCount.textContent = String(count);
    el.historyCount.hidden = false;
  } else {
    el.historyCount.hidden = true;
  }
}

function pushHistoryEntry(inputText, topicHints, result) {
  const history = loadHistory();
  const topName = result.topTopics?.[0]?.name || "Exam Analysis";
  const entry = {
    id: `${Date.now()}`,
    timestamp: new Date().toISOString(),
    title: topName,
    totalQuestions: result.summary.totalQuestions,
    topN: result.summary.topN,
    inputText,
    topicHints,
    result,
  };
  const updated = [entry, ...history].slice(0, MAX_HISTORY_ITEMS);
  saveHistory(updated);
}

function formatRelativeTime(iso) {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  return d.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function renderHistoryDrawer() {
  const items = loadHistory();
  renderHistoryBadge(items.length);
  if (!items.length) {
    el.historyList.innerHTML = `<div class="history-empty">No saved analyses yet. Run an analysis to save it locally.</div>`;
    return;
  }

  el.historyList.innerHTML = items
    .map(
      (item) => `
      <div class="history-item" data-history-id="${escapeHtml(item.id)}">
        <div class="history-item-title">#1 ${escapeHtml(item.title)}</div>
        <div class="history-item-meta">${item.totalQuestions} questions · Top ${item.topN} · ${escapeHtml(formatRelativeTime(item.timestamp))}</div>
        <div class="history-item-actions">
          <span class="expand-hint">Load report</span>
          <button type="button" class="text-btn danger-text" data-delete-id="${escapeHtml(item.id)}">Delete</button>
        </div>
      </div>
    `
    )
    .join("");
}

function openHistoryDrawer() {
  renderHistoryDrawer();
  el.drawerBackdrop.hidden = false;
  el.historyDrawer.hidden = false;
}

function closeHistoryDrawer() {
  el.drawerBackdrop.hidden = true;
  el.historyDrawer.hidden = true;
}

/* API */
async function fetchConfig() {
  try {
    const res = await fetch("/api/health");
    if (!res.ok) return;
    const data = await res.json();
    if (data && data.config) {
      state.config = { ...state.config, ...data.config };
      el.appTitle.textContent = state.config.appName;
      document.title = state.config.appName;
      if ([3, 5, 7, 10].includes(state.config.defaultTopN)) {
        el.topNSelect.value = String(state.config.defaultTopN);
      }
      setLoading(false);
      updateInputMeta();
    }
  } catch {
    // Keep defaults if health check fails temporarily
  }
}

async function runAnalysis() {
  const rawText = el.questionsInput.value;
  if (!rawText.trim()) {
    setError("Please paste at least one past exam question or select a sample paper.");
    el.questionsInput.focus();
    return;
  }
  if (rawText.length > state.config.maxInputChars) {
    setError(`Input exceeds the ${state.config.maxInputChars.toLocaleString()} character limit.`);
    return;
  }

  const topN = Number(el.topNSelect.value) || 5;
  const topicHints = el.topicHintsInput.value.trim();

  setError("");
  setLoading(true);
  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        questions: rawText,
        topN,
        topicHints,
      }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.error || "Unable to analyze questions. Please try again.");
    }

    state.lastResult = data;
    state.lastInput = rawText;
    pushHistoryEntry(rawText, topicHints, data);
    renderResults(data);
  } catch (err) {
    setError(err instanceof Error ? err.message : "Network error while contacting the server.");
  } finally {
    setLoading(false);
  }
}

/* Rendering Results */
function priorityBadgeClass(priority) {
  if (priority === "High Priority") return "badge-high";
  if (priority === "Medium Priority") return "badge-medium";
  return "badge-low";
}

function renderResults(data) {
  const { summary, topTopics, otherTopics, questionTypes, yearTrend, repeatedQuestions, studyTips } = data;

  el.emptyState.hidden = true;
  el.resultsContent.hidden = false;

  el.resultsHeading.textContent = `Top ${summary.topN} Most Frequently Tested Topics`;
  el.resultsSubtitle.textContent = `Analyzed ${summary.totalQuestions} question(s) across ${summary.uniqueTopicsFound} detected topic(s).`;

  // KPI strip
  const kpis = [
    {
      label: "Questions Analyzed",
      value: summary.totalQuestions,
      sub: `${summary.uniqueTopicsFound} topics found`,
    },
    {
      label: `Top ${summary.topN} Coverage`,
      value: `${summary.topCoveragePercentage}%`,
      sub: "Share of all questions",
    },
    {
      label: "Years Detected",
      value: summary.yearsCovered.length ? summary.yearsCovered.length : "—",
      sub: summary.yearsCovered.length
        ? `${summary.yearsCovered[0]}–${summary.yearsCovered[summary.yearsCovered.length - 1]}`
        : "Add years like [2023]",
    },
    {
      label: "Similar Repeats",
      value: summary.repeatedPairsCount,
      sub: summary.totalMarks ? `${summary.totalMarks} total marks` : `Top style: ${summary.dominantQuestionType}`,
    },
  ];

  el.kpiGrid.innerHTML = kpis
    .map(
      (k) => `
      <div class="kpi-card">
        <div class="kpi-label">${escapeHtml(k.label)}</div>
        <div class="kpi-value">${escapeHtml(k.value)}</div>
        <div class="kpi-sub" title="${escapeHtml(k.sub)}">${escapeHtml(k.sub)}</div>
      </div>
    `
    )
    .join("");

  // Ranked topic cards
  const maxFreq = Math.max(...topTopics.map((t) => t.frequency), 1);
  el.topicsList.innerHTML = topTopics
    .map((topic, idx) => {
      const widthPct = Math.max(8, Math.round((topic.frequency / maxFreq) * 100));
      const rankClass = topic.rank <= 5 ? `rank-${topic.rank}` : "";
      const marksTag =
        topic.totalMarks !== null && topic.totalMarks !== undefined
          ? `<span class="badge badge-slate">${topic.totalMarks} marks</span>`
          : "";
      const kwHtml = (topic.keywords || [])
        .map((kw) => `<span class="kw-chip">${escapeHtml(kw)}</span>`)
        .join("");
      const yearsHtml = (topic.years || [])
        .map((yr) => `<span class="year-chip">${yr}</span>`)
        .join("");
      const qHtml = (topic.questions || [])
        .map((q) => {
          const metaParts = [
            `Q${q.id}`,
            q.type,
            q.year ? `Year ${q.year}` : null,
            q.marks ? `${q.marks} marks` : null,
          ].filter(Boolean);
          return `
            <div class="topic-q-item">
              <div class="topic-q-text">${highlightKeywords(q.text, q.matchedKeywords || topic.keywords)}</div>
              <div class="topic-q-meta">${metaParts.map((p) => `<span>${escapeHtml(p)}</span>`).join(" · ")}</div>
            </div>
          `;
        })
        .join("");

      const expanded = idx === 0;
      return `
        <article class="topic-card ${rankClass}">
          <button
            type="button"
            class="topic-summary-row"
            aria-expanded="${expanded}"
            data-toggle-topic="${idx}"
          >
            <div class="topic-top-line">
              <div class="topic-title-wrap">
                <span class="rank-badge">#${topic.rank}</span>
                <h3 class="topic-name">${escapeHtml(topic.name)}</h3>
              </div>
              <div class="topic-stats">
                ${marksTag}
                <span class="freq-pill">${topic.frequency} q (${topic.percentage}%)</span>
                <span class="badge ${priorityBadgeClass(topic.priority)}">${escapeHtml(topic.priority)}</span>
              </div>
            </div>

            <div class="progress-track" aria-hidden="true">
              <div class="progress-fill" style="width: ${widthPct}%"></div>
            </div>

            <div class="topic-meta-line">
              <div class="tag-row">
                ${yearsHtml}
                ${kwHtml}
              </div>
              <span class="expand-hint">${expanded ? "Hide questions ▲" : `View ${topic.questions.length} question(s) ▼`}</span>
            </div>
          </button>

          <div class="topic-questions" id="topic-questions-${idx}" ${expanded ? "" : "hidden"}>
            ${qHtml}
          </div>
        </article>
      `;
    })
    .join("");

  // Charts
  renderBarChart(el.barChartContainer, topTopics);
  renderDonutChart(el.donutChartContainer, questionTypes);
  const showYears = renderYearChart(el.yearChartContainer, yearTrend);
  el.yearTrendCard.hidden = !showYears;

  // Repeated questions
  if (repeatedQuestions && repeatedQuestions.length) {
    el.repeatedCard.hidden = false;
    el.repeatedBadge.textContent = `${repeatedQuestions.length} pair(s)`;
    el.repeatedList.innerHTML = repeatedQuestions
      .map((pair) => {
        const metaA = [pair.questionA.year ? `${pair.questionA.year}` : null, `Q${pair.questionA.id}`].filter(Boolean).join(" · ");
        const metaB = [pair.questionB.year ? `${pair.questionB.year}` : null, `Q${pair.questionB.id}`].filter(Boolean).join(" · ");
        return `
          <div class="repeated-item">
            <div class="repeated-head">
              <strong>${pair.similarity}% similar</strong>
              <span class="badge badge-slate">${escapeHtml((pair.sharedTerms || []).join(", "))}</span>
            </div>
            <div class="repeated-pair">
              <div><strong>${escapeHtml(metaA)}:</strong> ${escapeHtml(pair.questionA.text)}</div>
              <div><strong>${escapeHtml(metaB)}:</strong> ${escapeHtml(pair.questionB.text)}</div>
            </div>
          </div>
        `;
      })
      .join("");
  } else {
    el.repeatedCard.hidden = true;
  }

  // Study tips
  el.tipsList.innerHTML = (studyTips || []).map((tip) => `<li>${escapeHtml(tip)}</li>`).join("");

  // Other topics
  if (otherTopics && otherTopics.length) {
    el.otherTopicsDetails.hidden = false;
    el.otherTopicsCount.textContent = String(otherTopics.length);
    el.otherTopicsList.innerHTML = otherTopics
      .map(
        (t) => `<span class="other-topic-pill"><strong>${escapeHtml(t.name)}</strong> · ${t.frequency} (${t.percentage}%)</span>`
      )
      .join("");
  } else {
    el.otherTopicsDetails.hidden = true;
  }

  // Scroll smoothly into view on compact viewports
  if (window.innerWidth <= 1040) {
    el.resultsContent.scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

/* Exports */
function buildMarkdownReport(data) {
  const { summary, topTopics, studyTips } = data;
  const lines = [
    `# Previous Year Question Analysis Report`,
    ``,
    `- **Questions Analyzed:** ${summary.totalQuestions}`,
    `- **Unique Topics Detected:** ${summary.uniqueTopicsFound}`,
    `- **Top ${summary.topN} Coverage:** ${summary.topCoveragePercentage}%`,
  ];
  if (summary.yearsCovered.length) {
    lines.push(`- **Years Covered:** ${summary.yearsCovered.join(", ")}`);
  }
  lines.push(``, `## Top ${summary.topN} Most Frequently Tested Topics`, ``);
  lines.push(`| Rank | Topic | Frequency | Share | Priority | Years |`);
  lines.push(`| :--- | :--- | :---: | :---: | :--- | :--- |`);
  for (const t of topTopics) {
    lines.push(
      `| #${t.rank} | ${t.name} | ${t.frequency} | ${t.percentage}% | ${t.priority} | ${t.years.join(", ") || "—"} |`
    );
  }
  lines.push(``, `## Recommended Revision Plan`, ``);
  for (const tip of studyTips || []) {
    lines.push(`- ${tip}`);
  }
  return lines.join("\n");
}

function buildCsvReport(data) {
  const esc = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const rows = [["Rank", "Topic", "Frequency", "Percentage", "Total Marks", "Priority", "Years", "Keywords"]];
  for (const t of [...data.topTopics, ...(data.otherTopics || [])]) {
    rows.push([
      t.rank,
      t.name,
      t.frequency,
      `${t.percentage}%`,
      t.totalMarks ?? "",
      t.priority,
      (t.years || []).join(" "),
      (t.keywords || []).join("; "),
    ]);
  }
  return rows.map((r) => r.map(esc).join(",")).join("\n");
}

function triggerDownload(content, filename, mimeType) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

/* File Loading */
function loadUploadedFile(file) {
  if (!file) return;
  const maxBytes = state.config.maxInputChars * 4;
  if (file.size > maxBytes) {
    setError(`File is too large. Please upload a text file under ${Math.round(maxBytes / 1024)} KB.`);
    return;
  }
  const reader = new FileReader();
  reader.onload = () => {
    el.questionsInput.value = String(reader.result || "");
    setError("");
    updateInputMeta();
    showToast(`Loaded "${file.name}"`);
  };
  reader.onerror = () => {
    setError("Could not read the selected file.");
  };
  reader.readAsText(file);
}

/* Event Bindings */
function bindEvents() {
  el.themeToggleBtn.addEventListener("click", toggleTheme);

  el.historyToggleBtn.addEventListener("click", openHistoryDrawer);
  el.closeDrawerBtn.addEventListener("click", closeHistoryDrawer);
  el.drawerBackdrop.addEventListener("click", closeHistoryDrawer);

  el.clearHistoryBtn.addEventListener("click", () => {
    saveHistory([]);
    renderHistoryDrawer();
    showToast("History cleared");
  });

  el.historyList.addEventListener("click", (event) => {
    const deleteBtn = event.target.closest("[data-delete-id]");
    if (deleteBtn) {
      event.stopPropagation();
      const targetId = deleteBtn.dataset.deleteId;
      const updated = loadHistory().filter((item) => item.id !== targetId);
      saveHistory(updated);
      renderHistoryDrawer();
      return;
    }
    const card = event.target.closest("[data-history-id]");
    if (!card) return;
    const item = loadHistory().find((entry) => entry.id === card.dataset.historyId);
    if (!item) return;
    el.questionsInput.value = item.inputText || "";
    el.topicHintsInput.value = item.topicHints || "";
    el.topNSelect.value = String(item.topN || 5);
    updateInputMeta();
    state.lastResult = item.result;
    state.lastInput = item.inputText || "";
    renderResults(item.result);
    closeHistoryDrawer();
    showToast("Loaded saved analysis");
  });

  el.questionsInput.addEventListener("input", () => {
    setError("");
    updateInputMeta();
  });

  el.questionsInput.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
      event.preventDefault();
      runAnalysis();
    }
  });

  el.topNSelect.addEventListener("change", () => {
    setLoading(false);
  });

  el.clearBtn.addEventListener("click", () => {
    el.questionsInput.value = "";
    el.topicHintsInput.value = "";
    setError("");
    updateInputMeta();
    el.questionsInput.focus();
  });

  el.analyzeBtn.addEventListener("click", runAnalysis);

  el.fileUpload.addEventListener("change", (event) => {
    const file = event.target.files?.[0];
    loadUploadedFile(file);
    el.fileUpload.value = "";
  });

  // Drag & drop
  ["dragenter", "dragover"].forEach((evtName) => {
    el.dropZone.addEventListener(evtName, (e) => {
      e.preventDefault();
      el.dropZone.classList.add("drag-active");
    });
  });
  ["dragleave", "drop"].forEach((evtName) => {
    el.dropZone.addEventListener(evtName, (e) => {
      e.preventDefault();
      el.dropZone.classList.remove("drag-active");
    });
  });
  el.dropZone.addEventListener("drop", (e) => {
    const file = e.dataTransfer?.files?.[0];
    if (file) loadUploadedFile(file);
  });

  // Accordion toggle inside results
  el.topicsList.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-toggle-topic]");
    if (!btn) return;
    const idx = btn.dataset.toggleTopic;
    const target = document.getElementById(`topic-questions-${idx}`);
    if (!target) return;
    const isExpanded = btn.getAttribute("aria-expanded") === "true";
    btn.setAttribute("aria-expanded", String(!isExpanded));
    target.hidden = isExpanded;
    const hint = btn.querySelector(".expand-hint");
    if (hint) {
      const qCount = target.querySelectorAll(".topic-q-item").length;
      hint.textContent = !isExpanded ? "Hide questions ▲" : `View ${qCount} question(s) ▼`;
    }
  });

  // Exports
  el.copyMdBtn.addEventListener("click", async () => {
    if (!state.lastResult) return;
    const md = buildMarkdownReport(state.lastResult);
    try {
      await navigator.clipboard.writeText(md);
      showToast("Markdown summary copied!");
    } catch {
      triggerDownload(md, "question-analysis.md", "text/markdown;charset=utf-8");
      showToast("Downloaded Markdown summary");
    }
  });

  el.downloadCsvBtn.addEventListener("click", () => {
    if (!state.lastResult) return;
    triggerDownload(buildCsvReport(state.lastResult), "question-analysis.csv", "text/csv;charset=utf-8");
    showToast("CSV downloaded");
  });

  el.downloadJsonBtn.addEventListener("click", () => {
    if (!state.lastResult) return;
    triggerDownload(
      JSON.stringify(state.lastResult, null, 2),
      "question-analysis.json",
      "application/json;charset=utf-8"
    );
    showToast("JSON downloaded");
  });

  el.printBtn.addEventListener("click", () => window.print());

  // Escape closes drawer
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !el.historyDrawer.hidden) {
      closeHistoryDrawer();
    }
  });
}

function init() {
  initTheme();
  renderSampleChips();
  renderHistoryBadge(loadHistory().length);
  bindEvents();
  updateInputMeta();
  fetchConfig();
}

init();
