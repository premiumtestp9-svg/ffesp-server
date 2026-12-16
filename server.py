#!/usr/bin/env python3
import http.server, json, subprocess, time, os, urllib.parse, secrets, hmac, hashlib
from datetime import datetime

PORT = int(os.environ.get("PORT", 8081))
HOME = os.path.expanduser("~")
DB_PATH = os.path.join(HOME, "licenses.json")
CFG_PATH = os.path.join(HOME, "localConfig.json")
ADMIN_PASS = os.environ.get("ADMIN_PASS", "ffesp_admin_2026")
MASTER_SECRET = os.environ.get("MASTER_SECRET", "KANHA_OFC_2026_SECRET_KEY_X9")
MASTER_KEY = "FFMAX-MASTER-KANHA-2026"

def make_signed_key(label, days):
    exp = int(time.time()) + days * 86400
    payload = f"{label.upper()}|{exp}"
    sig = hmac.new(MASTER_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()[:12].upper()
    return f"FFMAX-{label.upper()[:6]}-{sig}-{exp}"

def verify_signed_key(key):
    try:
        parts = key.split("-")
        if len(parts) != 4 or parts[0] != "FFMAX":
            return None
        label, sig, exp_str = parts[1], parts[2], parts[3]
        exp = int(exp_str)
        payload = f"{label}|{exp}"
        expected = hmac.new(MASTER_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()[:12].upper()
        if sig != expected:
            return None
        if exp < int(time.time()):
            return {"label": label, "expires": exp, "expired": True}
        return {"label": label, "expires": exp, "expired": False}
    except Exception:
        return None

def load_db():
    db = {"keys": {}, "system_on": True, "users": {}}
    if os.path.exists(DB_PATH):
        try:
            with open(DB_PATH) as f:
                d = json.load(f)
            db.update(d)
        except Exception:
            pass
    db.setdefault("keys", {})
    db.setdefault("users", {})
    db.setdefault("system_on", True)
    if MASTER_KEY not in db["keys"]:
        db["keys"][MASTER_KEY] = {
            "label": "MASTER", "created": int(time.time()),
            "expires": int(time.time()) + 365 * 86400,
            "revoked": False, "uses": 0, "master": True
        }
    return db

def save_db(db):
    try:
        with open(DB_PATH, "w") as f:
            json.dump(db, f, indent=2)
    except Exception:
        pass

def now_ts(): return int(time.time())
def fmt(ts): return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")

def read_cfg():
    try:
        with open(CFG_PATH) as f: return json.load(f)
    except Exception:
        return {"enabled":True,"box":True,"health":True,"name":False,"lines":False,
                "head_marker":False,"aimbot":False,"silent_aim":False,"aim_fov":False,
                "no_recoil":False,"no_reload":False,"ghost_hack":False,"speed_boost":False,
                "max_dist":200}

def write_cfg(cfg):
    try:
        with open(CFG_PATH, "w") as f: json.dump(cfg, f, indent=2)
    except Exception: pass

def validate_any_key(key):
    if not key: return None
    if key == MASTER_KEY:
        return {"label": "MASTER", "expires": int(time.time())+365*86400, "expired": False, "master": True}
    s = verify_signed_key(key)
    if s: return s
    db = load_db()
    if key in db["keys"]:
        info = db["keys"][key]
        if info.get("revoked"): return {"label": info["label"], "expires": info["expires"], "expired": False, "revoked": True}
        if info["expires"] < int(time.time()): return {"label": info["label"], "expires": info["expires"], "expired": True}
        return {"label": info["label"], "expires": info["expires"], "expired": False}
    return None

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
*{margin:0;padding:0;box-sizing:border-box;-webkit-tap-highlight-color:transparent}
:root{--bg1:#07090f;--bg2:#0d1018;--bg3:#131720;--silver:#c8d2e0;--silver-hi:#f2f6fc;--silver-lo:#8b97ab;--neon:#00ffa6;--cyan:#00d4ff;--red:#ff4d6d;--glass:rgba(22,26,36,.62);--border:rgba(200,210,224,.10);--text:#e8edf5;--muted:#6e7a94}
body{font-family:'Inter',sans-serif;color:var(--text);min-height:100vh;background:radial-gradient(ellipse at 15% 0%,#111a2b 0%,transparent 55%),radial-gradient(ellipse at 85% 30%,#1b1428 0%,transparent 55%),linear-gradient(160deg,var(--bg1),var(--bg2) 45%,var(--bg3));padding:20px 14px 110px;overflow-x:hidden}
body::before{content:'';position:fixed;inset:0;pointer-events:none;background-image:linear-gradient(rgba(200,210,224,.028) 1px,transparent 1px),linear-gradient(90deg,rgba(200,210,224,.028) 1px,transparent 1px);background-size:44px 44px;animation:gridDrift 22s linear infinite}
@keyframes gridDrift{to{background-position:44px 44px}}
.wrap{max-width:520px;margin:0 auto;position:relative;z-index:2}
.brand{display:flex;align-items:center;gap:12px;justify-content:center;margin-bottom:18px;padding:11px 16px;background:linear-gradient(135deg,rgba(200,210,224,.07),rgba(200,210,224,.02));border:1px solid var(--border);border-radius:16px}
.brand svg{width:26px;height:26px}
.brand-t{font-size:12.5px;font-weight:800;letter-spacing:1.6px;background:linear-gradient(180deg,#fff,#9fb0c6);-webkit-background-clip:text;background-clip:text;color:transparent}
.brand-s{font-size:9.5px;color:var(--muted);letter-spacing:1px;margin-top:1px}
.card{background:var(--glass);backdrop-filter:blur(22px);-webkit-backdrop-filter:blur(22px);border:1px solid var(--border);border-radius:22px;padding:18px 16px 14px;margin-bottom:15px;position:relative;box-shadow:0 14px 40px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.07);overflow:hidden;animation:cardIn .5s cubic-bezier(.2,.8,.2,1) backwards}
@keyframes cardIn{from{opacity:0;transform:translateY(22px) scale(.97)}to{opacity:1;transform:none}}
.card::before{content:'';position:absolute;top:0;left:12%;right:12%;height:1.5px;background:linear-gradient(90deg,transparent,var(--silver-hi),transparent);opacity:.6;animation:edgeGlow 3.5s ease-in-out infinite}
@keyframes edgeGlow{0%,100%{opacity:.25}50%{opacity:.9}}
.card-title{font-size:11px;font-weight:700;letter-spacing:1.6px;color:var(--silver);text-transform:uppercase;margin-bottom:14px;display:flex;align-items:center;gap:9px}
.dot{width:7px;height:7px;border-radius:50%;background:var(--neon);box-shadow:0 0 10px var(--neon);animation:dotPulse 1.6s ease-in-out infinite}
@keyframes dotPulse{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.3);opacity:.6}}
.row{display:flex;justify-content:space-between;align-items:center;padding:11px 4px;border-bottom:1px solid rgba(200,210,224,.055)}
.row:last-child{border-bottom:none}
.row-left{display:flex;align-items:center;gap:11px}
.row-label{font-size:13px;font-weight:600;color:#dfe6f0}
.row-sub{font-size:10.5px;color:var(--muted);margin-top:2px;font-family:monospace}
.field{margin-bottom:12px}
.label{font-size:10.5px;color:var(--silver-lo);letter-spacing:1.3px;text-transform:uppercase;margin-bottom:6px;font-weight:700}
input[type=text],input[type=password]{width:100%;padding:13px 15px;background:rgba(200,210,224,.055);border:1px solid var(--border);border-radius:12px;color:var(--text);font-family:'Inter',sans-serif;font-size:14px;outline:none;transition:all .25s}
input:focus{border-color:rgba(200,210,224,.45);background:rgba(200,210,224,.08);box-shadow:0 0 0 3px rgba(200,210,224,.1)}
.btn{width:100%;padding:15px;margin-top:8px;background:linear-gradient(135deg,#e6edf7 0%,#a8b6cc 48%,#7b8aa3 100%);background-size:200% 200%;color:#080c14;border:none;border-radius:14px;font-family:'Inter',sans-serif;font-weight:800;font-size:14px;letter-spacing:.3px;cursor:pointer;box-shadow:0 10px 28px rgba(200,210,224,.22),inset 0 2px 0 rgba(255,255,255,.85);display:flex;align-items:center;justify-content:center;gap:8px;animation:btnGrad 4s ease infinite;transition:transform .15s}
@keyframes btnGrad{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
.btn:active{transform:scale(.97)}
.btn-green{background:linear-gradient(135deg,#00ffa6,#00d4ff 55%,#7b61ff) !important}
.btn-red{background:linear-gradient(135deg,#ff4d6d,#c9184a) !important;color:#fff !important}
.btn-sm{width:auto;padding:7px 11px;font-size:10.5px;margin:0;border-radius:9px}
.stat-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.stat{background:rgba(200,210,224,.045);border:1px solid var(--border);border-radius:13px;padding:13px}
.stat-l{font-size:9.5px;color:var(--muted);letter-spacing:1px;text-transform:uppercase}
.stat-v{font-size:20px;font-weight:800;color:var(--silver-hi);margin-top:4px}
.err{background:rgba(255,77,109,.12);border:1px solid rgba(255,77,109,.4);color:#ff8a9e;padding:12px;border-radius:12px;font-size:12.5px;text-align:center;margin-bottom:14px}
.ok{background:rgba(0,255,166,.1);border:1px solid rgba(0,255,166,.35);color:var(--neon);padding:12px;border-radius:12px;font-size:12.5px;text-align:center;margin-bottom:14px}
.key-row{display:flex;flex-direction:column;gap:4px;padding:11px 4px;border-bottom:1px solid rgba(200,210,224,.055)}
.key-code{font-family:monospace;font-size:12px;color:var(--silver-hi);word-break:break-all}
.key-actions{display:flex;gap:6px;margin-top:4px;flex-wrap:wrap}
.badge{font-size:9.5px;padding:3px 9px;border-radius:12px;font-weight:700;letter-spacing:.5px}
.badge-ok{background:rgba(0,255,166,.15);color:var(--neon);border:1px solid rgba(0,255,166,.4)}
.badge-err{background:rgba(255,77,109,.15);color:var(--red);border:1px solid rgba(255,77,109,.4)}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%) translateY(90px) scale(.9);background:rgba(14,18,26,.97);backdrop-filter:blur(18px);border:1px solid rgba(200,210,224,.35);border-radius:14px;padding:12px 22px;font-size:12.5px;font-weight:600;color:var(--silver-hi);transition:transform .4s cubic-bezier(.2,.8,.2,1),opacity .3s;z-index:100;opacity:0;box-shadow:0 10px 32px rgba(0,0,0,.65);max-width:90vw;word-break:break-all}
.toast.show{transform:translateX(-50%) translateY(0) scale(1);opacity:1}
"""

def page(title, body, is_admin=False):
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>{title}</title><style>{CSS}</style></head><body>
<div class="wrap">
<div class="brand">
<svg viewBox="0 0 24 24" fill="none" stroke="#e8edf5" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z"/></svg>
<div><div class="brand-t">KANHA ESP</div><div class="brand-s">{'ADMINISTRATOR' if is_admin else 'PREMIUM OVERLAY SYSTEM'}</div></div>
</div>
{body}
</div>
<div class="toast" id="toast">Ready</div>
<script>
const toast=document.getElementById('toast');
function showToast(m){{toast.textContent=m;toast.classList.add('show');clearTimeout(toast._t);toast._t=setTimeout(()=>toast.classList.remove('show'),3500)}}
</script></body></html>"""

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send_bytes(self, data, ctype, status=200):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        p = urllib.parse.urlparse(self.path)
        path = p.path
        qs = urllib.parse.parse_qs(p.query)

        if path == "/" or path == "/panel.html":
            key = (qs.get("key") or [""])[0]
            if key: self._auth_user(key)
            else: self._login_page()
            return
        if path == "/admin":
            self._admin_page(qs); return
        if path == "/load":
            self.send_bytes(json.dumps(read_cfg()).encode(), "application/json"); return
        if path == "/status":
            db = load_db()
            live = len([u for u,t in db["users"].items() if now_ts()-t < 180])
            self.send_bytes(json.dumps({"system_on": db["system_on"],"live":live,"keys":len(db["keys"])}).encode(), "application/json")
            return
        if path == "/launch":
            self.send_bytes(b"Cloud launch not available.", "text/plain"); return
        self.send_response(404); self.end_headers()

    def _login_page(self):
        body = """<div class="card">
<div class="card-title"><span class="dot"></span>License Auth</div>
<div class="field"><div class="label">License Key</div>
<input type="text" id="key" placeholder="FFMAX-XXXX-XXXX-XXXX" autofocus></div>
<button class="btn btn-green" onclick="doLogin()">VERIFY & CONTINUE</button>
</div>
<div class="card" style="padding:14px 16px">
<div style="text-align:center;font-size:11.5px;color:var(--muted);line-height:1.7">
Admin? <a href="/admin" style="color:var(--silver);text-decoration:none;font-weight:600">Admin Panel →</a>
</div></div>
<script>
function doLogin(){const k=document.getElementById('key').value.trim();if(!k){showToast('Enter a key');return}
location.href='/?key='+encodeURIComponent(k)}
document.getElementById('key').addEventListener('keypress',e=>{if(e.key==='Enter')doLogin()});
</script>"""
        self.send_bytes(page("Login", body).encode(), "text/html")

    def _auth_user(self, key):
        db = load_db()
        if not db["system_on"]:
            body = '<div class="card"><div class="err">System OFFLINE.</div><a href="/" style="display:block;text-align:center;color:var(--silver);text-decoration:none;font-size:13px;margin-top:8px">← Back</a></div>'
            self.send_bytes(page("Offline", body).encode(), "text/html", 503); return

        v = validate_any_key(key)
        if not v:
            body = '<div class="card"><div class="err">Invalid license key</div><a href="/" style="display:block;text-align:center;color:var(--silver);text-decoration:none;font-size:13px;margin-top:8px">← Back</a></div>'
            self.send_bytes(page("Invalid", body).encode(), "text/html", 401); return
        if v.get("revoked"):
            body = '<div class="card"><div class="err">License revoked</div><a href="/" style="display:block;text-align:center;color:var(--silver);text-decoration:none;font-size:13px;margin-top:8px">← Back</a></div>'
            self.send_bytes(page("Revoked", body).encode(), "text/html", 403); return
        if v.get("expired"):
            body = f'<div class="card"><div class="err">Expired on {fmt(v["expires"])}</div><a href="/" style="display:block;text-align:center;color:var(--silver);text-decoration:none;font-size:13px;margin-top:8px">← Back</a></div>'
            self.send_bytes(page("Expired", body).encode(), "text/html", 403); return

        db["users"][key] = now_ts()
        if key in db["keys"]:
            db["keys"][key]["uses"] = db["keys"][key].get("uses", 0) + 1
        save_db(db)

        p = None
        for cand in [
            "panel.html",
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "panel.html"),
            os.path.join(HOME, "panel.html"),
            "/opt/render/project/src/panel.html"
        ]:
            if os.path.exists(cand):
                p = cand
                break
        if not p:
            self.send_bytes(b"<h1>panel.html missing</h1>", "text/html", 500); return
        with open(p, "r") as f: html = f.read()
        html = html.replace("__LICENSE_KEY__", key)
        html = html.replace("__EXPIRES__", str(v["expires"]))
        html = html.replace("__LABEL__", v.get("label", "user"))
        self.send_bytes(html.encode(), "text/html")

    def _admin_page(self, qs):
        db = load_db()
        authed = (qs.get("pass") or [""])[0] == ADMIN_PASS
        if not authed:
            body = """<div class="card">
<div class="card-title"><span class="dot"></span>Admin Login</div>
<div class="field"><div class="label">Password</div>
<input type="password" id="pw" placeholder="Enter admin password"></div>
<button class="btn btn-green" onclick="doAdmin()">UNLOCK ADMIN</button>
</div>
<script>
function doAdmin(){const p=document.getElementById('pw').value;if(!p){showToast('Enter password');return}
location.href='/admin?pass='+encodeURIComponent(p)}
document.getElementById('pw').addEventListener('keypress',e=>{if(e.key==='Enter')doAdmin()});
</script>"""
            self.send_bytes(page("Admin Login", body, True).encode(), "text/html"); return

        live = len([u for u,t in db["users"].items() if now_ts()-t < 180])
        total = len(db["keys"])
        active = sum(1 for v in db["keys"].values() if not v.get("revoked") and v["expires"] > now_ts())

        keys_html = ""
        if MASTER_KEY in db["keys"]:
            keys_html += f"""<div class="key-row" style="background:rgba(0,255,166,.08);padding:12px;border-radius:12px;margin-bottom:10px;border:1px solid rgba(0,255,166,.3)">
<div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
<div class="key-code" style="color:#00ffa6;font-weight:700">{MASTER_KEY}</div>
<span class="badge badge-ok">MASTER</span>
</div>
<div class="row-sub">Permanent — never expires</div>
<div class="key-actions"><button class="btn btn-sm btn-green" onclick="copyKey('{MASTER_KEY}')">Copy Master</button></div>
</div>"""

        if not db["keys"]:
            keys_html += '<div style="text-align:center;color:var(--muted);padding:24px;font-size:12px">No keys yet</div>'
        else:
            for k, v in sorted(db["keys"].items(), key=lambda x: -x[1]["created"]):
                if k == MASTER_KEY: continue
                if v.get("revoked"): badge = '<span class="badge badge-err">REVOKED</span>'
                elif v["expires"] < now_ts(): badge = '<span class="badge badge-err">EXPIRED</span>'
                else: badge = '<span class="badge badge-ok">ACTIVE</span>'
                keys_html += f"""<div class="key-row">
<div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
<div class="key-code">{k}</div>{badge}</div>
<div class="row-sub">{v.get('label','user')} • expires {fmt(v['expires'])} • uses {v.get('uses',0)}</div>
<div class="key-actions">
<button class="btn btn-sm" onclick="copyKey('{k}')">Copy</button>
<button class="btn btn-sm btn-green" onclick="resetKey('{k}')">Reset 7d</button>
<button class="btn btn-sm btn-red" onclick="revokeKey('{k}')">Revoke</button>
<button class="btn btn-sm btn-red" onclick="delKey('{k}')">Delete</button>
</div></div>"""

        sys_state = "ONLINE" if db["system_on"] else "OFFLINE"

        body = f"""<div class="card">
<div class="card-title"><span class="dot"></span>Dashboard</div>
<div class="stat-grid">
<div class="stat"><div class="stat-l">Total Keys</div><div class="stat-v">{total}</div></div>
<div class="stat"><div class="stat-l">Active</div><div class="stat-v">{active}</div></div>
<div class="stat"><div class="stat-l">Live Users</div><div class="stat-v">{live}</div></div>
<div class="stat"><div class="stat-l">System</div><div class="stat-v" style="color:{'#00ffa6' if db['system_on'] else '#ff4d6d'};font-size:16px">{sys_state}</div></div>
</div>
<button class="btn {'btn-red' if db['system_on'] else 'btn-green'}" onclick="toggleSys()" style="margin-top:12px">{'SHUTDOWN SYSTEM' if db['system_on'] else 'ACTIVATE SYSTEM'}</button>
</div>

<div class="card">
<div class="card-title"><span class="dot"></span>Generate Key (Permanent)</div>
<div class="field"><div class="label">Username / Label</div>
<input type="text" id="glabel" placeholder="kanha" value="kanha"></div>
<div class="field"><div class="label">Expiry Days</div>
<input type="text" id="gdays" placeholder="30" value="30"></div>
<button class="btn btn-green" onclick="genKey()">GENERATE NEW KEY</button>
<div style="margin-top:8px;font-size:10.5px;color:var(--muted);text-align:center">Stateless signed key — Render restart pe bhi valid</div>
</div>

<div class="card">
<div class="card-title"><span class="dot"></span>All Keys ({total})</div>
{keys_html}
</div>

<div class="card">
<div class="card-title"><span class="dot"></span>Danger Zone</div>
<div class="row"><div class="row-left"><div><div class="row-label">Master Reset</div><div class="row-sub">Delete all keys & reset</div></div></div>
<button class="btn btn-sm btn-red" onclick="masterReset()">RESET ALL</button></div>
</div>

<script>
function api(u,b){{return fetch(u,{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(b||{{}})}}).then(r=>r.text())}}
function genKey(){{const label=document.getElementById('glabel').value.trim()||'user';const days=parseInt(document.getElementById('gdays').value)||30;showToast('Generating...');api('/admin/gen',{{label,days}}).then(k=>{{showToast('KEY: '+k);navigator.clipboard.writeText(k).catch(()=>{{}});setTimeout(()=>location.reload(),2500)}}).catch(e=>showToast('Error: '+e))}}
function resetKey(k){{api('/admin/reset',{{key:k}}).then(()=>{{showToast('Reset');setTimeout(()=>location.reload(),700)}})}}
function revokeKey(k){{api('/admin/revoke',{{key:k}}).then(()=>{{showToast('Revoked');setTimeout(()=>location.reload(),700)}})}}
function delKey(k){{api('/admin/del',{{key:k}}).then(()=>{{showToast('Deleted');setTimeout(()=>location.reload(),700)}})}}
function toggleSys(){{api('/admin/toggle',{{}}).then(()=>{{showToast('Toggled');setTimeout(()=>location.reload(),700)}})}}
function masterReset(){{if(!confirm('Delete ALL keys?'))return;api('/admin/masterreset',{{}}).then(()=>{{showToast('Reset done');setTimeout(()=>location.reload(),900)}})}}
function copyKey(k){{navigator.clipboard.writeText(k).then(()=>showToast('Copied: '+k)).catch(()=>showToast(k))}}
</script>"""
        self.send_bytes(page("Admin Panel", body, True).encode(), "text/html")

    def do_POST(self):
        p = urllib.parse.urlparse(self.path); path = p.path
        n = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(n).decode() if n else "{}"
        try: data = json.loads(body) if body.strip() else {}
        except Exception: data = {}

        if path == "/save":
            write_cfg(data); self.send_bytes(b"saved","text/plain"); return
        if path == "/heartbeat":
            db = load_db(); k = data.get("key")
            if k: db["users"][k] = now_ts(); save_db(db)
            self.send_bytes(b"ok","text/plain"); return
        if path == "/admin/gen":
            label = (data.get("label") or "user").strip().upper()
            days = int(data.get("days", 30))
            key = make_signed_key(label, days)
            self.send_bytes(key.encode(),"text/plain"); return
        if path == "/admin/revoke":
            db = load_db(); k = data.get("key")
            if k == MASTER_KEY:
                self.send_bytes(b"Master protected","text/plain"); return
            if k in db["keys"]: db["keys"][k]["revoked"] = True; save_db(db)
            self.send_bytes(b"ok","text/plain"); return
        if path == "/admin/reset":
            db = load_db(); k = data.get("key")
            if k in db["keys"]:
                db["keys"][k]["expires"] = now_ts() + 7*86400
                db["keys"][k]["revoked"] = False
                db["keys"][k]["uses"] = 0
                save_db(db)
            self.send_bytes(b"ok","text/plain"); return
        if path == "/admin/del":
            db = load_db(); k = data.get("key")
            if k == MASTER_KEY:
                self.send_bytes(b"Master protected","text/plain"); return
            if k in db["keys"]: del db["keys"][k]; save_db(db)
            self.send_bytes(b"ok","text/plain"); return
        if path == "/admin/toggle":
            db = load_db(); db["system_on"] = not db["system_on"]; save_db(db)
            self.send_bytes(b"ok","text/plain"); return
        if path == "/admin/masterreset":
            save_db({"keys":{},"system_on":True,"users":{}})
            self.send_bytes(b"ok","text/plain"); return
        self.send_response(404); self.end_headers()

if __name__ == "__main__":
    print(f"FF ESP Server -> http://0.0.0.0:{PORT}")
    print(f"Admin Pass: {ADMIN_PASS}")
    print(f"Master Key: {MASTER_KEY}")
    http.server.HTTPServer(("0.0.0.0", PORT), H).serve_forever()
