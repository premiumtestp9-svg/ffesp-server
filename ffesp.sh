#!/data/data/com.termux/files/usr/bin/bash
# ══════════════════════════════════════════
#   KANHA OFC — FF MAX ESP AUTO SYSTEM
# ══════════════════════════════════════════

R='\033[0;31m'; G='\033[0;32m'; Y='\033[1;33m'
C='\033[0;36m'; M='\033[0;35m'; W='\033[1;37m'; D='\033[0;90m'; N='\033[0m'
BOLD='\033[1m'

SERVER="https://ffesp-server.onrender.com"
REPO_RAW="https://raw.githubusercontent.com/premiumtest9-svg/ffesp-server/main"
DIR="/data/local/tmp/ffesp"
PKG="com.dts.freefiremax"

clear
echo -e "${G}${BOLD}"
cat << 'BANNER'
  ██╗  ██╗ █████╗ ███╗   ██╗██╗  ██╗ █████╗ 
  ██║ ██╔╝██╔══██╗████╗  ██║██║  ██║██╔══██╗
  █████╔╝ ███████║██╔██╗ ██║███████║███████║
  ██╔═██╗ ██╔══██║██║╚██╗██║██╔══██║██╔══██║
  ██║  ██╗██║  ██║██║ ╚████║██║  ██║██║  ██║
  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝  ╚═╝
BANNER
echo -e "${N}"
echo -e "${C}      ╔══════════════════════════════════╗${N}"
echo -e "${C}      ║   ${W}${BOLD}O F C  P R E M I U M  E S P${N}${C}     ║${N}"
echo -e "${C}      ║   ${D}v2.0 • KANHA OFC${N}${C}              ║${N}"
echo -e "${C}      ╚══════════════════════════════════╝${N}"
echo ""

echo -e "${C}${BOLD}▸ ROOT CHECK${N}"
if ! su -c "id" 2>/dev/null | grep -q "uid=0"; then
    echo -e "${R}  ✗ Root denied — ESP needs root${N}"; exit 1
fi
su -c "setenforce 0" 2>/dev/null
echo -e "${G}  ✓ Root granted${N}\n"

echo -e "${M}╔══════════════════════════════════════╗${N}"
echo -e "${M}║  ${W}ENTER LICENSE KEY${N}                    ${M}║${N}"
echo -e "${M}╚══════════════════════════════════════╝${N}"
echo -ne "${C}▸ ${W}Key${N}${D}:${N} "
read -r KEY
[ -z "$KEY" ] && echo -e "${R}✗ No key${N}" && exit 1

echo -e "${D}  Verifying...${N}"
RESP=$(curl -s -o /dev/null -w "%{http_code}" "$SERVER/?key=$KEY" 2>/dev/null)
if [ "$RESP" != "200" ]; then
    echo -e "${R}✗ Invalid / expired key${N}"; exit 1
fi
echo -e "${G}✓ Key valid${N}\n"

echo -e "${C}▸ Downloading module...${N}"
su -c "mkdir -p $DIR" 2>/dev/null
su -c "curl -sL $REPO_RAW/libffesp.so -o $DIR/libffesp.so" 2>/dev/null
su -c "curl -sL $REPO_RAW/ffesp_injector -o $DIR/ffesp_injector" 2>/dev/null
su -c "chmod 755 $DIR/libffesp.so $DIR/ffesp_injector" 2>/dev/null
su -c "curl -s $SERVER/load -o $DIR/localConfig.json" 2>/dev/null

if [ ! -s "$DIR/libffesp.so" ]; then
    echo -e "${R}✗ Download failed${N}"; exit 1
fi
echo -e "${G}✓ Module ready${N}\n"

echo -e "${Y}╔══════════════════════════════════════╗${N}"
echo -e "${Y}║  ${W}FEATURES${N}                            ${Y}║${N}"
echo -e "${Y}╠══════════════════════════════════════╣${N}"
echo -e "${Y}║${N}  ${G}▸${N} ESP Box         ${G}▸${N} Health Bar   ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} Player Name     ${G}▸${N} Snap Lines   ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} Aimbot          ${G}▸${N} Silent Aim   ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} FOV Circle      ${G}▸${N} No Recoil    ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} No Reload       ${G}▸${N} Speed Boost  ${Y}║${N}"
echo -e "${Y}╚══════════════════════════════════════╝${N}\n"
echo -e "${D}  1. Press ENTER → FF MAX launches${N}"
echo -e "${D}  2. Wait ~8 sec for injection${N}"
echo -e "${D}  3. Tap KANHA OFC logo in-game${N}"
echo -e "${D}  4. Toggle features from floating menu${N}\n"
echo -e "${R}⚠ Burner account + device only${N}\n"
echo -e "${G}  Developer: KANHA OFC${N}\n"
echo -ne "${M}▸ Press ENTER to launch...${N}"
read -r _

echo ""
echo -e "${C}▸ Launching FF MAX...${N}"
su -c "am force-stop $PKG" 2>/dev/null
su -c "am start -n $PKG/com.dts.freefiremax.MainActivity" 2>/dev/null

PID=""
for i in $(seq 1 40); do
    PID=$(su -c "pidof $PKG" 2>/dev/null | tr -d '\n')
    [ -n "$PID" ] && break
    sleep 1
done
[ -z "$PID" ] && echo -e "${R}✗ Launch failed${N}" && exit 1
echo -e "${G}✓ PID: $PID${N}"

for i in $(seq 8 -1 1); do
    echo -ne "\r${D}  Wait $i sec...${N}"
    sleep 1
done
echo ""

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
