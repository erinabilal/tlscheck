const msg = document.getElementById("msg");

function setMsg(text) { msg.textContent = text || ""; }

function renderSummary(services) {
  const count = (s) => services.filter((x) => x.status === s).length;
  const cards = [
    ["total", "Total", services.length],
    ["healthy", "Healthy", count("healthy")],
    ["warning", "Warning", count("warning")],
    ["critical", "Critical", count("critical")],
    ["error", "Error / pending", count("error") + count("pending")],
  ];
  document.getElementById("summary").innerHTML = cards
    .map((c) => `<div class="card ${c[0]}"><div>${c[1]}</div><div class="num">${c[2]}</div></div>`)
    .join("");
}

function renderRows(services) {
  const rows = document.getElementById("rows");
  if (!services.length) {
    rows.innerHTML = '<tr><td colspan="7">No services yet. Add one above.</td></tr>';
    return;
  }
  rows.innerHTML = services.map((s) => `
    <tr>
      <td><a href="service.html?id=${s.id}">${esc(s.host)}</a></td>
      <td>${s.port}</td>
      <td><span class="badge ${esc(s.status)}">${esc(s.status)}</span></td>
      <td>${s.days_remaining == null ? "-" : s.days_remaining}</td>
      <td>${esc((s.issues || []).join(", ") || "-")}</td>
      <td>${esc(s.last_checked ? s.last_checked.replace("T", " ").slice(0, 19) : "never")}</td>
      <td>
        <button class="small" data-action="check" data-id="${s.id}">Check now</button>
        <button class="small danger" data-action="delete" data-id="${s.id}">Delete</button>
      </td>
    </tr>`).join("");
}

function renderAlerts(alerts) {
  document.getElementById("alert-banner").innerHTML = alerts
    .map((a) => `<div class="alert"><span>${esc(a.message)}</span>
      <button class="small" data-action="dismiss" data-id="${a.id}">Dismiss</button></div>`)
    .join("");
}

async function load() {
  try {
    const [services, alerts] = await Promise.all([api.listServices(), api.listAlerts()]);
    renderSummary(services);
    renderRows(services);
    renderAlerts(alerts);
  } catch (e) {
    setMsg("Could not load data: " + e.message);
  }
}

document.getElementById("add-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const btn = document.getElementById("add-btn");
  btn.disabled = true;
  setMsg("");
  try {
    await api.addService(document.getElementById("host").value, Number(document.getElementById("port").value) || 443);
    document.getElementById("host").value = "";
    await load();
  } catch (e) {
    setMsg(e.message);
  } finally {
    btn.disabled = false;
  }
});

document.addEventListener("click", async (ev) => {
  const btn = ev.target.closest("button[data-action]");
  if (!btn) return;
  const id = btn.dataset.id;
  setMsg("");
  try {
    if (btn.dataset.action === "check") {
      btn.disabled = true; btn.textContent = "Checking...";
      await api.checkNow(id);
    } else if (btn.dataset.action === "delete") {
      if (!confirm("Delete this service and its history?")) return;
      await api.deleteService(id);
    } else if (btn.dataset.action === "dismiss") {
      await api.dismissAlert(id);
    }
    await load();
  } catch (e) {
    setMsg(e.message);
    await load();
  }
});

load();
setInterval(load, 15000);  // auto-refresh
