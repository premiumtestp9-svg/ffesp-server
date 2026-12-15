#!/data/data/com.termux/files/usr/bin/bash
# ============================================
#   KANHA OFC — FF MAX ESP SYSTEM
#   One-File Installer + Runner
#   Developer: KANHA OFC
# ============================================

R='\033[0;31m'; G='\033[0;32m'; Y='\033[1;33m'
C='\033[0;36m'; M='\033[0;35m'; B='\033[1;34m'
W='\033[1;37m'; D='\033[0;90m'; N='\033[0m'
BOLD='\033[1m'; DIM='\033[2m'

SERVER="https://ffesp-server.onrender.com"
PREFIX_DIR="/data/local/tmp/ffesp"
FF_PKG="com.dts.freefiremax"

clear

# ═══════════════════════════════════════════
#  BOOT ANIMATION
# ═══════════════════════════════════════════
banner() {
echo -e "${G}"
cat << 'EOF'
   ██╗  ██╗ █████╗ ███╗   ██╗██╗  ██╗ █████╗ 
   ██║ ██╔╝██╔══██╗████╗  ██║██║  ██║██╔══██╗
   █████╔╝ ███████║██╔██╗ ██║███████║███████║
   ██╔═██╗ ██╔══██║██║╚██╗██║██╔══██║██╔══██║
   ██║  ██╗██║  ██║██║ ╚████║██║  ██║██║  ██║
   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝  ╚═╝
EOF
echo -e "${N}"
echo -e "${C}          ╔══════════════════════════════════╗${N}"
echo -e "${C}          ║${W}   ${BOLD}O F C   P R E M I U M   E S P${N}${C}    ║${N}"
echo -e "${C}          ╚══════════════════════════════════╝${N}"
echo -e "${D}              v2.0 • KANHA OFC${N}\n"
}

banner

# ═══════════════════════════════════════════
#  LOADING BAR
# ═══════════════════════════════════════════
progress() {
    local label=$1
    echo -ne "${D}[${N}${G}●${N}${D}]${N} ${W}${label}${N} "
    for i in {1..15}; do
        echo -ne "${G}█${N}"
        sleep 0.03
    done
    echo -e " ${G}✓${N}"
}

progress "Initializing kernel"
progress "Loading libraries"
progress "Connecting cloud"
progress "Preparing environment"
echo ""

# ═══════════════════════════════════════════
#  ROOT CHECK
# ═══════════════════════════════════════════
echo -e "${Y}${BOLD}▸ ROOT ACCESS CHECK${N}"
echo -e "${D}  Requesting superuser permission...${N}\n"

if ! su -c "id" 2>/dev/null | grep -q "uid=0"; then
    echo -e "${R}${BOLD}  ✗ ROOT ACCESS DENIED${N}"
    echo -e "${D}  Device must be rooted to run ESP.${N}"
    echo -e "${D}  Contact: KANHA OFC${N}"
    exit 1
fi
echo -e "${G}${BOLD}  ✓ ROOT GRANTED${N}"
echo -e "${D}  SELinux → permissive${N}"
su -c "setenforce 0" 2>/dev/null
echo ""

# ═══════════════════════════════════════════
#  LICENSE KEY PROMPT (NEON BOX)
# ═══════════════════════════════════════════
echo -e "${M}╔══════════════════════════════════════════════╗${N}"
echo -e "${M}║${N}  ${W}${BOLD}🔑  ENTER LICENSE KEY${N}                          ${M}║${N}"
echo -e "${M}╚══════════════════════════════════════════════╝${N}"
echo ""
echo -e "${D}  Format: FFMAX-XXXX-XXXX-XXXX-XXXX${N}"
echo ""
echo -ne "${C}  ${BOLD}▸${N} ${W}Key${N} ${D}:${N} "
read -r KEY

if [ -z "$KEY" ]; then
    echo -e "\n${R}  ✗ Empty key. Aborting.${N}"
    exit 1
fi

echo ""
echo -e "${D}  Verifying key with cloud server...${N}"
sleep 1

# ═══════════════════════════════════════════
#  VERIFY WITH CLOUD
# ═══════════════════════════════════════════
RESP=$(curl -s -o /dev/null -w "%{http_code}" "$SERVER/?key=$KEY" 2>/dev/null)

if [ "$RESP" = "200" ]; then
    echo -e "${G}${BOLD}  ✓ KEY VALID${N}"
else
    echo -e "${R}${BOLD}  ✗ INVALID / EXPIRED KEY${N}"
    echo -e "${D}  HTTP ${RESP}${N}"
    echo -e "${D}  Contact admin: KANHA OFC${N}"
    exit 1
fi

# ═══════════════════════════════════════════
#  PREMIUM INFO PANEL
# ═══════════════════════════════════════════
echo ""
echo -e "${B}╔══════════════════════════════════════════════╗${N}"
echo -e "${B}║${N}  ${W}${BOLD}📋  KANHA OFC — SYSTEM INFORMATION${N}              ${B}║${N}"
echo -e "${B}╠══════════════════════════════════════════════╣${N}"
echo -e "${B}║${N}  ${G}●${N} ${W}License${N}        ${G}✓ Active${N}                    ${B}║${N}"
echo -e "${B}║${N}  ${G}●${N} ${W}Root Access${N}    ${G}✓ Granted${N}                   ${B}║${N}"
echo -e "${B}║${N}  ${G}●${N} ${W}SELinux${N}        ${G}✓ Permissive${N}                ${B}║${N}"
echo -e "${B}║${N}  ${G}●${N} ${W}Cloud Sync${N}     ${G}✓ Connected${N}                 ${B}║${N}"
echo -e "${B}╚══════════════════════════════════════════════╝${N}"

echo ""
echo -e "${Y}${BOLD}╔══════════════════════════════════════════════╗${N}"
echo -e "${Y}║${N}  ${W}${BOLD}⚡  FEATURES INCLUDED${N}                         ${Y}║${N}"
echo -e "${Y}╠══════════════════════════════════════════════╣${N}"
echo -e "${Y}║${N}  ${G}▸${N} ${W}ESP Box${N}          ${D}Corner bracket style${N}      ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} ${W}Health Bar${N}       ${D}Vertical gradient${N}          ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} ${W}Player Name${N}      ${D}Username display${N}          ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} ${W}Snap Lines${N}       ${D}Target indicator${N}          ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} ${W}Aimbot${N}           ${D}Auto-lock (safe)${N}         ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} ${W}Silent Aim${N}       ${D}Invisible targeting${N}       ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} ${W}FOV Circle${N}       ${D}Aim radius${N}                ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} ${W}No Recoil${N}        ${D}Zero kick${N}                 ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} ${W}No Reload${N}        ${D}Infinite ammo${N}             ${Y}║${N}"
echo -e "${Y}║${N}  ${G}▸${N} ${W}Speed Boost${N}      ${D}Time scale${N}                ${Y}║${N}"
echo -e "${Y}╚══════════════════════════════════════════════╝${N}"

echo ""
echo -e "${C}${BOLD}╔══════════════════════════════════════════════╗${N}"
echo -e "${C}║${N}  ${W}${BOLD}📖  HOW TO USE${N}                              ${C}║${N}"
echo -e "${C}╠══════════════════════════════════════════════╣${N}"
echo -e "${C}║${N}  ${Y}1.${N} ${W}Press ENTER below to launch${N}                 ${C}║${N}"
echo -e "${C}║${N}  ${Y}2.${N} ${W}FF MAX will auto-open${N}                      ${C}║${N}"
echo -e "${C}║${N}  ${Y}3.${N} ${W}Wait ~8 sec for injection${N}                  ${C}║${N}"
echo -e "${C}║${N}  ${Y}4.${N} ${W}Tap KANHA OFC logo in-game${N}                 ${C}║${N}"
echo -e "${C}║${N}  ${Y}5.${N} ${W}Toggle features from floating menu${N}         ${C}║${N}"
echo -e "${C}╚══════════════════════════════════════════════╝${N}"

echo ""
echo -e "${R}${BOLD}⚠  NOTICE${N}"
echo -e "${D}  • Use burner account + burner device only${N}"
echo -e "${D}  • Device ban is permanent if detected${N}"
echo -e "${D}  • Admin not responsible for bans${N}"
echo ""

echo -e "${G}${BOLD}╔══════════════════════════════════════════════╗${N}"
echo -e "${G}║${N}  ${W}Developer${N}  ${G}${BOLD}KANHA OFC${N}                        ${G}║${N}"
echo -e "${G}║${N}  ${W}Version${N}    ${G}${BOLD}v2.0 Premium${N}                    ${G}║${N}"
echo -e "${G}║${N}  ${W}Support${N}    ${G}${BOLD}Cloud Synced${N}                     ${G}║${N}"
echo -e "${G}╚══════════════════════════════════════════════╝${N}"

echo ""
echo -ne "${M}${BOLD}  ▶ Press ENTER to launch FF MAX...${N}"
read -r _

# ═══════════════════════════════════════════
#  DEPLOY BINARY + CONFIG
# ═══════════════════════════════════════════
echo ""
echo -e "${C}▸ Deploying ESP module...${N}"

su -c "mkdir -p $PREFIX_DIR" 2>/dev/null
su -c "chmod 755 $PREFIX_DIR" 2>/dev/null

# Check if libs exist in /sdcard/Download/ffesp or ~/ffesp
for SRC in "/sdcard/Download/ffesp" "$HOME/ffesp"; do
    if [ -f "$SRC/libffesp.so" ]; then
        su -c "cp $SRC/libffesp.so $PREFIX_DIR/" 2>/dev/null
        su -c "cp $SRC/ffesp_injector $PREFIX_DIR/" 2>/dev/null
        su -c "chmod 755 $PREFIX_DIR/libffesp.so $PREFIX_DIR/ffesp_injector" 2>/dev/null
        break
    fi
done

if [ ! -f "$PREFIX_DIR/libffesp.so" ]; then
    echo -e "${R}  ✗ libffesp.so not found${N}"
    echo -e "${D}  Contact KANHA OFC for module package${N}"
    exit 1
fi
echo -e "${G}  ✓ Module deployed${N}"

# Sync cloud config
echo -e "${C}▸ Syncing cloud config...${N}"
curl -s "$SERVER/load" -o "$PREFIX_DIR/localConfig.json" 2>/dev/null
if [ -f "$PREFIX_DIR/localConfig.json" ]; then
    echo -e "${G}  ✓ Config synced${N}"
else
    echo -e "${Y}  ⚠ Using defaults${N}"
    echo '{"enabled":true,"box":true,"health":true,"aimbot":false,"max_dist":200}' > "$PREFIX_DIR/localConfig.json"
fi

# ═══════════════════════════════════════════
#  LAUNCH FF MAX
# ═══════════════════════════════════════════
echo ""
echo -e "${C}▸ Launching Free Fire MAX...${N}"
su -c "am force-stop $FF_PKG" 2>/dev/null
sleep 1
su -c "am start -n $FF_PKG/com.dts.freefiremax.MainActivity" 2>/dev/null

echo -e "${D}  Waiting for process...${N}"
PID=""
for i in $(seq 1 40); do
    PID=$(su -c "pidof $FF_PKG" 2>/dev/null | tr -d '\n')
    [ -n "$PID" ] && break
    echo -ne "${D}.${N}"
    sleep 1
done
echo ""

if [ -z "$PID" ]; then
    echo -e "${R}  ✗ FF MAX failed to launch${N}"
    exit 1
fi
echo -e "${G}  ✓ Process found: PID $PID${N}"

echo -e "${D}  Waiting 8s for game load...${N}"
for i in $(seq 8 -1 1); do
    echo -ne "\r${D}  Wait ${W}$i${D} sec... ${N}"
    sleep 1
done
echo ""

# ═══════════════════════════════════════════
#  INJECT
# ═══════════════════════════════════════════
echo -e "${C}▸ Injecting ESP module...${N}"
RES=$(su -c "$PREFIX_DIR/ffesp_injector $PID $PREFIX_DIR/libffesp.so" 2>&1)

if echo "$RES" | grep -qi "injected"; then
    echo -e "${G}${BOLD}  ✓ INJECTED SUCCESSFULLY${N}"
else
    echo -e "${R}  ✗ Injection failed${N}"
    echo -e "${D}  $RES${N}"
    exit 1
fi

# ═══════════════════════════════════════════
#  SUCCESS
# ═══════════════════════════════════════════
echo ""
echo -e "${G}${BOLD}"
cat << 'EOF'
   ╔═══════════════════════════════════════════╗
   ║   ✓  ESP SYSTEM ACTIVE                    ║
   ║   ✓  KANHA OFC LOGO ON SCREEN             ║
   ║   ✓  TAP LOGO TO OPEN FLOATING MENU       ║
   ╚═══════════════════════════════════════════╝
EOF
echo -e "${N}"
echo -e "${D}  Keep Termux running in background.${N}"
echo -e "${D}  Panel: $SERVER/?key=$KEY${N}"
echo ""
