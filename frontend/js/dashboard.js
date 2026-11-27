const msg = document.getElementById("msg");
let allServices = [];
let activeFilter = "total";
let searchQuery = "";
let sortMode = "default";

function setMsg(text) { msg.textContent = text || ""; }

function formatDays(days) {
  if (days == null) return '<span style="color:var(--text-muted)">-</span>';
  let color = "var(--green)";
  if (days < 0 || days <= 7) color = "var(--red)";
  else if (days <= 30) color = "var(--yellow)";
  const label = days < 0 ? `${days}d (Expired)` : `${days} days`;
  return `<strong style="color:${color}">${esc(label)}</strong>`;
}

function renderSummary(services) {
  const count = (s) => services.filter((x) => x.status === s).length;
  const cards = [
    ["total", "Total Monitored", services.length],
    ["healthy", "Healthy", count("healthy")],
    ["warning", "Warning", count("warning")],
    ["critical", "Critical", count("critical")],
    ["error", "Error / Pending", count("error") + count("pending")],
  ];
  document.getElementById("summary").innerHTML = cards
    .map((c) => `
      <div class="card ${c[0]} ${activeFilter === c[0] ? "active" : ""}" data-filter="${c[0]}">
        <div class="label">${c[1]}</div>
        <div class="num">${c[2]}</div>
      </div>`)
    .join("");
}

function getFilteredServices() {
  let list = [...allServices];
  if (activeFilter !== "total") {
    if (activeFilter === "error") {
      list = list.filter((s) => s.status === "error" || s.status === "pending");
    } else {
      list = list.filter((s) => s.status === activeFilter);
    }
  }
  if (searchQuery) {
    const q = searchQuery.toLowerCase();
    list = list.filter((s) =>
      s.host.toLowerCase().includes(q) ||
      (s.issues || []).some((i) => i.toLowerCase().includes(q))
    );
  }
  if (sortMode === "days_asc") {
    list.sort((a, b) => (a.days_remaining ?? 99999) - (b.days_remaining ?? 99999));
  } else if (sortMode === "host_asc") {
    list.sort((a, b) => a.host.localeCompare(b.host));
  }
  return list;
}

function renderRows() {
  const services = getFilteredServices();
  const rows = document.getElementById("rows");
  if (!services.length) {
    rows.innerHTML = '<tr><td colspan="7" style="text-align:center;color:var(--text-muted);padding:24px;">No matching services found.</td></tr>';
    return;
  }
  rows.innerHTML = services.map((s) => {
    const issuesHtml = (s.issues && s.issues.length)
      ? s.issues.map((i) => `<span class="issue-tag">${esc(i)}</span>`).join("")
      : '<span style="color:var(--text-muted)">None</span>';
    return `
      <tr>
        <td><a class="host-link" href="service.html?id=${s.id}">${esc(s.host)}</a></td>
        <td>${s.port}</td>
        <td><span class="badge ${esc(s.status)}">${esc(s.status)}</span></td>
        <td>${formatDays(s.days_remaining)}</td>
        <td>${issuesHtml}</td>
        <td style="color:var(--text-muted);font-size:13px;">${esc(s.last_checked ? s.last_checked.replace("T", " ").slice(0, 19) : "pending...")}</td>
        <td style="text-align:right; white-space:nowrap;">
          <a href="service.html?id=${s.id}"><button type="button" class="secondary small">Inspect</button></a>
          <button type="button" class="small" data-action="check" data-id="${s.id}">Scan</button>
          <button type="button" class="small danger" data-action="delete" data-id="${s.id}">Delete</button>
        </td>
      </tr>`;
  }).join("");
}

function renderAlerts(alerts) {
  document.getElementById("alert-banner").innerHTML = alerts
    .map((a) => `<div class="alert"><span><strong>Alert:</strong> ${esc(a.message)}</span>
      <button type="button" class="secondary small" data-action="dismiss" data-id="${a.id}">Dismiss</button></div>`)
    .join("");
}

async function load() {
  try {
    const [services, alerts] = await Promise.all([api.listServices(), api.listAlerts()]);
    allServices = services;
    renderSummary(allServices);
    renderRows();
    renderAlerts(alerts);
  } catch (e) {
    setMsg("Could not load data: " + e.message);
  }
}

document.getElementById("add-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const btn = document.getElementById("add-btn");
  const hostInput = document.getElementById("host");
  btn.disabled = true;
  setMsg("");
  try {
    await api.addService(hostInput.value, Number(document.getElementById("port").value) || 443);
    showToast("Added " + hostInput.value.trim() + " — running initial TLS check...");
    hostInput.value = "";
    await load();
    setTimeout(load, 2500);
  } catch (e) {
    setMsg(e.message);
  } finally {
    btn.disabled = false;
  }
});

document.getElementById("search-input").addEventListener("input", (ev) => {
  searchQuery = ev.target.value.trim();
  renderRows();
});

document.getElementById("sort-select").addEventListener("change", (ev) => {
  sortMode = ev.target.value;
  renderRows();
});

document.getElementById("scan-all-btn").addEventListener("click", async (ev) => {
  const btn = ev.target;
  if (!allServices.length) return showToast("No services to scan.");
  btn.disabled = true;
  btn.textContent = "Scanning All...";
  try {
    await Promise.allSettled(allServices.map((s) => api.checkNow(s.id)));
    showToast("Completed TLS scan for " + allServices.length + " service(s)");
    await load();
  } finally {
    btn.disabled = false;
    btn.textContent = "Scan All";
  }
});

document.addEventListener("click", async (ev) => {
  const card = ev.target.closest(".card[data-filter]");
  if (card) {
    activeFilter = card.dataset.filter;
    renderSummary(allServices);
    renderRows();
    return;
  }

  const preset = ev.target.closest(".preset-btn");
  if (preset) {
    document.getElementById("host").value = preset.dataset.host;
    document.getElementById("host").focus();
    return;
  }

  const btn = ev.target.closest("button[data-action]");
  if (!btn) return;
  const id = btn.dataset.id;
  setMsg("");
  try {
    if (btn.dataset.action === "check") {
      btn.disabled = true;
      btn.textContent = "Scanning...";
      await api.checkNow(id);
      showToast("Scan updated");
    } else if (btn.dataset.action === "delete") {
      if (!confirm("Delete this service and its check history?")) return;
      await api.deleteService(id);
      showToast("Service removed");
    } else if (btn.dataset.action === "dismiss") {
      await api.dismissAlert(id);
      showToast("Alert dismissed");
    }
    await load();
  } catch (e) {
    setMsg(e.message);
    await load();
  }
});

load();
setInterval(load, 15000);
