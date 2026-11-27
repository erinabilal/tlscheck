// Every fetch() call to the backend lives here.
async function request(method, url, body) {
  const opts = { method, headers: {} };
  if (body !== undefined) {
    opts.headers["Content-Type"] = "application/json";
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(url, opts);
  let data = null;
  try { data = await res.json(); } catch (e) { /* empty body */ }
  if (!res.ok) {
    const detail = data && data.detail;
    throw new Error(typeof detail === "string" ? detail : "Request failed (" + res.status + ")");
  }
  return data;
}

const api = {
  listServices: () => request("GET", "/services"),
  getService: (id) => request("GET", "/services/" + id),
  addService: (host, port) => request("POST", "/services", { host: host, port: port }),
  deleteService: (id) => request("DELETE", "/services/" + id),
  checkNow: (id) => request("POST", "/services/" + id + "/check"),
  latest: (id) => request("GET", "/services/" + id + "/latest"),
  history: (id) => request("GET", "/services/" + id + "/history"),
  listAlerts: () => request("GET", "/alerts"),
  dismissAlert: (id) => request("POST", "/alerts/" + id + "/dismiss"),
};

function esc(s) {
  return String(s == null ? "" : s).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function showToast(text) {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = text;
  el.classList.add("show");
  clearTimeout(el._timer);
  el._timer = setTimeout(() => el.classList.remove("show"), 2600);
}

function initTheme() {
  const saved = localStorage.getItem("tlscheck_theme") || "light";
  document.documentElement.setAttribute("data-theme", saved);
  const btn = document.getElementById("theme-toggle");
  if (btn) {
    btn.textContent = saved === "dark" ? "Light Mode" : "Dark Mode";
    btn.addEventListener("click", () => {
      const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("tlscheck_theme", next);
      btn.textContent = next === "dark" ? "Light Mode" : "Dark Mode";
      window.dispatchEvent(new Event("themechange"));
    });
  }
}

initTheme();
