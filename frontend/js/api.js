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

// Escape text before putting it in innerHTML (hostnames come from users).
function esc(s) {
  return String(s == null ? "" : s).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
