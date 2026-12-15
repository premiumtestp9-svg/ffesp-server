#!/data/data/com.termux/files/usr/bin/python3
import http.server, json, subprocess, time, os, urllib.parse, secrets
from datetime import datetime

PORT = int(os.environ.get("PORT", 8081))
HOME = os.path.expanduser("~")
DB_PATH = os.path.join(HOME, "ffesp", "licenses.json")
ROOT_CFG = "/data/local/tmp/ffesp/localConfig.json"
FALLBACK_CFG = os.path.join(HOME, "localConfig.json")
ADMIN_PASS = "ffesp_admin_2026"

def load_db():
    if not os.path.exists(DB_PATH):
        return {"keys": {}, "system_on": True, "users": {}}
    with open(DB_PATH) as f: d = json.load(f)
    d.setdefault("keys", {}); d.setdefault("system_on", True); d.setdefault("users", {})
    return d

def save_db(db):
    with open(DB_PATH, "w") as f: json.dump(db, f, indent=2)

def now_ts(): return int(time.time())
def fmt(ts): return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")

def is_root():
    try:
        r = subprocess.run(["su","-c","id"], capture_output=True, text=True, timeout=4)
        return "uid=0" in (r.stdout or "")
    except Exception: return False

CFG_PATH = ROOT_CFG if is_root() else FALLBACK_CFG
DEFAULT_CFG = {"enabled":True,"box":True,"health":True,"name":False,"lines":False,
               "head_marker":False,"aimbot":False,"silent_aim":False,"aim_fov":False,
               "no_recoil":False,"no_reload":False,"ghost_hack":False,"speed_boost":False,
               "max_dist":200}

def read_cfg():
    try:
        with open(CFG_PATH) as f: return json.load(f)
    except Exception:
        c = DEFAULT_CFG.copy(); write_cfg(c); return c

def write_cfg(cfg):
    os.makedirs(os.path.dirname(CFG_PATH), exist_ok=True)
    with open(CFG_PATH, "w") as f: json.dump(cfg, f, indent=2)

def sh(cmd):
    try: return subprocess.run(["su","-c",cmd], capture_output=True, text=True, timeout=25)
    except Exception: return None

# ============ SHARED DARK+SILVER UI ============
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
*{margin:0;padding:0;box-sizing:border-box;-webkit-tap-highlight-color:transparent}
:root{--bg1:#07090f;--bg2:#0d1018;--bg3:#131720;--silver:#c8d2e0;--silver-hi:#f2f6fc;
--silver-lo:#8b97ab;--neon:#00ffa6;--cyan:#00d4ff;--red:#ff4d6d;
--glass:rgba(22,26,36,.62);--border:rgba(200,210,224,.10);--text:#e8edf5;--muted:#6e7a94}
body{font-family:'Inter',sans-serif;color:var(--text);min-height:100vh;
background:radial-gradient(ellipse at 15% 0%,#111a2b 0%,transparent 55%),
radial-gradient(ellipse at 85% 30%,#1b1428 0%,transparent 55%),
linear-gradient(160deg,var(--bg1),var(--bg2) 45%,var(--bg3));
background-attachment:fixed;padding:20px 14px 110px;overflow-x:hidden;position:relative}
body::before{content:'';position:fixed;inset:0;pointer-events:none;z-index:0;
background-image:linear-gradient(rgba(200,210,224,.028) 1px,transparent 1px),
linear-gradient(90deg,rgba(200,210,224,.028) 1px,transparent 1px);
background-size:44px 44px;
mask-image:radial-gradient(circle at 50% 25%,#000,transparent 75%);
-webkit-mask-image:radial-gradient(circle at 50% 25%,#000,transparent 75%);
animation:gridDrift 22s linear infinite}
@keyframes gridDrift{to{background-position:44px 44px}}
.wrap{position:relative;z-index:2;max-width:500px;margin:0 auto}
@keyframes cardIn{from{opacity:0;transform:translateY(22px) scale(.97)}to{opacity:1;transform:none}}
@keyframes slideDown{from{opacity:0;transform:translateY(-16px)}to{opacity:1;transform:none}}
.brand{display:flex;align-items:center;gap:12px;justify-content:center;margin-bottom:18px;
padding:11px 16px;background:linear-gradient(135deg,rgba(200,210,224,.07),rgba(200,210,224,.02));
border:1px solid var(--border);border-radius:16px;backdrop-filter:blur(18px);
animation:slideDown .6s cubic-bezier(.2,.8,.2,1);box-shadow:inset 0 1px 0 rgba(255,255,255,.07)}
.brand svg{width:28px;height:28px}
.brand-t{font-size:12.5px;font-weight:800;letter-spacing:1.6px;
background:linear-gradient(180deg,#fff,#9fb0c6);-webkit-background-clip:text;background-clip:text;color:transparent}
.brand-s{font-size:9.5px;color:var(--muted);letter-spacing:1px;margin-top:1px}
.card{background:var(--glass);backdrop-filter:blur(22px) saturate(140%);
-webkit-backdrop-filter:blur(22px) saturate(140%);
border:1px solid var(--border);border-radius:22px;padding:18px 16px 14px;margin-bottom:15px;
position:relative;box-shadow:0 14px 40px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.07);
transform-style:preserve-3d;transition:transform .25s cubic-bezier(.2,.8,.2,1),box-shadow .25s;
animation:cardIn .55s cubic-bezier(.2,.8,.2,1) backwards;overflow:hidden}
.card::before{content:'';position:absolute;top:0;left:12%;right:12%;height:1.5px;
background:linear-gradient(90deg,transparent,var(--silver-hi),transparent);
opacity:.6;animation:edgeGlow 3.5s ease-in-out infinite}
@keyframes edgeGlow{0%,100%{opacity:.25}50%{opacity:.9}}
.card-title{font-size:11px;font-weight:700;letter-spacing:1.6px;color:var(--silver);
text-transform:uppercase;margin-bottom:14px;display:flex;align-items:center;gap:9px}
.dot{width:7px;height:7px;border-radius:50%;background:var(--neon);
box-shadow:0 0 10px var(--neon);animation:dotPulse 1.6s ease-in-out infinite}
@keyframes dotPulse{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.3);opacity:.6}}
.row{display:flex;justify-content:space-between;align-items:center;padding:12px 4px;
border-bottom:1px solid rgba(200,210,224,.055)}
.row:last-child{border-bottom:none}
.row-left{display:flex;align-items:center;gap:11px}
.ico{width:32px;height:32px;border-radius:10px;flex-shrink:0;display:flex;align-items:center;
justify-content:center;background:linear-gradient(180deg,rgba(200,210,224,.08),rgba(200,210,224,.02));
border:1px solid var(--border);color:var(--silver-lo);transition:all .3s}
.ico svg{width:16px;height:16px;stroke:currentColor;stroke-width:1.8;fill:none;
stroke-linecap:round;stroke-linejoin:round}
.row.active .ico{background:linear-gradient(180deg,rgba(0,255,166,.16),rgba(0,255,166,.04));
border-color:rgba(0,255,166,.4);color:var(--neon);box-shadow:0 0 14px rgba(0,255,166,.22)}
.row-label{font-size:13.5px;font-weight:600;color:#dfe6f0}
.row-sub{font-size:10.5px;color:var(--muted);margin-top:2px}
.row.active .row-label{color:var(--neon)}
.sw{position:relative;width:50px;height:28px;flex-shrink:0;background:rgba(200,210,224,.08);
border-radius:15px;cursor:pointer;border:1px solid rgba(200,210,224,.12);
box-shadow:inset 0 2px 6px rgba(0,0,0,.55);transition:all .35s cubic-bezier(.4,0,.2,1)}
.sw.on{background:linear-gradient(135deg,#d8e2f0,#9fb0c6);
border-color:rgba(255,255,255,.5);box-shadow:0 0 16px rgba(200,210,224,.4),
inset 0 2px 6px rgba(0,0,0,.2)}
.sw::after{content:'';position:absolute;top:3px;left:3px;width:20px;height:20px;border-radius:50%;
background:linear-gradient(180deg,#fff,#cfd8e6);transition:all .35s cubic-bezier(.4,0,.2,1);
box-shadow:0 3px 8px rgba(0,0,0,.45),inset 0 1px 2px rgba(255,255,255,.9)}
.sw.on::after{left:25px;transform:scale(1.06)}
.slider-head{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:12px}
.slider-val{font-size:15px;font-weight:800;color:var(--silver-hi);
text-shadow:0 0 14px rgba(200,210,224,.4);font-variant-numeric:tabular-nums}
input[type=range]{-webkit-appearance:none;width:100%;height:6px;border-radius:3px;
background:rgba(200,210,224,.1);outline:none;box-shadow:inset 0 1px 3px rgba(0,0,0,.6)}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:22px;height:22px;
border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff,#9fb0c6 70%);
cursor:pointer;border:2px solid rgba(255,255,255,.75);
box-shadow:0 0 14px rgba(200,210,224,.6),0 3px 8px rgba(0,0,0,.5)}
.btn{width:100%;padding:16px;margin-top:8px;
background:linear-gradient(135deg,#e6edf7 0%,#a8b6cc 48%,#7b8aa3 100%);
background-size:200% 200%;color:#080c14;border:none;border-radius:16px;
font-family:'Inter',sans-serif;font-weight:800;font-size:14.5px;letter-spacing:.4px;
cursor:pointer;box-shadow:0 10px 30px rgba(200,210,224,.22),
inset 0 2px 0 rgba(255,255,255,.85),inset 0 -3px 0 rgba(0,0,0,.25);
display:flex;align-items:center;justify-content:center;gap:10px;position:relative;overflow:hidden;
animation:btnGrad 4s ease infinite;transition:transform .15s}
@keyframes btnGrad{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
.btn:active{transform:scale(.97) translateY(1px)}
.btn::after{content:'';position:absolute;top:0;left:-120%;width:60%;height:100%;
background:linear-gradient(90deg,transparent,rgba(255,255,255,.65),transparent);
animation:shine 2.8s ease-in-out infinite}
@keyframes shine{0%{left:-120%}60%,100%{left:130%}}
.btn-green{background:linear-gradient(135deg,#00ffa6 0%,#00d4ff 55%,#7b61ff 100%) !important}
.btn-red{background:linear-gradient(135deg,#ff4d6d 0%,#c9184a 100%) !important;color:#fff !important}
.field{margin-bottom:14px}
.label{font-size:10.5px;color:var(--silver-lo);letter-spacing:1.3px;text-transform:uppercase;
margin-bottom:7px;font-weight:700}
input[type=text],input[type=password]{width:100%;padding:14px 16px;
background:rgba(200,210,224,.055);border:1px solid var(--border);border-radius:12px;
color:var(--text);font-family:'Inter',sans-serif;font-size:14px;outline:none;transition:all .25s}
input[type=text]:focus,input[type=password]:focus{border-color:rgba(200,210,224,.45);
background:rgba(200,210,224,.08);box-shadow:0 0 0 3px rgba(200,210,224,.1)}
.err{background:rgba(255,77,109,.12);border:1px solid rgba(255,77,109,.4);color:#ff8a9e;
padding:12px;border-radius:12px;font-size:12.5px;text-align:center;margin-bottom:14px}
.ok{background:rgba(0,255,166,.1);border:1px solid rgba(0,255,166,.35);color:var(--neon);
padding:12px;border-radius:12px;font-size:12.5px;text-align:center;margin-bottom:14px}
.timer{background:linear-gradient(135deg,rgba(200,210,224,.09),rgba(200,210,224,.02));
border:1px solid rgba(200,210,224,.18);border-radius:16px;padding:14px 16px;
margin-bottom:15px;display:flex;justify-content:space-between;align-items:center;
backdrop-filter:blur(18px);animation:cardIn .55s cubic-bezier(.2,.8,.2,1) backwards}
.t-label{font-size:10px;color:var(--silver-lo);letter-spacing:1.5px;text-transform:uppercase;font-weight:700}
.t-val{font-size:20px;font-weight:800;color:#fff;margin-top:3px;font-variant-numeric:tabular-nums}
.t-key{font-size:9.5px;color:var(--muted);margin-top:3px;font-family:monospace}
.badge{font-size:10px;padding:6px 12px;background:rgba(0,255,166,.15);
border:1px solid rgba(0,255,166,.45);border-radius:20px;color:var(--neon);
font-weight:700;letter-spacing:.8px;animation:dotPulse 2s ease-in-out infinite}
.badge.off{background:rgba(255,77,109,.15);border-color:rgba(255,77,109,.45);color:var(--red)}
.stat-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:4px}
.stat{background:rgba(200,210,224,.045);border:1px solid var(--border);border-radius:13px;padding:13px}
.stat-l{font-size:9.5px;color:var(--muted);letter-spacing:1px;text-transform:uppercase}
.stat-v{font-size:19px;font-weight:800;color:var(--silver-hi);margin-top:4px}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%) translateY(90px) scale(.9);
background:rgba(14,18,26,.97);backdrop-filter:blur(18px);border:1px solid rgba(200,210,224,.35);
border-radius:14px;padding:12px 22px;font-size:12.5px;font-weight:600;color:var(--silver-hi);
transition:transform .4s cubic-bezier(.2,.8,.2,1),opacity .3s;z-index:100;opacity:0;
box-shadow:0 10px 32px rgba(0,0,0,.65)}
.toast.show{transform:translateX(-50%) translateY(0) scale(1);opacity:1}
.status-bar{margin-top:14px;display:flex;align-items:center;justify-content:center;gap:9px;
font-size:11.5px;color:var(--muted)}
.status-dot{width:7px;height:7px;border-radius:50%;background:var(--neon);
animation:pulse 1.8s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:1;box-shadow:0 0 0 0 rgba(0,255,166,.5)}
50%{opacity:.7;box-shadow:0 0 0 7px rgba(0,255,166,0)}}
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
function showToast(m){{toast.textContent=m;toast.classList.add('show');clearTimeout(toast._t);toast._t=setTimeout(()=>toast.classList.remove('show'),1900)}}
</script></body></html>"""

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send_bytes(self, data, ctype, status=200):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers(); self.wfile.write(data)

    def do_GET(self):
        p = urllib.parse.urlparse(self.path); path = p.path
        qs = urllib.parse.parse_qs(p.query)

        if path == "/" or path == "/panel.html":
            key = (qs.get("key") or [""])[0]
            if key: self._auth_user(key)
            else: self._login_page()
            return
        if path == "/admin":
            self._admin_page(qs)
            return
        if path == "/load":
            self.send_bytes(json.dumps(read_cfg()).encode(), "application/json"); return
        if path == "/launch":
            self.send_bytes(self._launch().encode(), "text/plain"); return
        if path == "/status":
            db = load_db()
            self.send_bytes(json.dumps({"system_on": db["system_on"], "live": len([u for u,t in db["users"].items() if now_ts()-t<180])}).encode(), "application/json")
            return
        self.send_response(404); self.end_headers()

    def _login_page(self):
        body = """<div class="card">
<div class="card-title"><span class="dot"></span>License Auth</div>
<div class="field"><div class="label">License Key</div>
<input type="text" id="key" placeholder="FFMAX-XXXX-XXXX-XXXX-XXXX" autofocus></div>
<button class="btn" onclick="doLogin()">
<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M5 12h14M13 5l7 7-7 7"/></svg>
VERIFY & CONTINUE</button>
<div class="status-bar"><div class="status-dot"></div><span>Premium Authentication</span></div>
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
            body = '<div class="card"><div class="err">System is currently OFFLINE. Contact admin.</div></div>'
            self.send_bytes(page("Offline", body).encode(), "text/html", 503); return
        if key not in db["keys"]:
            body = '<div class="card"><div class="err">Invalid license key</div><a href="/" style="display:block;text-align:center;color:var(--silver);text-decoration:none;font-size:13px;margin-top:8px">← Back to login</a></div>'
            self.send_bytes(page("Invalid", body).encode(), "text/html", 401); return
        info = db["keys"][key]
        if info["revoked"]:
            body = '<div class="card"><div class="err">License revoked</div><a href="/" style="display:block;text-align:center;color:var(--silver);text-decoration:none;font-size:13px;margin-top:8px">← Back</a></div>'
            self.send_bytes(page("Revoked", body).encode(), "text/html", 403); return
        if info["expires"] < now_ts():
            body = f'<div class="card"><div class="err">Expired on {fmt(info["expires"])}</div><a href="/" style="display:block;text-align:center;color:var(--silver);text-decoration:none;font-size:13px;margin-top:8px">← Back</a></div>'
            self.send_bytes(page("Expired", body).encode(), "text/html", 403); return

        # update heartbeat
        db["users"][key] = now_ts(); save_db(db)
        info["uses"] += 1; save_db(db)

        p = os.path.join(HOME, "ffesp", "panel.html")
        with open(p, "r") as f: html = f.read()
        html = html.replace("__LICENSE_KEY__", key)
        html = html.replace("__EXPIRES__", str(info["expires"]))
        html = html.replace("__LABEL__", info["label"])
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
            self.send_bytes(page("Admin", body, True).encode(), "text/html"); return

        live = len([u for u, t in db["users"].items() if now_ts() - t < 180])
        total = len(db["keys"])
        active = sum(1 for v in db["keys"].values() if not v["revoked"] and v["expires"] > now_ts())
        sys_state = "ONLINE" if db["system_on"] else "OFFLINE"
        badge_cls = "" if db["system_on"] else " off"

        keys_rows = ""
        for k, v in db["keys"].items():
            st = "REVOKED" if v["revoked"] else ("EXPIRED" if v["expires"] < now_ts() else "ACTIVE")
            col = "#ff4d6d" if st != "ACTIVE" else "#00ffa6"
            keys_rows += f"""<div class="row">
<div><div class="row-label" style="font-family:monospace;font-size:12px">{k}</div>
<div class="row-sub">{v['label']} • {fmt(v['expires'])} • <span style="color:{col}">{st}</span></div></div>
<div style="display:flex;gap:6px">
<button class="btn btn-red" style="padding:6px 11px;font-size:10.5px;width:auto;margin:0;border-radius:9px" onclick="revoke('{k}')">Revoke</button>
<button class="btn" style="padding:6px 11px;font-size:10.5px;width:auto;margin:0;border-radius:9px" onclick="extend('{k}')">+7d</button>
</div></div>"""

        body = f"""<div class="timer">
<div><div class="t-label">System Status</div>
<div class="t-val">{sys_state}</div></div>
<div class="badge{badge_cls}">{sys_state}</div>
</div>
<div class="card">
<div class="card-title"><span class="dot"></span>Dashboard</div>
<div class="stat-grid">
<div class="stat"><div class="stat-l">Total Keys</div><div class="stat-v">{total}</div></div>
<div class="stat"><div class="stat-l">Active</div><div class="stat-v">{active}</div></div>
<div class="stat"><div class="stat-l">Live Users</div><div class="stat-v">{live}</div></div>
<div class="stat"><div class="stat-l">Kill Switch</div><div class="stat-v" style="color:{'#00ffa6' if db['system_on'] else '#ff4d6d'};font-size:15px">{'ON' if db['system_on'] else 'OFF'}</div></div>
</div>
<button class="btn {'btn-red' if db['system_on'] else 'btn-green'}" onclick="toggleSys()" style="margin-top:12px">
{'SHUTDOWN SYSTEM' if db['system_on'] else 'ACTIVATE SYSTEM'}</button>
</div>
<div class="card">
<div class="card-title"><span class="dot"></span>Generate Key</div>
<div class="field"><div class="label">Username</div><input type="text" id="glabel" placeholder="e.g. kanha"></div>
<div class="field"><div class="label">Days</div><input type="text" id="gdays" placeholder="7" value="7"></div>
<button class="btn btn-green" onclick="genKey()">GENERATE NEW KEY</button>
</div>
<div class="card">
<div class="card-title"><span class="dot"></span>All Keys ({total})</div>
{keys_rows if keys_rows else '<div style="text-align:center;color:var(--muted);padding:20px;font-size:12px">No keys yet</div>'}
</div>
<script>
function api(u,b){{return fetch(u,{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(b)}}).then(r=>r.text())}}
function genKey(){{api('/admin/gen',{{label:document.getElementById('glabel').value||'user',days:+document.getElementById('gdays').value||7}}).then(t=>{{showToast('Key: '+t);setTimeout(()=>location.reload(),1400)}})}}
function revoke(k){{api('/admin/revoke',{{key:k}}).then(()=>{{showToast('Revoked');setTimeout(()=>location.reload(),700)}})}}
function extend(k){{api('/admin/extend',{{key:k,days:7}}).then(()=>{{showToast('+7 days');setTimeout(()=>location.reload(),700)}})}}
function toggleSys(){{api('/admin/toggle',{{}}).then(()=>{{showToast('System toggled');setTimeout(()=>location.reload(),700)}})}}
</script>"""
        self.send_bytes(page("Admin Panel", body, True).encode(), "text/html")

    def do_POST(self):
        p = urllib.parse.urlparse(self.path); path = p.path
        n = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(n).decode() if n else "{}"
        try: data = json.loads(body) if body.strip() else {}
        except Exception: data = {}

        if path == "/save":
            try:
                write_cfg(data)
                if is_root():
                    os.makedirs(os.path.dirname(ROOT_CFG), exist_ok=True)
                    with open(ROOT_CFG, "w") as f: json.dump(data, f, indent=2)
                self.send_bytes(b"saved", "text/plain")
            except Exception as e: self.send_bytes(f"err:{e}".encode(), "text/plain")
            return

        if path == "/heartbeat":
            db = load_db()
            k = data.get("key")
            if k in db["keys"]:
                db["users"][k] = now_ts(); save_db(db)
            self.send_bytes(b"ok", "text/plain"); return

        if path == "/admin/gen":
            db = load_db()
            days = int(data.get("days", 7)); label = data.get("label", "user")
            key = gen_key()
            db["keys"][key] = {"label": label, "created": now_ts(),
                               "expires": now_ts() + days * 86400, "revoked": False, "uses": 0}
            save_db(db)
            self.send_bytes(key.encode(), "text/plain"); return

        if path == "/admin/revoke":
            db = load_db(); k = data.get("key")
            if k in db["keys"]:
                db["keys"][k]["revoked"] = True; save_db(db)
            self.send_bytes(b"ok", "text/plain"); return

        if path == "/admin/extend":
            db = load_db(); k = data.get("key"); d = int(data.get("days", 7))
            if k in db["keys"]:
                db["keys"][k]["expires"] += d * 86400; save_db(db)
            self.send_bytes(b"ok", "text/plain"); return

        if path == "/admin/toggle":
            db = load_db(); db["system_on"] = not db["system_on"]; save_db(db)
            self.send_bytes(b"ok", "text/plain"); return

        self.send_response(404); self.end_headers()

    def _launch(self):
        if not is_root():
            return "Root nahi hai — non-root pe inject nahi ho sakta"
        sh("am force-stop com.dts.freefiremax"); time.sleep(1)
        sh("am start -n com.dts.freefiremax/com.dts.freefiremax.MainActivity")
        pid = None
        for _ in range(30):
            r = sh("pidof com.dts.freefiremax")
            if r and r.stdout.strip(): pid = r.stdout.strip().split()[0]; break
            time.sleep(1)
        if not pid: return "FF MAX start nahi hua"
        time.sleep(8)
        r = sh(f"/data/local/tmp/ffesp/ffesp_injector {pid} /data/local/tmp/ffesp/libffesp.so")
        if r and "injected" in (r.stdout or ""): return f"Injected OK (pid {pid})"
        return "Inject fail"

def gen_key():
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    raw = ''.join(secrets.choice(chars) for _ in range(16))
    return "FFMAX-" + "-".join(raw[i:i+4] for i in range(0, 16, 4))

if __name__ == "__main__":
    print(f"FF ESP Server -> http://127.0.0.1:{PORT}")
    print(f"  User:  http://127.0.0.1:{PORT}")
    print(f"  Admin: http://127.0.0.1:{PORT}/admin  (pass: {ADMIN_PASS})")
    http.server.HTTPServer(("0.0.0.0", PORT), H).serve_forever()
