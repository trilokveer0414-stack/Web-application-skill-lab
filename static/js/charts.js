const PALETTE = [
  "#4f46e5",
  "#7c3aed",
  "#0ea5e9",
  "#10b981",
  "#f59e0b",
  "#ec4899",
  "#64748b",
];

function escapeXml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function truncate(str, maxLen = 28) {
  if (str.length <= maxLen) return str;
  return str.slice(0, maxLen - 1).trimEnd() + "…";
}

export function renderBarChart(container, topics) {
  if (!topics || !topics.length) {
    container.innerHTML = `<p class="panel-hint">No topic data available.</p>`;
    return;
  }

  const maxFreq = Math.max(...topics.map((t) => t.frequency), 1);
  const rowHeight = 38;
  const padTop = 8;
  const padBottom = 10;
  const width = 460;
  const labelWidth = 175;
  const rightMargin = 58;
  const barMaxWidth = width - labelWidth - rightMargin;
  const height = padTop + topics.length * rowHeight + padBottom;

  const barsSvg = topics
    .map((topic, idx) => {
      const y = padTop + idx * rowHeight;
      const barWidth = Math.max(8, (topic.frequency / maxFreq) * barMaxWidth);
      const color = PALETTE[idx % PALETTE.length];
      const label = escapeXml(truncate(topic.name, 24));
      return `
        <g>
          <text x="0" y="${y + 20}" fill="var(--text-secondary)" font-size="12" font-weight="500">${label}</text>
          <rect x="${labelWidth}" y="${y + 6}" width="${barMaxWidth}" height="20" rx="6" fill="var(--surface-subtle)" />
          <rect x="${labelWidth}" y="${y + 6}" width="${barWidth.toFixed(1)}" height="20" rx="6" fill="${color}">
            <title>${escapeXml(topic.name)}: ${topic.frequency} question(s) (${topic.percentage}%)</title>
          </rect>
          <text x="${labelWidth + barMaxWidth + 8}" y="${y + 20}" fill="var(--text)" font-size="12" font-weight="700">${topic.frequency} (${topic.percentage}%)</text>
        </g>
      `;
    })
    .join("");

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Horizontal bar chart showing top topic frequencies">
      ${barsSvg}
    </svg>
  `;
}

export function renderDonutChart(container, questionTypes) {
  if (!questionTypes || !questionTypes.length) {
    container.innerHTML = `<p class="panel-hint">No question style data.</p>`;
    return;
  }

  const slices = questionTypes.slice(0, 6);
  const total = slices.reduce((sum, s) => sum + s.count, 0) || 1;
  const radius = 52;
  const strokeWidth = 22;
  const circumference = 2 * Math.PI * radius;
  let offset = 0;

  const circlesSvg = slices
    .map((item, idx) => {
      const fraction = item.count / total;
      const dashLen = fraction * circumference;
      const color = PALETTE[idx % PALETTE.length];
      const svg = `
        <circle
          cx="75"
          cy="75"
          r="${radius}"
          fill="none"
          stroke="${color}"
          stroke-width="${strokeWidth}"
          stroke-dasharray="${dashLen.toFixed(2)} ${circumference.toFixed(2)}"
          stroke-dashoffset="${(-offset).toFixed(2)}"
          transform="rotate(-90 75 75)"
        >
          <title>${escapeXml(item.type)}: ${item.count} (${item.percentage}%)</title>
        </circle>
      `;
      offset += dashLen;
      return svg;
    })
    .join("");

  const legendHtml = slices
    .map((item, idx) => {
      const color = PALETTE[idx % PALETTE.length];
      return `
        <li>
          <span class="legend-left">
            <span class="legend-swatch" style="background:${color}"></span>
            <span class="legend-label" title="${escapeXml(item.type)}">${escapeXml(item.type)}</span>
          </span>
          <span class="legend-val">${item.percentage}%</span>
        </li>
      `;
    })
    .join("");

  container.innerHTML = `
    <div class="donut-layout">
      <svg class="donut-svg" viewBox="0 0 150 150" role="img" aria-label="Donut chart showing question style distribution">
        <circle cx="75" cy="75" r="${radius}" fill="none" stroke="var(--surface-subtle)" stroke-width="${strokeWidth}" />
        ${circlesSvg}
        <text x="75" y="72" text-anchor="middle" fill="var(--text)" font-size="18" font-weight="700">${total}</text>
        <text x="75" y="88" text-anchor="middle" fill="var(--text-muted)" font-size="10">questions</text>
      </svg>
      <ul class="donut-legend">${legendHtml}</ul>
    </div>
  `;
}

export function renderYearChart(container, yearTrend) {
  if (!yearTrend || yearTrend.length < 2) {
    container.innerHTML = "";
    return false;
  }

  const maxCount = Math.max(...yearTrend.map((d) => d.count), 1);
  const width = 620;
  const height = 165;
  const padLeft = 34;
  const padRight = 24;
  const padTop = 24;
  const padBottom = 34;
  const plotW = width - padLeft - padRight;
  const plotH = height - padTop - padBottom;
  const step = plotW / yearTrend.length;
  const barW = Math.min(54, Math.max(18, step * 0.56));

  const barsSvg = yearTrend
    .map((item, idx) => {
      const cx = padLeft + step * idx + step / 2;
      const x = cx - barW / 2;
      const h = Math.max(6, (item.count / maxCount) * plotH);
      const y = padTop + plotH - h;
      return `
        <g>
          <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${h.toFixed(1)}" rx="6" fill="var(--accent)" opacity="0.88">
            <title>${item.year}: ${item.count} question(s)</title>
          </rect>
          <text x="${cx.toFixed(1)}" y="${(y - 6).toFixed(1)}" text-anchor="middle" fill="var(--text)" font-size="12" font-weight="700">${item.count}</text>
          <text x="${cx.toFixed(1)}" y="${height - 10}" text-anchor="middle" fill="var(--text-secondary)" font-size="12" font-weight="600">${item.year}</text>
        </g>
      `;
    })
    .join("");

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Bar chart showing number of questions per exam year">
      <line x1="${padLeft}" y1="${padTop + plotH}" x2="${width - padRight}" y2="${padTop + plotH}" stroke="var(--border-strong)" stroke-width="1.5" />
      ${barsSvg}
    </svg>
  `;
  return true;
}
