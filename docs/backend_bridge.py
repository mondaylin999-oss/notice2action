# Bridge between the browser and the FastAPI app running in Pyodide.
import io
import json
import os
import zipfile

import httpx

_client = None


async def start():
    global _client
    from app.main import app

    async with app.router.lifespan_context(app):
        pass
    # DukaanFlow seeds demo data in its startup event handler.
    for handler in getattr(app.router, "on_startup", []):
        result = handler()
        if hasattr(result, "__await__"):
            await result
    _client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://browser-backend")
    return True


async def handle(method, path, headers_json, body):
    headers = json.loads(headers_json) if headers_json else {}
    content = None
    if body is not None and str(type(body)) != "<class 'pyodide.ffi.JsNull'>" and str(body) != "null":
        content = body.to_py() if hasattr(body, "to_py") else body
        if content is None:
            content = None
        elif isinstance(content, memoryview):
            content = content.tobytes()
        elif not isinstance(content, (bytes, bytearray)):
            content = bytes(content)
        if isinstance(content, memoryview):
            content = content.tobytes()
        elif not isinstance(content, (bytes, bytearray)):
            content = bytes(content)
    response = await _client.request(method, path, headers=headers, content=content)
    out_headers = {}
    for key in ("content-type", "content-disposition"):
        if key in response.headers:
            out_headers[key] = response.headers[key]
    return [response.status_code, json.dumps(out_headers), response.content]


def _walk_files(roots):
    for root in roots:
        if not os.path.exists(root):
            continue
        if os.path.isfile(root):
            yield root
            continue
        for dirpath, _dirs, files in os.walk(root):
            for name in files:
                yield os.path.join(dirpath, name)


def snapshot(roots_json):
    roots = json.loads(roots_json)
    try:
        from app.db.session import engine as _engine
        _engine.dispose()
    except Exception:
        try:
            from app.database.session import engine as _engine
            _engine.dispose()
        except Exception:
            pass
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in _walk_files(roots):
            zf.write(f, f.lstrip("/"))
    return buf.getvalue()


def restore(data):
    raw = data.to_py() if hasattr(data, "to_py") else data
    if isinstance(raw, memoryview):
        raw = raw.tobytes()
    with zipfile.ZipFile(io.BytesIO(bytes(raw))) as zf:
        for info in zf.infolist():
            target = "/" + info.filename
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as fh:
                fh.write(zf.read(info))
    return True
