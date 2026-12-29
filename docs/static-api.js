/* Notice2Action static GitHub Pages demo.
   GitHub Pages cannot run a server, so the project's FastAPI backend runs inside this browser
   through Pyodide (Python compiled to WebAssembly). API calls the frontend sends to
   http://localhost:8000 are answered by that in-browser backend. Demo data is stored in
   this browser (IndexedDB). */
(function () {
  var CONFIG = {"basePath": "/notice2action", "dbName": "notice2action-static-demo-v1", "dynamicRoutes": ["documents"], "tokenKeys": ["n2a_token"], "readyText": "Static GitHub Pages demo: the Notice2Action FastAPI backend is running in demo mode inside your browser. Create an account, then import a sample document or upload a PDF, DOCX, PNG, or JPG. Data stays in this browser.", "worker": {"packages": ["fastapi", "sqlalchemy", "bcrypt", "numpy", "micropip", "sqlite3", "pydantic", "httpx","six", "python-dateutil", "pymupdf", "pillow", "lxml"], "wheels": ["typing_inspection-0.4.5-py3-none-any.whl", "python_dotenv-1.2.5-py3-none-any.whl", "pydantic_settings-2.16.4-py3-none-any.whl", "python_multipart-0.0.37-py3-none-any.whl", "dnspython-2.9.2-py3-none-any.whl", "email_validator-2.4.0-py3-none-any.whl", "ecdsa-0.19.2-py2.py3-none-any.whl", "pyasn1-0.6.5-py3-none-any.whl", "rsa-4.9.1-py3-none-any.whl", "python_jose-3.5.0-py2.py3-none-any.whl", "passlib-1.9.6-py3-none-any.whl", "python_docx-1.2.0-py3-none-any.whl", "reportlab-4.4.4-py3-none-any.whl"], "persistRoots": ["/srv/backend/demo.db", "/srv/uploads"]}};
  var BASE = CONFIG.basePath; // e.g. "/notice2action"
  var nativeFetch = window.fetch.bind(window);
  var pending = {};
  var nextId = 1;
  var ready = false;
  var failed = null;
  var waiters = [];
  var statusText = "Starting browser demo backend";

  // Detail pages are exported once with a placeholder id. When a real id is opened,
  // the placeholder page is served and the id is read from the address bar.
  var nativePush = history.pushState.bind(history);
  var nativeReplace = history.replaceState.bind(history);

  function assetBase() {
    // Works when the site is served at BASE + "/" (GitHub Pages) — resolve relative to it.
    var p = location.pathname;
    var i = p.indexOf(BASE + "/");
    if (i >= 0) return p.slice(0, i) + BASE + "/";
    return BASE + "/";
  }

  function dynamicMatch(pathname) {
    var i = pathname.indexOf(BASE + "/");
    var rest = i >= 0 ? pathname.slice(i + BASE.length + 1) : pathname.replace(/^\//, "");
    rest = rest.replace(/index\.txt$/, "").replace(/\/$/, "");
    var parts = rest.split("/");
    for (var k = 0; k < CONFIG.dynamicRoutes.length; k++) {
      var route = CONFIG.dynamicRoutes[k];
      if (parts.length === 2 && parts[0] === route && parts[1] && parts[1] !== "demo" && parts[1] !== "upload") return route;
    }
    return null;
  }

  function placeholderUrl(pathname, route, search) {
    var i = pathname.indexOf(BASE + "/");
    var prefix = i >= 0 ? pathname.slice(0, i) : "";
    var txt = /index\.txt$/.test(pathname) || /\.txt$/.test(pathname);
    return prefix + BASE + "/" + route + "/demo/" + (txt ? "index.txt" : "") + (search || "");
  }

  function apiPath(input) {
    var raw = typeof input === "string" ? input : input instanceof URL ? input.href : input && input.url;
    if (!raw) return null;
    var u;
    try { u = new URL(raw, location.href); } catch (e) { return null; }
    var p = u.pathname;
    if (p.indexOf("/_next/") >= 0) return null;
    var local = u.hostname === "localhost" || u.hostname === "127.0.0.1";
    if (u.origin !== location.origin && !local) return null;
    if (u.origin === location.origin && !local) {
      // Same-origin requests are API calls only when they target /api/ outside the app's pages.
      if (p.indexOf("/api/") !== 0 && p.indexOf(BASE + "/api/") !== 0) return null;
    }
    var a = p.indexOf("/api/");
    if (a < 0 && p !== "/api") return null;
    return p.slice(a) + u.search;
  }

  function whenReady() {
    if (ready || failed) return Promise.resolve();
    return new Promise(function (resolve) { waiters.push(resolve); });
  }
  function settle() { var w = waiters; waiters = []; w.forEach(function (f) { f(); }); }

  var worker = null;
  function startWorker() {
    try {
      worker = new Worker(assetBase() + "py-backend-worker.js");
    } catch (e) {
      failed = String(e); settle(); updateBanner(); return;
    }
    worker.onmessage = function (ev) {
      var m = ev.data;
      if (m.type === "status") { statusText = m.text; updateBanner(); }
      else if (m.type === "ready") { ready = true; settle(); updateBanner(); }
      else if (m.type === "error") { failed = m.error; settle(); updateBanner(); }
      else if (m.type === "reset-done") { location.href = assetBase(); }
      else if (m.type === "response") {
        var p = pending[m.id];
        if (!p) return;
        delete pending[m.id];
        if (m.error) {
          p.resolve(new Response(JSON.stringify({ detail: "Browser demo backend error: " + m.error }), { status: 500, headers: { "Content-Type": "application/json" } }));
          return;
        }
        var body = m.status === 204 || m.status === 304 ? null : m.body;
        p.resolve(new Response(body, { status: m.status, headers: m.headers || {} }));
      }
    };
    worker.onerror = function (e) { failed = e.message || "Worker failed"; settle(); updateBanner(); };
    var cfg = Object.assign({}, CONFIG.worker, { base: assetBase(), dbName: CONFIG.dbName });
    worker.postMessage({ type: "boot", config: cfg });
  }

  async function readBody(input, init) {
    if (init && init.body != null) {
      var b = init.body;
      if (typeof b === "string") return new TextEncoder().encode(b).buffer;
      if (b instanceof ArrayBuffer) return b;
      if (ArrayBuffer.isView(b)) return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
      if (typeof Blob !== "undefined" && b instanceof Blob) return await b.arrayBuffer();
      if (typeof URLSearchParams !== "undefined" && b instanceof URLSearchParams) return new TextEncoder().encode(b.toString()).buffer;
      if (typeof FormData !== "undefined" && b instanceof FormData) return null; // handled by caller
      return new TextEncoder().encode(String(b)).buffer;
    }
    if (input && typeof input === "object" && typeof input.clone === "function") {
      try { return await input.clone().arrayBuffer(); } catch (e) { return null; }
    }
    return null;
  }

  function collectHeaders(input, init) {
    var h = new Headers();
    if (input && typeof input === "object" && input.headers) new Headers(input.headers).forEach(function (v, k) { h.set(k, v); });
    if (init && init.headers) new Headers(init.headers).forEach(function (v, k) { h.set(k, v); });
    var out = {};
    h.forEach(function (v, k) { out[k] = v; });
    return out;
  }

  window.fetch = async function (input, init) {
    var raw = typeof input === "string" ? input : input instanceof URL ? input.href : input && input.url;
    var path = apiPath(input);
    if (path) {
      await whenReady();
      if (failed || !worker) {
        return new Response(JSON.stringify({ detail: "The browser demo backend could not start: " + (failed || "unknown error") }), { status: 503, headers: { "Content-Type": "application/json" } });
      }
      var method = ((init && init.method) || (input && input.method) || "GET").toUpperCase();
      var headers = collectHeaders(input, init);
      var bodyBuf = null;
      var b = init && init.body != null ? init.body : null;
      if (b && typeof FormData !== "undefined" && b instanceof FormData) {
        var req = new Request("http://form.local/", { method: "POST", body: b });
        headers["content-type"] = req.headers.get("content-type");
        bodyBuf = await req.arrayBuffer();
      } else if (method !== "GET" && method !== "HEAD") {
        bodyBuf = await readBody(input, init);
      }
      return new Promise(function (resolve) {
        var id = nextId++;
        pending[id] = { resolve: resolve };
        worker.postMessage({ type: "request", id: id, method: method, path: path, headers: JSON.stringify(headers), body: bodyBuf }, bodyBuf ? [bodyBuf] : []);
      });
    }
    // Client-side navigation to a detail page whose id was not exported.
    if (raw) {
      try {
        var u = new URL(raw, location.href);
        if (u.origin === location.origin) {
          var route = dynamicMatch(u.pathname);
          if (route) {
            var resp = await nativeFetch(placeholderUrl(u.pathname, route, u.search), init);
            return resp;
          }
        }
      } catch (e) { /* fall through */ }
    }
    return nativeFetch(input, init);
  };

  function bannerText() {
    if (failed) return "Static GitHub Pages demo: the browser backend could not start (" + failed + ").";
    if (!ready) return "Static GitHub Pages demo: " + statusText + "… The FastAPI backend is starting inside your browser (first load can take a little while).";
    return CONFIG.readyText;
  }
  function updateBanner() {
    var el = document.getElementById("static-demo-banner-text");
    if (el) el.textContent = bannerText();
  }
  function addBanner() {
    if (document.getElementById("static-demo-banner") || !document.body) return;
    var bar = document.createElement("div");
    bar.id = "static-demo-banner";
    bar.setAttribute("style", "position:fixed;bottom:0;left:0;right:0;z-index:9999;background:#1b2421;color:#f4efe6;font:13px/1.35 Source Sans 3,system-ui,sans-serif;padding:8px 12px;display:flex;gap:10px;align-items:center;justify-content:center;flex-wrap:wrap");
    var span = document.createElement("span");
    span.id = "static-demo-banner-text";
    span.textContent = bannerText();
    bar.appendChild(span);
    var b = document.createElement("button");
    b.type = "button";
    b.textContent = "Reset demo";
    b.setAttribute("style", "background:#c45c26;color:#fffaf4;border:0;border-radius:999px;padding:3px 10px;font:inherit;cursor:pointer");
    b.onclick = function () {
      try {
        CONFIG.tokenKeys.forEach(function (k) { localStorage.removeItem(k); });
      } catch (e) {}
      if (worker && ready) worker.postMessage({ type: "reset" });
      else location.href = assetBase();
    };
    bar.appendChild(b);
    document.body.appendChild(bar);
    var syncPad = function () {
      document.body.style.paddingBottom = Math.max(bar.getBoundingClientRect().height + 24, 96) + "px";
    };
    syncPad();
    window.addEventListener("resize", syncPad);
    if (typeof ResizeObserver !== "undefined") new ResizeObserver(syncPad).observe(bar);
    setTimeout(syncPad, 50);
    setTimeout(syncPad, 400);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", addBanner); else addBanner();

  startWorker();
})();
