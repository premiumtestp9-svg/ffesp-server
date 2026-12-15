#!/data/data/com.termux/files/usr/bin/python3
import json, os, sys, time, secrets, string
from datetime import datetime

DB_PATH = os.path.expanduser("~/ffesp/licenses.json")
ADMIN_PASS = "ffesp_admin_2026"

def load_db():
    if not os.path.exists(DB_PATH):
        return {"keys": {}, "system_on": True, "users": {}}
    with open(DB_PATH) as f:
        d = json.load(f)
    d.setdefault("keys", {})
    d.setdefault("system_on", True)
    d.setdefault("users", {})
    return d

def save_db(db):
    with open(DB_PATH, "w") as f:
        json.dump(db, f, indent=2)

def now_ts(): return int(time.time())
def fmt(ts): return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")

def gen_key(prefix="FFMAX", length=16):
    chars = string.ascii_uppercase + string.digits
    raw = ''.join(secrets.choice(chars) for _ in range(length))
    return prefix + '-' + '-'.join(raw[i:i+4] for i in range(0, length, 4))

def cmd_admin():
    p = input("Admin password: ").strip()
    if p != ADMIN_PASS:
        print("[-] Access denied"); return
    db = load_db()

    while True:
        print(f"""
╔══════════════════════════════════════╗
║        ADMIN PANEL                   ║
╠══════════════════════════════════════╣
║  System: {'ONLINE' if db['system_on'] else 'OFFLINE'}                 ║
║  Total Keys: {len(db['keys']):<24}║
╠══════════════════════════════════════╣
║  1. Generate new key                 ║
║  2. List all keys                    ║
║  3. Revoke key                       ║
║  4. Extend expiry                    ║
║  5. Delete key                       ║
║  6. Toggle System ON/OFF             ║
║  7. View live users                  ║
║  0. Exit                             ║
╚══════════════════════════════════════╝""")
        ch = input("Choice: ").strip()

        if ch == "1":
            days = int(input("Expiry days [7]: ").strip() or "7")
            label = input("Username/Label [user]: ").strip() or "user"
            key = gen_key()
            exp = now_ts() + days * 86400
            db["keys"][key] = {"label": label, "created": now_ts(),
                               "expires": exp, "revoked": False, "uses": 0}
            save_db(db)
            print(f"\n[+] KEY: {key}")
            print(f"    Expires: {fmt(exp)}")
            print(f"    Link: http://127.0.0.1:8080/?key={key}")

        elif ch == "2":
            print(f"\n{'KEY':<26} {'LABEL':<12} {'EXPIRES':<18} {'STATUS'}")
            print("-" * 72)
            for k, v in db["keys"].items():
                st = "REVOKED" if v["revoked"] else ("EXPIRED" if v["expires"] < now_ts() else "ACTIVE")
                print(f"{k:<26} {v['label']:<12} {fmt(v['expires']):<18} {st}")

        elif ch == "3":
            key = input("Key: ").strip()
            if key in db["keys"]:
                db["keys"][key]["revoked"] = True; save_db(db); print("[+] Revoked")
            else: print("[-] Not found")

        elif ch == "4":
            key = input("Key: ").strip()
            days = int(input("Add days: ").strip() or "7")
            if key in db["keys"]:
                db["keys"][key]["expires"] += days * 86400; save_db(db)
                print(f"[+] New expiry: {fmt(db['keys'][key]['expires'])}")

        elif ch == "5":
            key = input("Key: ").strip()
            if key in db["keys"]:
                del db["keys"][key]; save_db(db); print("[+] Deleted")

        elif ch == "6":
            db["system_on"] = not db["system_on"]; save_db(db)
            print(f"[+] System is now {'ONLINE' if db['system_on'] else 'OFFLINE'}")

        elif ch == "7":
            live = [u for u, t in db["users"].items() if now_ts() - t < 180]
            print(f"\n[+] Live users: {len(live)}")
            for u in live: print("   -", u)

        elif ch == "0": break

def cmd_verify():
    key = input("Enter license key: ").strip()
    db = load_db()
    if key not in db["keys"]: print("[-] Invalid"); return
    info = db["keys"][key]
    if info["revoked"]: print("[-] Revoked"); return
    if info["expires"] < now_ts(): print("[-] Expired"); return
    info["uses"] += 1; save_db(db)
    left = info["expires"] - now_ts()
    print(f"[+] Valid | {info['label']} | {left//86400}d {(left%86400)//3600}h left")
    print(f"[+] Link: http://127.0.0.1:8080/?key={key}")

def main():
    print("\n╔══ FF MAX ESP — License CLI ══╗")
    print("  1. Verify key\n  2. Admin panel\n  0. Exit")
    c = input("Choice: ").strip()
    if c == "1": cmd_verify()
    elif c == "2": cmd_admin()

if __name__ == "__main__": main()
