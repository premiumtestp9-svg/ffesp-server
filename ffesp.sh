#!/data/data/com.termux/files/usr/bin/bash
# ══════════════════════════════════════════
#   KANHA OFC — FF MAX ESP AUTO SYSTEM
# ══════════════════════════════════════════

R='\033[0;31m'; G='\033[0;32m'; Y='\033[1;33m'
C='\033[0;36m'; M='\033[0;35m'; W='\033[1;37m'; D='\033[0;90m'; N='\033[0m'
BOLD='\033[1m'

SERVER="https://ffesp-server.onrender.com"
REPO="https://raw.githubusercontent.com/premiumtestp9-svg/ffesp-server/main"
DIR="/data/local/tmp/ffesp"
PKG="com.dts.freefiremax"

clear
echo -e "${G}${BOLD}"
echo "  KANHA OFC — PREMIUM ESP"
echo "  v2.0 • KANHA OFC"
echo -e "${N}"
echo ""

# ROOT CHECK
echo -e "${C}▸ ROOT CHECK${N}"
su -c "id" 2>/dev/null | grep -q "uid=0" || { echo -e "${R}✗ Root denied${N}"; exit 1; }
su -c "setenforce 0" 2>/dev/null
echo -e "${G}✓ Root granted${N}\n"

# KEY PROMPT
echo -e "${M}╔══════════════════════════════════════╗${N}"
echo -e "${M}║  ${W}ENTER LICENSE KEY${N}                    ${M}║${N}"
echo -e "${M}╚══════════════════════════════════════╝${N}"
echo -ne "${C}▸ ${W}Key${N}${D}:${N} "
read -r KEY
[ -z "$KEY" ] && echo -e "${R}✗ No key${N}" && exit 1

echo -e "${D}  Verifying...${N}"
CODE=$(curl -s -o /dev/null -w "%{http_code}" "$SERVER/?key=$KEY" 2>/dev/null)
if [ "$CODE" != "200" ]; then
    echo -e "${R}✗ Invalid / expired key${N}"; exit 1
fi
echo -e "${G}✓ Key valid${N}\n"

# DOWNLOAD MODULES
echo -e "${C}▸ Downloading modules...${N}"
su -c "mkdir -p $DIR" 2>/dev/null
su -c "curl -sL $REPO/libffesp.so -o $DIR/libffesp.so" 2>/dev/null
su -c "curl -sL $REPO/ffesp_injector -o $DIR/ffesp_injector" 2>/dev/null
su -c "chmod 755 $DIR/libffesp.so $DIR/ffesp_injector" 2>/dev/null
su -c "curl -s $SERVER/load -o $DIR/localConfig.json" 2>/dev/null

[ -s "$DIR/libffesp.so" ] || { echo -e "${R}✗ Module download failed${N}"; exit 1; }
echo -e "${G}✓ Module ready${N}\n"

# LAUNCH + INJECT
echo -e "${C}▸ Launching FF MAX...${N}"
su -c "am force-stop $PKG" 2>/dev/null
sleep 1
su -c "monkey -p $PKG -c android.intent.category.LAUNCHER 1" >/dev/null 2>&1
sleep 15

PID=$(su -c "pidof $PKG" 2>/dev/null | tr -d '\n')
[ -z "$PID" ] && echo -e "${R}✗ FF MAX launch failed${N}" && exit 1
echo -e "${G}✓ PID: $PID${N}"

echo -e "${C}▸ Injecting...${N}"
RES=$(su -c "$DIR/ffesp_injector $PID $DIR/libffesp.so" 2>&1)
if echo "$RES" | grep -qi "injected"; then
    echo -e "${G}${BOLD}"
    echo "  ╔════════════════════════════════════╗"
    echo "  ║  ✓ ESP ACTIVE                      ║"
    echo "  ║  ✓ KANHA OFC LOGO ON SCREEN        ║"
    echo "  ║  ✓ TAP LOGO TO OPEN MENU           ║"
    echo "  ╚════════════════════════════════════╝"
    echo -e "${N}"
else
    echo -e "${R}✗ Inject failed${N}"
    echo -e "${D}$RES${N}"
    exit 1
fi
