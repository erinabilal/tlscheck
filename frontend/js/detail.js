const id = new URLSearchParams(window.location.search).get("id");
const content = document.getElementById("content");
const msg = document.getElementById("msg");
let chart = null;
let cachedHistory = [];

function row(label, value) {
  return `<dt>${esc(label)}</dt><dd>${esc(value == null || value === "" ? "-" : value)}</dd>`;
}

function buildExpiryProgress(notBefore, notAfter, daysRemaining) {
  if (!notBefore || !notAfter || daysRemaining == null) return "";
  const start = new Date(notBefore).getTime();
  const end = new Date(notAfter).getTime();
  const now = Date.now();
  if (isNaN(start) || isNaN(end) || end <= start) return "";
  const pct = Math.max(0, Math.min(100, Math.round(((end - now) / (end - start)) * 100)));
  let barColor = "var(--green)";
  if (daysRemaining < 0 || daysRemaining <= 7) barColor = "var(--red)";
  else if (daysRemaining <= 30) barColor = "var(--yellow)";

  return `
    <div class="progress-wrap">
      <div class="progress-labels">
        <span>Issued: ${esc(notBefore.slice(0, 10))}</span>
        <strong>${daysRemaining < 0 ? "Expired" : daysRemaining + " days left (" + pct + "% lifespan remaining)"}</strong>
        <span>Expires: ${esc(notAfter.slice(0, 10))}</span>
      </div>
      <div class="progress-track">
        <div class="progress-fill" style="width:${pct}%; background:${barColor};"></div>
      </div>
    </div>`;
}

function buildProtocolMatrix(supported) {
  const entries = Object.entries(supported || {});
  if (!entries.length) return "<p style='color:var(--text-muted)'>No protocol matrix available.</p>";
  return `<div class="proto-grid">${entries.map(([proto, ok]) => {
    const deprecated = proto === "TLSv1.0" || proto === "TLSv1.1";
    let stateText = "Not tested";
    let color = "var(--grey)";
    if (ok === true) {
      stateText = deprecated ? "Accepted (Weak)" : "Accepted";
      color = deprecated ? "var(--red)" : "var(--green)";
    } else if (ok === false) {
      stateText = deprecated ? "Rejected (Safe)" : "Rejected";
      color = deprecated ? "var(--green)" : "var(--yellow)";
    }
    return `
      <div class="proto-box">
        <span class="proto-name">${esc(proto)}</span>
        <span class="proto-state" style="color:${color}">${stateText}</span>
      </div>`;
  }).join("")}</div>`;
}

function render(service, r) {
  const c = r.certificate || {};
  const t = r.tls || {};
  const v = r.verification || {};
  const recs = (r.recommendations || []).map((x) => `<li>${esc(x)}</li>`).join("");
  const sansHtml = (c.sans && c.sans.length)
    ? `<div class="san-list">${c.sans.map((s) => `<span class="san-chip">${esc(s)}</span>`).join("")}</div>`
    : "-";
  const rawJson = JSON.stringify(r, null, 2);

  content.innerHTML = `
    <div class="panel">
      <div class="panel-header">
        <div>
          <h2 style="margin-bottom:4px;">${esc(service.host)}:${service.port} <span class="badge ${esc(r.status)}">${esc(r.status)}</span></h2>
          <span style="font-size:13px; color:var(--text-muted);">Last scanned: ${esc((r.checked_at || "").replace("T", " ").slice(0, 19))} UTC</span>
        </div>
        <button type="button" id="check-btn">Re-scan Now</button>
      </div>
      ${buildExpiryProgress(c.not_before, c.not_after, c.days_remaining)}
    </div>

    ${r.error ? `<div class="panel" style="border-left:4px solid var(--red);"><strong>Connection / Handshake Error:</strong> ${esc(r.error)}</div>` : ""}

    <div class="panel">
      <h3>Audit Findings &amp; Remediation Advice</h3>
      ${recs ? `<ul class="recs">${recs}</ul>` : '<p style="color:var(--green);font-weight:600;margin:0;">All security checks passed. No issues detected.</p>'}
    </div>

    <div class="grid-2">
      <div class="panel">
        <h3>X.509 Certificate Details</h3>
        <dl>
          ${row("Subject", c.subject)}
          ${row("Issuer", c.issuer)}
          ${row("Valid From", c.not_before)}
          ${row("Valid Until", c.not_after)}
          ${row("Days Remaining", c.days_remaining)}
          ${row("Public Key", [c.key_type, c.key_size ? c.key_size + " bits" : ""].filter(Boolean).join(" "))}
          ${row("Signature Alg", c.signature_algorithm)}
          ${row("Chain Verification", v.valid ? "Valid & Trusted" : "Failed (" + (v.reason || "unknown") + ")")}
          <dt>SANs (${(c.sans || []).length})</dt><dd>${sansHtml}</dd>
        </dl>
      </div>

      <div class="panel">
        <h3>TLS Handshake &amp; Protocol Support</h3>
        <dl>
          ${row("Negotiated Protocol", t.negotiated_version)}
          ${row("Cipher Suite", t.cipher)}
          ${row("Cipher Strength", t.cipher_bits ? t.cipher_bits + " bits" : null)}
        </dl>
        <h4 style="margin:16px 0 4px; font-size:13px; color:var(--text-muted); text-transform:uppercase;">Supported TLS Versions</h4>
        ${buildProtocolMatrix(t.supported_versions)}
      </div>
    </div>

    <div class="panel">
      <div class="panel-header" style="margin-bottom:0;">
        <h3 style="margin:0;">Raw Inspection JSON</h3>
        <button type="button" class="secondary small" id="copy-json-btn">Copy JSON</button>
      </div>
      <pre class="json-box" id="raw-json">${esc(rawJson)}</pre>
    </div>
  `;

  document.getElementById("check-btn").addEventListener("click", async (ev) => {
    const btn = ev.target;
    btn.disabled = true;
    btn.textContent = "Scanning...";
    try {
      await api.checkNow(id);
      showToast("TLS scan refreshed");
    } catch (e) {
      msg.textContent = e.message;
    }
    load();
  });

  document.getElementById("copy-json-btn").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(rawJson);
      showToast("Copied JSON to clipboard");
    } catch {
      showToast("Could not copy JSON");
    }
  });
}

function drawChart(history) {
  cachedHistory = history;
  const isDark = document.documentElement.getAttribute("data-theme") === "dark";
  const gridColor = isDark ? "rgba(255,255,255,0.08)" : "rgba(0,0,0,0.08)";
  const textColor = isDark ? "#8b949e" : "#5a6475";
  const lineColor = isDark ? "#58a6ff" : "#3b6fd4";

  const labels = history.map((h) => (h.checked_at || "").replace("T", " ").slice(0, 16));
  const data = history.map((h) => h.days_remaining);
  if (chart) chart.destroy();
  chart = new Chart(document.getElementById("chart"), {
    type: "line",
    data: {
      labels: labels,
      datasets: [{
        label: "Days remaining",
        data: data,
        borderColor: lineColor,
        backgroundColor: lineColor,
        tension: 0.25,
        pointRadius: 4
      }]
    },
    options: {
      plugins: { legend: { labels: { color: textColor } } },
      scales: {
        x: { ticks: { color: textColor }, grid: { color: gridColor } },
        y: { ticks: { color: textColor }, grid: { color: gridColor }, title: { display: true, text: "Days", color: textColor } }
      }
    }
  });
}

window.addEventListener("themechange", () => {
  if (cachedHistory.length) drawChart(cachedHistory);
});

async function load() {
  if (!id) { msg.textContent = "No service id in the URL."; return; }
  msg.textContent = "";
  try {
    const service = await api.getService(id);
    let result = null;
    try { result = await api.latest(id); } catch (e) { /* no check yet */ }
    if (result) render(service, result);
    else content.innerHTML = `<div class="panel"><h2>${esc(service.host)}</h2><p>Initial TLS check is still running. Refreshing automatically...</p></div>`;
    drawChart(await api.history(id));
  } catch (e) {
    msg.textContent = e.message;
  }
}

load();
