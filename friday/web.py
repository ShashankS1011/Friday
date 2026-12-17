"""A small local web UI (standard library only). Listens on 127.0.0.1 only."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

from .providers import ProviderError

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FRIDAY</title><style>
body{margin:0;font-family:system-ui,sans-serif;background:#0b0f17;color:#e6edf3}
header{padding:16px 24px;border-bottom:1px solid #1f2a3a;display:flex;gap:12px;align-items:center}
h1{font-size:18px;margin:0;letter-spacing:4px;color:#7cc4ff}
select,input,button{font:inherit;background:#121a26;color:#e6edf3;border:1px solid #26354a;border-radius:8px;padding:8px 10px}
#log{max-width:820px;margin:0 auto;padding:24px;display:flex;flex-direction:column;gap:12px}
.m{padding:12px 14px;border-radius:12px;white-space:pre-wrap;line-height:1.5}
.u{background:#16324f;align-self:flex-end;max-width:80%}
.a{background:#121a26;border:1px solid #1f2a3a}
.tag{font-size:12px;color:#7cc4ff;margin-bottom:6px}
form{position:sticky;bottom:0;background:#0b0f17;padding:16px;display:flex;gap:8px;max-width:820px;margin:0 auto}
form input{flex:1}button{cursor:pointer;background:#1d6fd1;border:0}
</style></head><body>
<header><h1>FRIDAY</h1><select id="mode"></select><span id="st"></span></header>
<div id="log"></div>
<form id="f"><input id="q" autocomplete="off" placeholder="Ask FRIDAY anything..." autofocus>
<button>Send</button><button type="button" id="clr">Clear</button></form>
<script>
const log=document.getElementById('log'),q=document.getElementById('q'),mode=document.getElementById('mode');
function add(cls,text,tag){const d=document.createElement('div');d.className='m '+cls;
if(tag){const t=document.createElement('div');t.className='tag';t.textContent=tag;d.appendChild(t);}
d.appendChild(document.createTextNode(text));log.appendChild(d);window.scrollTo(0,document.body.scrollHeight);return d;}
async function api(path,body){const r=await fetch(path,{method:body?'POST':'GET',
headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});return r.json();}
api('/api/status').then(s=>{for(const m of s.modes){const o=document.createElement('option');
o.value=m;o.textContent=m;mode.appendChild(o);}mode.value=s.mode;
document.getElementById('st').textContent='ready: '+(s.ready.join(', ')||'none');});
mode.onchange=()=>api('/api/mode',{mode:mode.value});
document.getElementById('clr').onclick=()=>{api('/api/clear',{});log.innerHTML='';};
document.getElementById('f').onsubmit=async e=>{e.preventDefault();const text=q.value.trim();if(!text)return;
q.value='';add('u',text);const w=add('a','Thinking...');
const r=await api('/api/ask',{prompt:text});w.remove();
if(r.error)add('a',r.error,'error');else add('a',r.text,r.provider+' / '+r.kind);};
</script></body></html>"""


def serve(friday, port: int = 8765) -> None:
    lock = Lock()
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, code: int, body: bytes, ctype: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200) -> None:
            self._send(code, json.dumps(obj).encode(), "application/json")

        def _trusted(self) -> bool:
            # Blocks DNS-rebinding and cross-site requests from other pages.
            if self.headers.get("Host") not in allowed_hosts:
                return False
            origin = self.headers.get("Origin")
            return origin is None or origin in {f"http://{h}" for h in allowed_hosts}

        def do_GET(self):
            if not self._trusted():
                return self._json({"error": "forbidden"}, 403)
            if self.path == "/":
                return self._send(200, PAGE.encode(), "text/html; charset=utf-8")
            if self.path == "/api/status":
                return self._json({
                    "mode": friday.mode,
                    "modes": list(friday.MODES) + list(friday.providers),
                    "ready": friday.available()})
            self._json({"error": "not found"}, 404)

        def do_POST(self):
            if not self._trusted():
                return self._json({"error": "forbidden"}, 403)
            length = min(int(self.headers.get("Content-Length", 0)), 1_000_000)
            try:
                data = json.loads(self.rfile.read(length) or b"{}")
            except json.JSONDecodeError:
                return self._json({"error": "bad json"}, 400)
            with lock:
                if self.path == "/api/ask":
                    try:
                        r = friday.ask(str(data.get("prompt", "")))
                        return self._json({"text": r.text, "provider": r.provider,
                                           "kind": r.kind})
                    except ProviderError as e:
                        return self._json({"error": str(e)})
                if self.path == "/api/mode":
                    try:
                        friday.set_mode(str(data.get("mode", "auto")))
                        return self._json({"mode": friday.mode})
                    except ValueError as e:
                        return self._json({"error": str(e)}, 400)
                if self.path == "/api/clear":
                    friday.reset()
                    return self._json({"ok": True})
            self._json({"error": "not found"}, 404)

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"FRIDAY web UI on http://127.0.0.1:{port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
