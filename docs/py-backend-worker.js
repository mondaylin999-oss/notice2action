/* Runs the project's FastAPI backend inside the browser with Pyodide (CPython compiled to WebAssembly).
   The backend source is unchanged; only runtime shims are applied for the browser (no threads). */
/* global loadPyodide */
var CONFIG = null;
var py = null;
var bridge = null;
var queue = Promise.resolve();

function post(msg, transfer) { self.postMessage(msg, transfer || []); }

function idbOpen(name) {
  return new Promise(function (resolve, reject) {
    var req = indexedDB.open(name, 1);
    req.onupgradeneeded = function () { req.result.createObjectStore("kv"); };
    req.onsuccess = function () { resolve(req.result); };
    req.onerror = function () { reject(req.error); };
  });
}
async function idbGet(name, key) {
  try {
    var db = await idbOpen(name);
    return await new Promise(function (resolve, reject) {
      var tx = db.transaction("kv", "readonly");
      var r = tx.objectStore("kv").get(key);
      r.onsuccess = function () { resolve(r.result || null); };
      r.onerror = function () { reject(r.error); };
    });
  } catch (e) { return null; }
}
async function idbSet(name, key, value) {
  try {
    var db = await idbOpen(name);
    await new Promise(function (resolve, reject) {
      var tx = db.transaction("kv", "readwrite");
      if (value === null) tx.objectStore("kv").delete(key); else tx.objectStore("kv").put(value, key);
      tx.oncomplete = function () { resolve(); };
      tx.onerror = function () { reject(tx.error); };
    });
  } catch (e) { /* storage unavailable: demo still works for this session */ }
}

function status(text) { post({ type: "status", text: text }); }

async function fetchBytes(url) {
  var r = await fetch(url);
  if (!r.ok) throw new Error("Could not load " + url + " (" + r.status + ")");
  return new Uint8Array(await r.arrayBuffer());
}

function unzipInto(bytes, stripPrefix) {
  // Use Python's zipfile via a tiny helper after Pyodide is ready.
  py.FS.mkdirTree("/tmp/unpack");
  py.FS.writeFile("/tmp/unpack/src.zip", bytes);
  py.runPython(
    "import zipfile, os\n" +
    "_z = zipfile.ZipFile('/tmp/unpack/src.zip')\n" +
    "for _i in _z.infolist():\n" +
    "    _t = '/srv/' + _i.filename\n" +
    "    if _i.filename.endswith('/'):\n" +
    "        os.makedirs(_t, exist_ok=True)\n" +
    "    else:\n" +
    "        os.makedirs(os.path.dirname(_t), exist_ok=True)\n" +
    "        open(_t, 'wb').write(_z.read(_i))\n"
  );
}

var SHIMS = `
import sys, types, contextlib, os
# slowapi starts a background timer thread, which browsers running Pyodide cannot start.
slowapi = types.ModuleType("slowapi")
class Limiter:
    def __init__(self, *a, **k): pass
    def limit(self, *a, **k):
        def deco(f): return f
        return deco
slowapi.Limiter = Limiter
slowapi._rate_limit_exceeded_handler = lambda request, exc: None
mw = types.ModuleType("slowapi.middleware")
class SlowAPIMiddleware:
    def __init__(self, app, *a, **k): self.app = app
    async def __call__(self, scope, receive, send): await self.app(scope, receive, send)
mw.SlowAPIMiddleware = SlowAPIMiddleware
err = types.ModuleType("slowapi.errors")
class RateLimitExceeded(Exception): pass
err.RateLimitExceeded = RateLimitExceeded
ut = types.ModuleType("slowapi.util")
ut.get_remote_address = lambda request: "browser"
sys.modules.update({"slowapi": slowapi, "slowapi.middleware": mw, "slowapi.errors": err, "slowapi.util": ut})

# Run sync endpoints and dependencies inline instead of in worker threads.
async def _inline(func, *args, **kwargs):
    return func(*args, **kwargs)
import fastapi.concurrency, starlette.concurrency, starlette.routing, fastapi.routing, fastapi.dependencies.utils, fastapi.background
for mod in [fastapi.concurrency, starlette.concurrency, starlette.routing, fastapi.routing, fastapi.dependencies.utils, fastapi.background]:
    if hasattr(mod, "run_in_threadpool"):
        mod.run_in_threadpool = _inline
import starlette.background as sb
async def _bg_call(self):
    if self.is_async:
        await self.func(*self.args, **self.kwargs)
    else:
        self.func(*self.args, **self.kwargs)
sb.BackgroundTask.__call__ = _bg_call
@contextlib.asynccontextmanager
async def _cm_inline(cm):
    value = cm.__enter__()
    try:
        yield value
    except Exception as e:
        if not cm.__exit__(type(e), e, e.__traceback__):
            raise
    else:
        cm.__exit__(None, None, None)
fastapi.concurrency.contextmanager_in_threadpool = _cm_inline
fastapi.dependencies.utils.contextmanager_in_threadpool = _cm_inline

# FileResponse (used for "Download original") stats and reads the file in a worker thread.
import os, stat as _stat
import starlette.responses as _sr
async def _fileresponse_call(self, scope, receive, send):
    with open(self.path, "rb") as file:
        data = file.read()
    await send({"type": "http.response.start", "status": self.status_code, "headers": self.raw_headers})
    if scope["method"].upper() == "HEAD":
        data = b""
    await send({"type": "http.response.body", "body": data, "more_body": False})
_sr.FileResponse.__call__ = _fileresponse_call
`;

async function boot() {
  status("Loading Python runtime");
  importScripts(CONFIG.base + "pyodide/pyodide.js");
  py = await loadPyodide({ indexURL: CONFIG.base + "pyodide/" });
  status("Loading backend libraries");
  await py.loadPackage(CONFIG.packages);
  var mp = py.pyimport("micropip");
  for (var i = 0; i < CONFIG.wheels.length; i++) {
    await mp.install(CONFIG.base + "wheels/" + CONFIG.wheels[i], false);
  }
  status("Starting FastAPI backend");
  var src = await fetchBytes(CONFIG.base + "backend-src.zip");
  unzipInto(src);
  py.runPython(
    "import os, sys\n" +
    "os.chdir('/srv/backend')\n" +
    "sys.path.insert(0, '/srv/backend')\n" +
    "os.environ['DATABASE_URL'] = 'sqlite:////srv/backend/demo.db'\n" +
    "os.environ['DEMO_MODE'] = 'true'\n" +
    "os.environ['UPLOAD_DIR'] = '/srv/uploads'\n"
  );
  var saved = await idbGet(CONFIG.dbName, "snapshot");
  py.runPython(SHIMS);
  py.runPython("import app.main");
  py.FS.writeFile("/srv/backend_bridge.py", await fetchBytes(CONFIG.base + "backend_bridge.py"));
  py.runPython("sys.path.insert(0, '/srv')\nimport backend_bridge");
  if (saved) {
    py.globals.set("_saved", new Uint8Array(saved));
    py.runPython("backend_bridge.restore(_saved)");
  }
  bridge = py.pyimport("backend_bridge");
  await bridge.start();
  post({ type: "ready", restored: !!saved });
}

async function saveSnapshot() {
  try {
    var data = bridge.snapshot(JSON.stringify(CONFIG.persistRoots));
    var bytes = data.toJs();
    data.destroy();
    await idbSet(CONFIG.dbName, "snapshot", bytes);
  } catch (e) { /* ignore persistence errors */ }
}

async function handleRequest(msg) {
  try {
    var body = msg.body ? py.toPy(new Uint8Array(msg.body)) : null;
    var res = await bridge.handle(msg.method, msg.path, msg.headers, body);
    if (body && body.destroy) body.destroy();
    var arr = res.toJs();
    res.destroy();
    var content = arr[2] instanceof Uint8Array ? arr[2] : new Uint8Array(arr[2]);
    var copy = content.slice();
    post({ type: "response", id: msg.id, status: arr[0], headers: JSON.parse(arr[1]), body: copy.buffer }, [copy.buffer]);
    if (msg.method !== "GET" && msg.method !== "HEAD" && msg.method !== "OPTIONS") {
      queue = queue.then(saveSnapshot);
    }
  } catch (e) {
    post({ type: "response", id: msg.id, status: 500, headers: { "content-type": "application/json" }, error: String(e && e.message || e) });
  }
}

self.onmessage = function (ev) {
  var msg = ev.data;
  if (msg.type === "boot") {
    CONFIG = msg.config;
    queue = queue.then(boot).catch(function (e) {
      post({ type: "error", error: String(e && e.message || e) });
    });
  } else if (msg.type === "request") {
    queue = queue.then(function () { return handleRequest(msg); });
  } else if (msg.type === "reset") {
    queue = queue.then(async function () {
      await idbSet(CONFIG.dbName, "snapshot", null);
      post({ type: "reset-done" });
    });
  }
};
