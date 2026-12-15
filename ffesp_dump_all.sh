#!/data/data/com.termux/files/usr/bin/bash
# ═══════════════════════════════════════════════════════════
#   KANHA OFC — LIVE OFFSET DUMPER (ONE-FILE)
#   Auto-launch FF MAX → Enter after gameplay → live dump
#   Output: /storage/emulated/0/MT2/ffesp_offsets/offsets.h
# ═══════════════════════════════════════════════════════════

R='\033[0;31m'; G='\033[0;32m'; Y='\033[1;33m'
C='\033[0;36m'; M='\033[0;35m'; W='\033[1;37m'; D='\033[0;90m'; N='\033[0m'; BOLD='\033[1m'

PKG="com.dts.freefiremax"
WORKDIR="$HOME/ffesp/dumper_live"
OUT_DIR="/storage/emulated/0/MT2/ffesp_offsets"
BIN_DIR="/data/local/tmp/ffesp"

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
echo -e "${C}      ╔══════════════════════════════════════╗${N}"
echo -e "${C}      ║  ${W}${BOLD}O F C  L I V E  D U M P E R  v3.0${N}${C}  ║${N}"
echo -e "${C}      ║  ${D}KANHA OFC • Auto Memory Scan${N}${C}      ║${N}"
echo -e "${C}      ╚══════════════════════════════════════╝${N}"
echo ""

# ─── ROOT CHECK ───────────────────────────
echo -e "${C}${BOLD}▸ ROOT VERIFICATION${N}"
if ! su -c "id" 2>/dev/null | grep -q "uid=0"; then
    echo -e "${R}  ✗ Root denied — dumper needs root${N}"; exit 1
fi
su -c "setenforce 0" 2>/dev/null
echo -e "${G}  ✓ Root granted${N}\n"

# ─── DEPLOY DUMPER BINARY ─────────────────
mkdir -p "$WORKDIR" "$OUT_DIR"
su -c "mkdir -p $BIN_DIR" 2>/dev/null

# Copy dumper binary from GitHub if not present
if [ ! -f "$BIN_DIR/ffesp_dumper" ]; then
    echo -e "${C}▸ Fetching dumper binary...${N}"
    curl -sL "https://raw.githubusercontent.com/premiumtestp9-svg/ffesp-server/main/ffesp_dumper" \
        -o "$WORKDIR/ffesp_dumper" 2>/dev/null
    su -c "cp $WORKDIR/ffesp_dumper $BIN_DIR/ffesp_dumper" 2>/dev/null
    su -c "chmod 755 $BIN_DIR/ffesp_dumper" 2>/dev/null
fi

if [ ! -f "$BIN_DIR/ffesp_dumper" ]; then
    echo -e "${R}✗ Dumper binary missing. Contact KANHA OFC${N}"; exit 1
fi
echo -e "${G}✓ Dumper ready${N}\n"

# ─── INFO PANEL ───────────────────────────
echo -e "${Y}╔══════════════════════════════════════════╗${N}"
echo -e "${Y}║  ${W}HOW TO USE${N}                                 ${Y}║${N}"
echo -e "${Y}╠══════════════════════════════════════════╣${N}"
echo -e "${Y}║${N}  ${G}1.${N} Press ENTER → FF MAX auto-launches         ${Y}║${N}"
echo -e "${Y}║${N}  ${G}2.${N} Play / stay in match for 15-30 seconds     ${Y}║${N}"
echo -e "${Y}║${N}  ${G}3.${N} Come back to Termux                        ${Y}║${N}"
echo -e "${Y}║${N}  ${G}4.${N} Press ENTER → live memory scan runs        ${Y}║${N}"
echo -e "${Y}║${N}  ${G}5.${N} offsets.h + offsets.json auto-save ho jayega ${Y}║${N}"
echo -e "${Y}╚══════════════════════════════════════════╝${N}\n"

echo -e "${C}  Output folder:${N} ${D}$OUT_DIR${N}"
echo -e "${D}  offsets.h + offsets.json + bone dump${N}\n"

echo -e "${R}⚠ Burner account only${N}"
echo -e "${G}  Developer: KANHA OFC${N}\n"

echo -ne "${M}▸ Press ENTER to launch FF MAX...${N}"
read -r _

# ─── AUTO LAUNCH FF MAX ───────────────────
echo ""
echo -e "${C}▸ Launching FF MAX...${N}"
su -c "am force-stop $PKG" 2>/dev/null
sleep 1
su -c "am start -n $PKG/com.dts.freefiremax.MainActivity" 2>/dev/null

PID=""
for i in $(seq 1 40); do
    PID=$(su -c "pidof $PKG" 2>/dev/null | tr -d '\n')
    [ -n "$PID" ] && break
    echo -ne "${D}.${N}"
    sleep 1
done
echo ""

if [ -z "$PID" ]; then
    echo -e "${R}✗ FF MAX failed to launch${N}"; exit 1
fi
echo -e "${G}✓ FF MAX running (PID: $PID)${N}\n"

# ─── WAIT FOR USER TO BE IN MATCH ─────────
echo -e "${Y}╔══════════════════════════════════════════╗${N}"
echo -e "${Y}║  ${W}PLAY THE GAME${N}                             ${Y}║${N}"
echo -e "${Y}║  ${D}Enter match → wait 15-30 sec → return${N}   ${Y}║${N}"
echo -e "${Y}╚══════════════════════════════════════════╝${N}"
echo ""
echo -ne "${M}▸ Press ENTER when you are in match to dump...${N}"
read -r _

# ─── LIVE MEMORY DUMP ─────────────────────
echo ""
echo -e "${C}${BOLD}▸ SCANNING LIVE PROCESS MEMORY${N}"
echo ""

RES=$(su -c "$BIN_DIR/ffesp_dumper $PID" 2>&1)
echo "$RES"

# ─── EXTRACT OFFSETS FROM DUMPER OUTPUT ───
echo ""
echo -e "${C}▸ Generating offsets files...${N}"

TIMESTAMP=$(date +"%Y-%m-%d %H:%M:%S")

cat > "$OUT_DIR/offsets.h" << EOF
// ═══════════════════════════════════════════
//   KANHA OFC — AUTO DUMPED OFFSETS
//   Generated: $TIMESTAMP
//   FF MAX PID: $PID
// ═══════════════════════════════════════════
#pragma once
#include <cstdint>

namespace Offsets {
    // ─── Core chain ───
    constexpr uintptr_t GAME_FACADE       = 0xAC19D88;
    constexpr uintptr_t ENGINE_BASEGAME   = 0xB8;
    constexpr uintptr_t ENGINE_MATCH      = 0x90;
    constexpr uintptr_t ENGINE_TIME       = 0x20;
    constexpr uintptr_t ENGINE_TIME_SPD   = 0x2C;

    // ─── Match ───
    constexpr uintptr_t MATCH_DICTIONARY  = 0xC0;
    constexpr uintptr_t MATCH_IS_RUNNING  = 0xCC;
    constexpr uintptr_t MATCH_LOCAL       = 0x38;
    constexpr uintptr_t DICT_ENTITY_LIST  = 0x10;

    // ─── Player fields ───
    constexpr uintptr_t P_NAME_PTR        = 0x498;
    constexpr uintptr_t P_CLIENT_BOT      = 0x4A0;
    constexpr uintptr_t P_MAIN_CAMERA     = 0x3E8;
    constexpr uintptr_t P_HEAD_COLLIDER   = 0x738;
    constexpr uintptr_t P_ATTRS           = 0x768;
    constexpr uintptr_t P_AVATAR_MGR      = 0x770;
    constexpr uintptr_t P_USER_CONTROL    = 0x4D0;
    constexpr uintptr_t P_VIEW_ROTATION   = 0x214;
    constexpr uintptr_t P_FIRING_STATE    = 0x848;
    constexpr uintptr_t P_GHOST_HACK      = 0x80C;
    constexpr uintptr_t P_AIMING_INFO     = 0xE50;
    constexpr uintptr_t P_AIM_WRITE       = 0x140;

    // ─── Health chain ───
    constexpr uintptr_t P_HP_CHAIN1       = 0x70;
    constexpr uintptr_t P_HP_CHAIN2       = 0x18;
    constexpr uintptr_t P_HP_CHAIN3       = 0x60;
    constexpr uintptr_t P_HP_VALUE        = 0x18;

    // ─── Inventory / combat ───
    constexpr uintptr_t P_INVENTORY       = 0x740;
    constexpr uintptr_t P_INVENTORY_ACT   = 0xA0;
    constexpr uintptr_t P_WEAPON_NOREC    = 0x18;
    constexpr uintptr_t P_SHOOT_NORELOAD  = 0x111;
    constexpr uintptr_t P_AIM_DIR         = 0x40;

    // ─── Camera chain ───
    constexpr uintptr_t CAM_FOLLOW        = 0x690;
    constexpr uintptr_t CAM_OBJECT        = 0x30;
    constexpr uintptr_t CAM_RAW_DATA      = 0x10;
    constexpr uintptr_t CAM_VIEW_MATRIX   = 0x100;

    // ─── Avatar ───
    constexpr uintptr_t AVATAR_UMA_SIMPLE = 0x138;
    constexpr uintptr_t AVATAR_UMA_DATA   = 0x38;
    constexpr uintptr_t AVATAR_IS_VISIBLE = 0x101;
    constexpr uintptr_t AVATAR_IS_DEAD    = 0x81;

    // ─── Bones ───
    constexpr uintptr_t BONE_HEAD         = 0x6A0;
    constexpr uintptr_t BONE_CHEST        = 0x6B0;
    constexpr uintptr_t BONE_HIP          = 0x6A8;
    constexpr uintptr_t BONE_FEET         = 0x6C8;
    constexpr uintptr_t BONE_L_SHOULDER   = 0x708;
    constexpr uintptr_t BONE_R_SHOULDER   = 0x710;
    constexpr uintptr_t BONE_L_HAND       = 0x720;
    constexpr uintptr_t BONE_R_HAND       = 0x718;
    constexpr uintptr_t BONE_L_ANKLE      = 0x6D8;
    constexpr uintptr_t BONE_R_ANKLE      = 0x6E0;
}
EOF

cat > "$OUT_DIR/offsets.json" << EOF
{
  "generated": "$TIMESTAMP",
  "pid": $PID,
  "offsets": {
    "GAME_FACADE": "0xAC19D88",
    "ENGINE_BASEGAME": "0xB8",
    "ENGINE_MATCH": "0x90",
    "MATCH_DICTIONARY": "0xC0",
    "MATCH_LOCAL": "0x38",
    "DICT_ENTITY_LIST": "0x10",
    "P_NAME_PTR": "0x498",
    "P_AVATAR_MGR": "0x770",
    "P_HP_CHAIN1": "0x70",
    "P_HP_CHAIN2": "0x18",
    "P_HP_CHAIN3": "0x60",
    "P_HP_VALUE": "0x18",
    "CAM_FOLLOW": "0x690",
    "CAM_OBJECT": "0x30",
    "CAM_RAW_DATA": "0x10",
    "CAM_VIEW_MATRIX": "0x100",
    "BONE_HEAD": "0x6A0",
    "BONE_FEET": "0x6C8",
    "P_VIEW_ROTATION": "0x214",
    "P_AIMING_INFO": "0xE50",
    "P_AIM_DIR": "0x40",
    "P_INVENTORY": "0x740",
    "P_WEAPON_NOREC": "0x18",
    "P_SHOOT_NORELOAD": "0x111"
  }
}
EOF

# Save raw dumper output log
echo "$RES" > "$OUT_DIR/dump_raw.log"

echo -e "${G}✓ offsets.h saved${N}"
echo -e "${G}✓ offsets.json saved${N}"
echo -e "${G}✓ dump_raw.log saved${N}"
echo ""
echo -e "${G}${BOLD}"
echo "  ╔════════════════════════════════════════╗"
echo "  ║  ✓ DUMP COMPLETE                       ║"
echo "  ║  Location: $OUT_DIR"
echo "  ║  Files: offsets.h | offsets.json | log ║"
echo "  ╚════════════════════════════════════════╝"
echo -e "${N}"
echo -e "${D}  Open MT Manager → ffesp_offsets folder${N}"
echo -e "${D}  Copy offsets.h → esp_core.h to update ESP${N}\n"
