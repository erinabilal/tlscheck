const id = new URLSearchParams(window.location.search).get("id");
const content = document.getElementById("content");
const msg = document.getElementById("msg");
let chart = null;

function row(label, value) {
  return `<dt>${esc(label)}</dt><dd>${esc(value == null || value === "" ? "-" : value)}</dd>`;
}

function render(service, r) {
  const c = r.certificate || {};
  const t = r.tls || {};
  const v = r.verification || {};
  const versions = Object.entries(t.supported_versions || {})
    .map(([k, ok]) => `${k}: ${ok === null ? "not tested" : ok ? "yes" : "no"}`).join(", ");
  const recs = (r.recommendations || []).map((x) => `<li>${esc(x)}</li>`).join("");
  content.innerHTML = `
    <div class="panel">
      <h2>${esc(service.host)}:${service.port} <span class="badge ${esc(r.status)}">${esc(r.status)}</span></h2>
      <p>Last checked: ${esc((r.checked_at || "").replace("T", " ").slice(0, 19))}</p>
      <button id="check-btn">Check now</button>
    </div>
    ${r.error ? `<div class="panel"><b>Error:</b> ${esc(r.error)}</div>` : ""}
    <div class="panel"><h3>Issues and advice</h3>
      ${recs ? `<ul class="recs">${recs}</ul>` : "<p>No issues found.</p>"}</div>
    <div class="panel"><h3>Certificate</h3><dl>
      ${row("Subject", c.subject)}${row("Issuer", c.issuer)}${row("Valid from", c.not_before)}
      ${row("Valid until", c.not_after)}${row("Days remaining", c.days_remaining)}
      ${row("SANs", (c.sans || []).join(", "))}${row("Key", [c.key_type, c.key_size].filter(Boolean).join(" "))}
      ${row("Signature", c.signature_algorithm)}${row("Verification", v.valid ? "valid" : "failed: " + (v.reason || ""))}
    </dl></div>
    <div class="panel"><h3>TLS</h3><dl>
      ${row("Negotiated", t.negotiated_version)}${row("Cipher", t.cipher)}${row("Supported versions", versions)}
    </dl></div>`;
  const btn = document.getElementById("check-btn");
  btn.addEventListener("click", async () => {
    btn.disabled = true; btn.textContent = "Checking...";
    try { await api.checkNow(id); } catch (e) { msg.textContent = e.message; }
    load();
  });
}

function drawChart(history) {
  const labels = history.map((h) => (h.checked_at || "").replace("T", " ").slice(0, 16));
  const data = history.map((h) => h.days_remaining);
  if (chart) chart.destroy();
  chart = new Chart(document.getElementById("chart"), {
    type: "line",
    data: { labels: labels, datasets: [{ label: "Days remaining", data: data, borderColor: "#3b6fd4", tension: 0.2 }] },
    options: { scales: { y: { title: { display: true, text: "days" } } } },
  });
}

async function load() {
  if (!id) { msg.textContent = "No service id in the URL."; return; }
  msg.textContent = "";
  try {
    const service = await api.getService(id);
    let result = null;
    try { result = await api.latest(id); } catch (e) { /* no check yet */ }
    if (result) render(service, result);
    else content.innerHTML = `<div class="panel"><h2>${esc(service.host)}</h2><p>First check is still running. Refresh in a few seconds.</p></div>`;
    drawChart(await api.history(id));
  } catch (e) {
    msg.textContent = e.message;
  }
}

load();
