#!/usr/bin/env bash
# =============================================================================
# xg_boot.sh — XG-040G-MD (Airoha EN7581) RAM-only boot automation
# Canonical server location: /home/free/xg-040g-md/bin/xg_boot.sh
#
# Proven mechanism reuse (Boot #67, board67_pagefix_20261208):
#   - relay/console inside LXD container xgser: /dev/ttyUSB0 (9600 8N1 relay),
#     /dev/ttyACM1 (115200 console)
#   - boot driver: /home/free/real/wp11/wp12y_boot49.pl (copied from bin/)
#   - relay frames: C0 01 read-only query; D0 01 power-off; D0 00 power-on
#   - U-Boot prompt "AN758X>", PHY10 workaround, transient setenv (never saveenv),
#     tftpboot 0x87000000 xg-md/<fit>, bootm
# RAM-only: no saveenv, no flash/NAND/UBI writes; bootargs are transient.
# =============================================================================
set -u

PROJ=/home/free/xg-040g-md
BIN=$PROJ/bin
LOGDIR=$PROJ/logs/board
LOCK=$PROJ/fwdfast_rea/work/cli_test_726/.lock
LEDGER=$PROJ/fwdfast_rea/git/opros_build/docs/board/BOARD_BOOT_LEDGER.md
TFTPROOT=/srv/tftp
FITDIR=xg-md
BOARD=192.168.50.136
CONTAINER=xgser
RUNROOT=/home/free/real/wp11
DRIVER_SRC=$BIN/wp12y_boot49.pl
IDENT_SRC=$BIN/xg_relay_ident.pl
DRIVER=$RUNROOT/wp12y_boot49.pl
IDENT=$RUNROOT/xg_relay_ident.pl
DBGSH=$BIN/xg_dbgsh.py
BOOTARGS=$BIN/bootargs_boot67.txt
BOOTARGS_SHA=ae88032f24a6dfa190a6398c8aca7877bc49f74d9bdfbc313b5260c1a8d54392
BOOTARGS_LINE_SHA=d6a2c608b1ec289e1f5ceca4b33ae4f08fd93993daf97a4bf854df61da3065ff
DEFAULT_FIT=xg-md-boot67-w14a.itb
DEFAULT_FIT_SHA=5e40a32cd3ec82ec3dfbbc325b76daf4043450f0eeb204d275074f13b00c946f
FIT_MANIFEST=$BIN/fit_sha256.txt
LOADADDR=0x87000000
POWER_OFF_HOLD=32
PROMPT_TIMEOUT=90
TFTP_TIMEOUT=600
POST_DRAIN=240
DRAIN_CR=0
HEALTH_CONFIRM=90

say()  { printf '[%s] %s\n' "$(date '+%H:%M:%S')" "$*"; }
err()  { printf '[%s] ERROR: %s\n' "$(date '+%H:%M:%S')" "$*" >&2; }

usage() {
cat <<'USAGE'
用法:
  xg_boot.sh status
      只读状态: 单飞锁窥探 / relay C0 01 / 串口窥探 / ping 192.168.50.136 /
      TCP 22+8291。不做任何电源操作。

  xg_boot.sh boot [--fit NAME] [--purpose TEXT] [--timeout SEC]
      完整 RAM-only 启动: 取单飞锁 -> 行为级身份验证 -> 断电 32 s -> 上电 ->
      驱动 U-Boot (AN758X>, PHY10 回读门, 瞬态 setenv, 永不 saveenv) ->
      tftpboot + bootm -> 等待启动标记 -> 健康取证 -> 自动追加板账。
      --fit NAME     默认 xg-md-boot67-w14a.itb; NAME 必须存在于
                     /srv/tftp/xg-md/ 且已登记于 bin/fit_sha256.txt (#52-#67
                     保留回滚链)。
      --purpose TEXT 板账用途文字 (默认: 用户请求设备启动).
      --timeout SEC  启动标记等待秒数 (默认 90; 从驱动结束起计).

  xg_boot.sh --help | -h
      本帮助.

退出码:
  0 PASS | 1 status: 板卡不可达 | 2 用法 | 3 status: relay/console 异常
  4 U-Boot 提示符失败 | 5 TFTP 失败 | 6 启动标记超时 | 7 健康检查失败
  8 单飞锁被占 | 9 relay 身份验证失败 | 10 FIT 校验失败 | 11 bootargs 校验失败
  12 辅助文件安装失败 | 130 被中断
USAGE
}

ping_ok() {
    # 3 probes, strict: must show 0% loss
    ping -c 3 -W 2 -q "$BOARD" 2>/dev/null | grep -q ' 0% packet loss'
}

tcp_open() {
    timeout 3 bash -c "echo > /dev/tcp/$BOARD/$1" 2>/dev/null
}

file_sha() { sha256sum "$1" | awk '{print $1}'; }

fit_lookup() {
    # manifest format: "<sha256>  <filename>"
    awk -v n="$1" '$2 == n { print $1; exit }' "$FIT_MANIFEST" 2>/dev/null
}

install_helpers() {
    install -m 0755 "$DRIVER_SRC" "$DRIVER" 2>/dev/null || return 1
    install -m 0755 "$IDENT_SRC" "$IDENT" 2>/dev/null || return 1
    return 0
}

relay_ident_run() {
    # prints helper output; non-zero if helper itself failed
    lxc exec "$CONTAINER" -- perl "$IDENT" 2>&1
}

# -----------------------------------------------------------------------------
# status (read-only)
# -----------------------------------------------------------------------------
do_status() {
    local rc=0
    echo "== XG-040G-MD boot status =="
    date '+%F %T %Z'

    if [ -e "$LOCK" ]; then
        if flock -n "$LOCK" true 2>/dev/null; then
            echo "lock    : FREE  ($LOCK)"
        else
            echo "lock    : BUSY  ($LOCK)"
        fi
    else
        echo "lock    : MISSING ($LOCK)"
    fi

    if [ -x "$IDENT" ] && [ -x "$DRIVER" ]; then :; else
        if install_helpers; then :; else
            echo "helpers : ERROR (install to $RUNROOT failed)"
            rc=3
        fi
    fi

    say "relay C0 01 / console sniff (read-only) ..."
    local id_out=""
    if id_out=$(relay_ident_run); then
        printf '%s\n' "$id_out"
        local hex=""
        hex=$(printf '%s\n' "$id_out" | awk -F'hex=' '/relay_C001_read2/{print $2}' | head -1)
        if printf '%s' "$hex" | grep -qE '^c[01][0-9a-f]{24}$'; then
            echo "relay   : OK (13 B frame, c0/c1 prefix)"
        else
            echo "relay   : UNEXPECTED (hex=$hex)"
            [ "$rc" -eq 0 ] && rc=3
        fi
    else
        echo "relay   : ERROR (helper failed)"
        printf '%s\n' "$id_out"
        [ "$rc" -eq 0 ] && rc=3
    fi

    if ping_ok; then
        echo "ping    : OK ($BOARD 3/3)"
    else
        echo "ping    : FAIL ($BOARD unreachable)"
        [ "$rc" -eq 0 ] && rc=1
    fi
    if tcp_open 8291; then echo "tcp8291 : OPEN"; else echo "tcp8291 : CLOSED"; [ "$rc" -eq 0 ] && rc=1; fi
    if tcp_open 22;  then echo "tcp22   : OPEN"; else echo "tcp22   : CLOSED"; fi

    echo "write-sect: PENDING-CREDENTIALS (no ROS_* credentials; CLI not attempted)"
    return "$rc"
}

# -----------------------------------------------------------------------------
# boot
# -----------------------------------------------------------------------------
do_boot() {
    local fit="$DEFAULT_FIT"
    local purpose="用户请求设备启动（xg_boot.sh boot）"
    local timeout="$HEALTH_CONFIRM"

    while [ $# -gt 0 ]; do
        case "$1" in
            --fit)     [ $# -ge 2 ] || { usage; exit 2; }; fit=$2; shift 2 ;;
            --fit=*)   fit=${1#--fit=}; shift ;;
            --purpose) [ $# -ge 2 ] || { usage; exit 2; }; purpose=$2; shift 2 ;;
            --purpose=*) purpose=${1#--purpose=}; shift ;;
            --timeout) [ $# -ge 2 ] || { usage; exit 2; }; timeout=$2; shift 2 ;;
            --timeout=*) timeout=${1#--timeout=}; shift ;;
            -h|--help) usage; exit 0 ;;
            *) err "未知参数: $1"; usage; exit 2 ;;
        esac
    done
    case "$timeout" in ''|*[!0-9]*) err "--timeout 必须是整数秒"; exit 2 ;; esac

    exec 9>>"$LOCK"
    if ! flock -n 9; then
        err "LOCK_BUSY: $LOCK 被另一执行器持有（R-06 单飞）"
        exit 8
    fi
    say "单飞锁已获取: $LOCK (fd 9)"

    mkdir -p "$LOGDIR" || { err "无法创建日志目录 $LOGDIR"; exit 12; }

    # --- auto boot number from ledger (append-only) ---
    local last
    last=$(grep -oE '^## Boot #[0-9]+' "$LEDGER" 2>/dev/null | grep -oE '[0-9]+' | sort -n | tail -1)
    if [ -z "$last" ]; then err "无法从板账解析 Boot 编号: $LEDGER"; exit 12; fi
    local bootnum=$((last + 1))
    local TAG="b${bootnum}"
    local slog="$RUNROOT/$TAG.log"
    local smark="$RUNROOT/$TAG.log.marker"
    local dlog="$LOGDIR/${TAG}-driver.log"

    # --- FIT validation (R-10: hash before boot) ---
    case "$fit" in
        */*|*..*|'') err "非法 --fit 名称: $fit"; exit 10 ;;
    esac
    local fitpath="$TFTPROOT/$FITDIR/$fit"
    if [ ! -f "$fitpath" ]; then err "FIT 不存在: $fitpath"; exit 10; fi
    local fitsha fitsize want
    fitsha=$(file_sha "$fitpath")
    fitsize=$(stat -c%s "$fitpath")
    want=$(fit_lookup "$fit")
    if [ -z "$want" ]; then
        err "FIT 未登记于 $FIT_MANIFEST（仅允许 #52-#67 保留回滚链）: $fit"
        exit 10
    fi
    if [ "$fitsha" != "$want" ]; then
        err "FIT 哈希不符: 期望 $want 实际 $fitsha ($fitpath)"; exit 10
    fi
    if [ "$fit" = "$DEFAULT_FIT" ] && [ "$fitsha" != "$DEFAULT_FIT_SHA" ]; then
        err "默认 FIT 哈希不符: $DEFAULT_FIT_SHA"; exit 10
    fi

    # --- bootargs validation (exact 959-byte line, file sha ae88032f) ---
    if [ ! -f "$BOOTARGS" ]; then err "缺 bootargs 文件: $BOOTARGS"; exit 11; fi
    local bashaf bashaline
    bashaf=$(file_sha "$BOOTARGS")
    bashaline=$(perl -ne 'chomp; print' "$BOOTARGS" | sha256sum | awk '{print $1}')
    if [ "$bashaf" != "$BOOTARGS_SHA" ]; then
        err "bootargs 文件哈希不符: 期望 $BOOTARGS_SHA 实际 $bashaf"; exit 11
    fi
    if [ "$bashaline" != "$BOOTARGS_LINE_SHA" ]; then
        err "bootargs 行哈希不符: 期望 $BOOTARGS_LINE_SHA 实际 $bashaline"; exit 11
    fi

    # --- install proven helpers into the container-visible bind mount ---
    if ! install_helpers; then err "辅助文件安装失败 ($RUNROOT)"; exit 12; fi
    if ! install -m 0644 "$BOOTARGS" "$RUNROOT/bootargs_$TAG.txt" 2>/dev/null; then
        err "bootargs 复制失败: $RUNROOT/bootargs_$TAG.txt"; exit 12
    fi
    local driver_sha ident_sha
    driver_sha=$(file_sha "$DRIVER_SRC")
    ident_sha=$(file_sha "$IDENT_SRC")

    say "计划 Boot #$bootnum: FIT=$fit sha256=$fitsha (${fitsize} B)"
    say "用途: $purpose"
    say "bootargs: $BOOTARGS (959 B 行, sha256=$BOOTARGS_LINE_SHA; 瞬态 setenv, 永不 saveenv)"
    say "driver: $DRIVER (sha256=$driver_sha); identity: $IDENT (sha256=$ident_sha)"
    say "当前网络: ping $(ping_ok && echo OK || echo FAIL), tcp8291 $(tcp_open 8291 && echo OPEN || echo CLOSED)"

    # --- behavior-level identity verification BEFORE any power action (R-06) ---
    say "行为级身份验证: relay C0 01 x2 + console sniff ..."
    local id_out=""
    if ! id_out=$(relay_ident_run); then
        printf '%s\n' "$id_out"
        err "relay/console 身份验证失败 (helper 异常)"; exit 9
    fi
    printf '%s\n' "$id_out"
    local n_ok=0 hex="" h
    while IFS= read -r h; do
        hex="${h#hex=}"
        if printf '%s' "$hex" | grep -qE '^c[01][0-9a-f]{24}$'; then n_ok=$((n_ok + 1)); fi
    done < <(printf '%s\n' "$id_out" | grep -oE 'hex=[0-9a-f]*')
    if [ "$n_ok" -lt 1 ]; then
        err "relay 身份验证失败: 未收到 13 B c0/c1 帧 (R-06; 不动电源)"; exit 9
    fi
    local relay_hex
    relay_hex=$(printf '%s\n' "$id_out" | sed -n 's/.*relay_C001_read2 .*hex=\([0-9a-f]*\).*/\1/p')
    [ -n "$relay_hex" ] || relay_hex=$(printf '%s\n' "$id_out" | sed -n 's/.*hex=\([0-9a-f]*\).*/\1/p' | tail -1)
    say "身份验证通过: relay=$(printf '%s' "$relay_hex" | cut -c1-4)…, console 通道已打开"

    # --- start the proven driver (detached inside a new session; lock fd closed in child) ---
    : > "$dlog"
    say "驱动启动: 断电 ${POWER_OFF_HOLD}s -> 上电 -> U-Boot -> TFTP -> bootm; drain ${POST_DRAIN}s"
    setsid nohup lxc exec "$CONTAINER" -- env \
        WP12I_LOG="$slog" \
        WP12I_MARK="$smark" \
        WP12I_ITB="$FITDIR/$fit" \
        WP12I_BOOTARGS="$RUNROOT/bootargs_$TAG.txt" \
        WP12I_LOADADDR="$LOADADDR" \
        WP12I_POWER_OFF="$POWER_OFF_HOLD" \
        WP12I_POST="$POST_DRAIN" \
        WP12I_DRAIN_CR="$DRAIN_CR" \
        WP12I_PROMPT_TIMEOUT="$PROMPT_TIMEOUT" \
        perl "$DRIVER" >> "$dlog" 2>&1 < /dev/null 9>&- &
    local dpid=$!
    say "driver pid=$dpid; 串口日志: $slog"

    # --- monitor with live progress ---
    local interrupted=0
    trap 'interrupted=1; say "收到中断信号: 等待驱动结束（锁保持到脚本退出）..."' INT TERM

    local t0 last_size=-1 last_print=0 last_ev="" elapsed size now ev
    t0=$(date +%s)
    local max_total=$((PROMPT_TIMEOUT + 120 + TFTP_TIMEOUT + POST_DRAIN + 120))
    declare -A seen_mark=()
    while kill -0 "$dpid" 2>/dev/null; do
        sleep 2
        now=$(date +%s); elapsed=$((now - t0))
        size=$(stat -c%s "$slog" 2>/dev/null || echo 0)
        if [ "$size" != "$last_size" ]; then
            if [ $((now - last_print)) -ge 8 ]; then
                say "serial: ${size} B (${elapsed}s)"; last_print=$now
            fi
            last_size=$size
        fi
        while IFS= read -r mk; do
            [ -n "$mk" ] || continue
            if [ -z "${seen_mark[$mk]:-}" ]; then
                seen_mark[$mk]=1
                say "串口标记: $mk"
            fi
        done < <(grep -aoE 'Starting kernel|Linux version 6\.18\.60|PON data path uses the en7581_fp provider|PON resources bound to eth5|pon-launch: done' "$slog" 2>/dev/null | sort -u)
        ev=$(tail -n 1 "$dlog" 2>/dev/null | sed -n 's/^EV //p')
        if [ -n "$ev" ] && [ "$ev" != "$last_ev" ]; then
            say "driver: ${ev:0:150}"; last_ev=$ev
        fi
        if [ "$elapsed" -gt "$max_total" ]; then
            err "总超时 (${max_total}s): 终止驱动（不做盲目重试）"
            kill "$dpid" 2>/dev/null || true
            break
        fi
    done
    wait "$dpid" 2>/dev/null
    local drc=$?
    local done_line
    done_line=$(grep -a '^DONE ' "$dlog" 2>/dev/null | tail -1)
    say "driver 结束: ${done_line:-无 DONE 行} (wait rc=$drc)"

    # --- evaluate driver events + serial evidence ---
    local ev_prompt ev_tftp ev_bytes
    ev_prompt=$(grep -ac 'EV prompt=1' "$dlog" 2>/dev/null || true)
    ev_tftp=$(grep -ac 'EV tftp_fit_ok' "$dlog" 2>/dev/null || true)
    ev_bytes=$(sed -n 's/.*EV tftp_bytes=\([0-9]*\).*/\1/p' "$dlog" 2>/dev/null | tail -1)

    local ser_size=0 has_kernel=0 has_start=0 crash_serial=0
    if [ -f "$slog" ]; then
        ser_size=$(stat -c%s "$slog")
        has_kernel=$(grep -ac 'Linux version 6\.18\.60' "$slog" 2>/dev/null || true)
        has_start=$(grep -ac 'Starting kernel' "$slog" 2>/dev/null || true)
        crash_serial=$(grep -acE 'Oops|BUG:|Kernel panic|Call trace' "$slog" 2>/dev/null || true)
    fi
    local result=PASS reason=""

    if [ "$ev_prompt" -lt 1 ] && [ "$has_start" -lt 1 ]; then
        result=FAIL; reason="未得到 U-Boot 提示符 AN758X>（driver rc=$drc）"
        finish_fail "$bootnum" "$TAG" "$fit" "$fitsha" "$fitsize" "$slog" "$smark" "$dlog" \
            "$result" "$reason" "$relay_hex" "$ev_prompt" "$ev_tftp" "$ev_bytes" \
            "$has_kernel" "$has_start" "$crash_serial" "" "" "" "" "" "" "" "" "" "" "" "$driver_sha" "$purpose" 4
        exit $?
    fi
    if [ "$ev_tftp" -lt 1 ] && [ "$has_start" -lt 1 ]; then
        result=FAIL; reason="TFTP 失败（driver rc=$drc）"
        finish_fail "$bootnum" "$TAG" "$fit" "$fitsha" "$fitsize" "$slog" "$smark" "$dlog" \
            "$result" "$reason" "$relay_hex" "$ev_prompt" "$ev_tftp" "$ev_bytes" \
            "$has_kernel" "$has_start" "$crash_serial" "" "" "" "" "" "" "" "" "" "" "" "$driver_sha" "$purpose" 5
        exit $?
    fi
    if [ -n "$ev_bytes" ] && [ "$ev_bytes" != "$fitsize" ]; then
        result=FAIL; reason="TFTP 字节数不符（$ev_bytes != $fitsize）"
        finish_fail "$bootnum" "$TAG" "$fit" "$fitsha" "$fitsize" "$slog" "$smark" "$dlog" \
            "$result" "$reason" "$relay_hex" "$ev_prompt" "$ev_tftp" "$ev_bytes" \
            "$has_kernel" "$has_start" "$crash_serial" "" "" "" "" "" "" "" "" "" "" "" "$driver_sha" "$purpose" 5
        exit $?
    fi

    if [ "$interrupted" -ne 0 ]; then
        result=INTERRUPTED; reason="监督进程被中断（驱动已结束；锁随退出释放）"
        finish_fail "$bootnum" "$TAG" "$fit" "$fitsha" "$fitsize" "$slog" "$smark" "$dlog" \
            "$result" "$reason" "$relay_hex" "$ev_prompt" "$ev_tftp" "$ev_bytes" \
            "$has_kernel" "$has_start" "$crash_serial" "" "" "" "" "" "" "" "" "" "" "" "$driver_sha" "$purpose" 130
        exit $?
    fi

    # --- wait for up-markers (serial PON markers + ping + TCP 8291) ---
    say "等待启动标记（PON 串口标记 + ping 3/3 + TCP 8291, 最多 ${timeout}s）..."
    local deadline up=0 m_ok p_ok t_ok last_note=0
    deadline=$(( $(date +%s) + timeout ))
    while [ "$(date +%s)" -lt "$deadline" ]; do
        m_ok=0
        grep -aq 'PON data path uses the en7581_fp provider' "$slog" 2>/dev/null \
            && grep -aq 'PON resources bound to eth5' "$slog" 2>/dev/null \
            && grep -aq 'pon-launch: done' "$slog" 2>/dev/null && m_ok=1
        p_ok=0; ping_ok && p_ok=1
        t_ok=0; tcp_open 8291 && t_ok=1
        if [ "$m_ok" -eq 1 ] && [ "$p_ok" -eq 1 ] && [ "$t_ok" -eq 1 ]; then up=1; break; fi
        if [ $(( $(date +%s) - last_note )) -ge 15 ]; then
            say "  ... PON=$m_ok ping=$p_ok 8291=$t_ok"
            last_note=$(date +%s)
        fi
        sleep 3
    done

    local prov_cnt bound_cnt pond_cnt omci_cnt prov_static dmesg_crash modcount
    local prov_has prov_id prov_pub prov_repub provlog version
    prov_cnt=0 bound_cnt=0 pond_cnt=0 omci_cnt=0 prov_static=0
    prov_cnt=$(grep -ac 'PON data path uses the en7581_fp provider' "$slog" 2>/dev/null || true)
    bound_cnt=$(grep -ac 'PON resources bound to eth5' "$slog" 2>/dev/null || true)
    pond_cnt=$(grep -ac 'airoha-pond started' "$slog" 2>/dev/null || true)
    omci_cnt=$(grep -ac 'OMCI agent started' "$slog" 2>/dev/null || true)
    prov_static=$(grep -ac 'static(pon-provider)' "$slog" 2>/dev/null || true)

    # --- supplementary read-only guest health via dbgsh (Linux shell, PON R5 read-only) ---
    modcount=""; dmesg_crash=""; prov_has=""; prov_id=""; prov_pub=""; prov_repub=""; version=""
    if tcp_open 2222 && [ -x "$DBGSH" ]; then
        local i
        for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
            modcount=$(python3 "$DBGSH" --timeout 10 'busybox cat /proc/modules | busybox wc -l' 2>/dev/null | tail -1 | tr -dc '0-9')
            [ -n "$modcount" ] && break
            sleep 5
        done
        if [ -n "$modcount" ]; then
            version=$(python3 "$DBGSH" --timeout 10 'busybox cat /proc/version' 2>/dev/null | tail -1)
            dmesg_crash=$(python3 "$DBGSH" --timeout 15 'busybox dmesg | busybox grep -cE "Oops|WARNING:|BUG:|kernel panic"' 2>/dev/null | tail -1 | tr -dc '0-9')
            provlog=$(python3 "$DBGSH" --timeout 15 'busybox cat /ros/ram/pon-provider.log 2>&1' 2>/dev/null || true)
            if [ -n "$provlog" ]; then
                printf '%s\n' "$provlog" > "$LOGDIR/${TAG}-pon-provider.log"
                prov_has=$(printf '%s\n' "$provlog" | grep -c 'hasHandler0=0x1' || true)
                prov_id=$(printf '%s\n' "$provlog" | grep -c 'publish: explicit id inserted' || true)
                prov_pub=$(printf '%s\n' "$provlog" | grep -c 'AMap object publish sent' || true)
                prov_repub=$(printf '%s\n' "$provlog" | grep -c 'republish on first getall' || true)
            fi
        fi
    fi

    # --- final verdict ---
    local p3=0 t8=0
    ping_ok && p3=1
    tcp_open 8291 && t8=1
    if [ "$up" -eq 0 ]; then
        result=FAIL; reason="启动标记等待超时 (${timeout}s): PON=$m_ok ping=$p3 tcp8291=$t8"
    elif [ "$crash_serial" -ne 0 ]; then
        result=FAIL; reason="串口 crash 行 $crash_serial（要求 0）"
    elif [ "$prov_cnt" -ne 1 ] || [ "$bound_cnt" -ne 1 ]; then
        result=FAIL; reason="PON 标记计数异常: provider=$prov_cnt bound=$bound_cnt（各要求 1）"
    elif [ -n "$dmesg_crash" ] && [ "$dmesg_crash" -ne 0 ]; then
        result=FAIL; reason="guest dmesg crash 行 $dmesg_crash（要求 0）"
    elif [ -n "$modcount" ] && [ "$modcount" -ne 26 ]; then
        result=FAIL; reason="guest 模块数 $modcount != 26（Boot #67 基线）"
    elif [ -n "$prov_has" ] && [ "$prov_has" -lt 1 ]; then
        result=FAIL; reason="provider 日志缺 hasHandler0=0x1"
    elif [ -n "$prov_id" ] && [ "$prov_id" -lt 1 ]; then
        result=FAIL; reason="provider 日志缺 'publish: explicit id inserted' (fix11)"
    fi

    if [ "$result" = PASS ]; then
        local health
        health="banner #149=$has_kernel; Starting kernel=$has_start; 串口 crash=$crash_serial; provider=$prov_cnt; bound=$bound_cnt; pond=$pond_cnt; OMCI=$omci_cnt; ping=3/3; tcp8291=OPEN"
        local guest
        guest="modules=${modcount:-未取}; dmesg_crash=${dmesg_crash:-未取}; provider.hasHandler0=${prov_has:-未取}; explicit_id=${prov_id:-未取}; publish=${prov_pub:-未取}; republish=${prov_repub:-未取}; version=${version:-未取}"
        say "健康检查 PASS: $health"
        say "guest: $guest"
        finish_ok "$bootnum" "$TAG" "$fit" "$fitsha" "$fitsize" "$slog" "$smark" "$dlog" \
            "$relay_hex" "$ev_prompt" "$ev_tftp" "$ev_bytes" "$has_kernel" "$has_start" \
            "$crash_serial" "$prov_cnt" "$bound_cnt" "$pond_cnt" "$omci_cnt" "$prov_static" \
            "$modcount" "$dmesg_crash" "$prov_has" "$prov_id" "$prov_pub" "$prov_repub" \
            "$driver_sha" "$purpose" "$health" "$guest" 0
        exit $?
    else
        say "健康检查 FAIL: $reason"
        finish_fail "$bootnum" "$TAG" "$fit" "$fitsha" "$fitsize" "$slog" "$smark" "$dlog" \
            "$result" "$reason" "$relay_hex" "$ev_prompt" "$ev_tftp" "$ev_bytes" \
            "$has_kernel" "$has_start" "$crash_serial" "$prov_cnt" "$bound_cnt" "$pond_cnt" \
            "$omci_cnt" "$prov_static" "$modcount" "$dmesg_crash" "$prov_has" "$prov_id" \
            "$prov_pub" "$prov_repub" "$driver_sha" "$purpose" 7
        exit $?
    fi
}

# Finalize: copy serial evidence, append ledger, print summary. $1=exit code.
finish_ok() {
    local bootnum=$1 tag=$2 fit=$3 fitsha=$4 fitsize=$5 slog=$6 smark=$7 dlog=$8
    local relay_hex=$9 ev_prompt=${10} ev_tftp=${11} ev_bytes=${12} has_kernel=${13} has_start=${14}
    local crash_serial=${15} prov_cnt=${16} bound_cnt=${17} pond_cnt=${18} omci_cnt=${19} prov_static=${20}
    local modcount=${21} dmesg_crash=${22} prov_has=${23} prov_id=${24} prov_pub=${25} prov_repub=${26}
    local driver_sha=${27} purpose=${28} health=${29} guest=${30}
    local rc=${31}

    local ts finalog logsha logsize msha
    ts=$(date +%Y%m%d_%H%M%S)
    finalog="$LOGDIR/boot${bootnum}_${ts}.log"
    cp -f "$slog" "$finalog" 2>/dev/null || finalog="$slog"
    logsha=$(file_sha "$finalog" 2>/dev/null || echo NA)
    logsize=$(stat -c%s "$finalog" 2>/dev/null || echo 0)
    msha=NA
    if [ -f "$smark" ]; then
        cp -f "$smark" "$finalog.marker" 2>/dev/null || true
        msha=$(file_sha "$smark")
    fi

    {
        printf '\n\n## Boot #%s — %s（kernel #149，%s）\n\n' "$bootnum" "$purpose" "$(date +%F)"
        printf -- '- **目的**：%s；RAM-only（S-6）；由 `/home/free/xg-040g-md/bin/xg_boot.sh boot` 自动执行并记账。\n' "$purpose"
        printf -- '- **镜像**：FIT `%s` sha256 `%s` / **%s B**；TFTP `/srv/tftp/%s/`（`tftp_bytes=%s`），装载 `%s`。\n' "$fit" "$fitsha" "$fitsize" "$FITDIR" "$ev_bytes" "$LOADADDR"
        printf -- '- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `%s`、行 sha `%s`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `%s`（13 B）；`D0 01` 断电 hold **%s s** → `D0 00`；U-Boot `AN758X>`；PHY10 回读门；串口 capture（`WP12I_DRAIN_CR=%s`，%s s）。\n' "$BOOTARGS_SHA" "$BOOTARGS_LINE_SHA" "$relay_hex" "$POWER_OFF_HOLD" "$DRAIN_CR" "$POST_DRAIN"
        printf -- '- **行 a 启动健康（PASS）**：banner #149（%s）、Starting kernel（%s）；串口 crash 行 **%s**；`PON data path uses the en7581_fp provider`=%s、`PON resources bound to eth5`=%s、`airoha-pond started`=%s、`OMCI agent started`=%s、`static(pon-provider)`=%s；ping 3/3、TCP 8291 OPEN；串口 **0 Oops/WARN/BUG**。\n' "$has_kernel" "$has_start" "$crash_serial" "$prov_cnt" "$bound_cnt" "$pond_cnt" "$omci_cnt" "$prov_static"
        printf -- '- **guest 只读观测（dbgsh, PON R5 只读）**：%s。\n' "$guest"
        printf -- '- **串口/终态**：`%s` **%s B** sha256 `%s`；marker `%s` sha256 `%s`；板卡 **RUNNING**（%s，未触发回滚）。\n' "$finalog" "$logsize" "$logsha" "$finalog.marker" "$msha" "$fit"
        printf -- '- **证据**：本 boot 由 `xg_boot.sh` 自动记账；driver 事件 `%s`；driver/bin sha256 `%s`；write-sect **PENDING-CREDENTIALS**（无 ROS_*，未执行 CLI）。\n' "$dlog" "$driver_sha"
    } >> "$LEDGER"
    local after
    after=$(file_sha "$LEDGER")
    printf '{"boot": %s, "result": "PASS", "serial_log": "%s", "serial_sha256": "%s", "serial_bytes": %s, "fit": "%s", "fit_sha256": "%s", "ledger_after": "%s", "utc": "%s"}\n' \
        "$bootnum" "$finalog" "$logsha" "$logsize" "$fit" "$fitsha" "$after" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
        > "$LOGDIR/boot${bootnum}_${ts}_ledger.json"

    say "================ Boot #$bootnum PASS ================"
    say "FIT        : $fit ($fitsha)"
    say "串口日志   : $finalog (${logsize} B, sha256 $logsha)"
    say "driver 日志: $dlog"
    say "板账       : $LEDGER 已追加 Boot #$bootnum（after sha256 $after）"
    say "write-sect : PENDING-CREDENTIALS（无 ROS_* 凭据；未执行 CLI）"
    return "$rc"
}

finish_fail() {
    local bootnum=$1 tag=$2 fit=$3 fitsha=$4 fitsize=$5 slog=$6 smark=$7 dlog=$8
    local result=$9 reason=${10} relay_hex=${11} ev_prompt=${12} ev_tftp=${13} ev_bytes=${14}
    local has_kernel=${15} has_start=${16} crash_serial=${17} prov_cnt=${18} bound_cnt=${19}
    local pond_cnt=${20} omci_cnt=${21} prov_static=${22} modcount=${23} dmesg_crash=${24}
    local prov_has=${25} prov_id=${26} prov_pub=${27} prov_repub=${28} driver_sha=${29}
    local purpose=${30} rc=${31}

    local ts finalog logsha logsize msha
    ts=$(date +%Y%m%d_%H%M%S)
    finalog="$LOGDIR/boot${bootnum}_${ts}.log"
    if [ -f "$slog" ]; then cp -f "$slog" "$finalog" 2>/dev/null || finalog="$slog"; else finalog="(无串口日志: $slog)"; fi
    logsha=NA; logsize=0
    if [ -f "$finalog" ]; then logsha=$(file_sha "$finalog"); logsize=$(stat -c%s "$finalog"); fi
    msha=NA
    if [ -f "$smark" ]; then cp -f "$smark" "$finalog.marker" 2>/dev/null || true; msha=$(file_sha "$smark"); fi

    {
        printf '\n\n## Boot #%s — %s（kernel #149，%s）\n\n' "$bootnum" "$purpose" "$(date +%F)"
        printf -- '- **目的**：%s；RAM-only（S-6）；由 `xg_boot.sh boot` 自动执行并记账。\n' "$purpose"
        printf -- '- **镜像**：FIT `%s` sha256 `%s` / **%s B**；TFTP `/srv/tftp/%s/`（`tftp_bytes=%s`），装载 `%s`。\n' "$fit" "$fitsha" "$fitsize" "$FITDIR" "$ev_bytes" "$LOADADDR"
        printf -- '- **bootargs/协议**：U-Boot 瞬态 `setenv`，959 B 行（文件 sha `%s`、行 sha `%s`）；**未 saveenv、无 flash/NAND 写**。单飞锁 `work/cli_test_726/.lock` 全程持有；relay `C0 01` → `%s`（13 B）；`D0 01` 断电 hold **%s s** → `D0 00`；串口 capture（`WP12I_DRAIN_CR=%s`，%s s）。\n' "$BOOTARGS_SHA" "$BOOTARGS_LINE_SHA" "$relay_hex" "$POWER_OFF_HOLD" "$DRAIN_CR" "$POST_DRAIN"
        printf -- '- **结果（%s）**：%s。\n' "$result" "$reason"
        printf -- '- **证据（如实保留）**：U-Boot prompt=%s、tftp_ok=%s、tftp_bytes=%s；banner #149=%s、Starting kernel=%s、串口 crash=%s；provider=%s、bound=%s、pond=%s、OMCI=%s、static(pon-provider)=%s；guest modules=%s、dmesg_crash=%s、hasHandler0=%s、explicit_id=%s、publish=%s、republish=%s。\n' "$ev_prompt" "$ev_tftp" "$ev_bytes" "$has_kernel" "$has_start" "$crash_serial" "$prov_cnt" "$bound_cnt" "$pond_cnt" "$omci_cnt" "$prov_static" "${modcount:-未取}" "${dmesg_crash:-未取}" "${prov_has:-未取}" "${prov_id:-未取}" "${prov_pub:-未取}" "${prov_repub:-未取}"
        printf -- '- **串口/终态**：`%s` **%s B** sha256 `%s`；driver 事件 `%s`；driver sha256 `%s`；write-sect **PENDING-CREDENTIALS**（无 ROS_*）。\n' "$finalog" "$logsize" "$logsha" "$dlog" "$driver_sha"
    } >> "$LEDGER"
    local after
    after=$(file_sha "$LEDGER")
    printf '{"boot": %s, "result": "%s", "reason": "%s", "serial_log": "%s", "serial_sha256": "%s", "serial_bytes": %s, "fit": "%s", "fit_sha256": "%s", "ledger_after": "%s", "utc": "%s"}\n' \
        "$bootnum" "$result" "$reason" "$finalog" "$logsha" "$logsize" "$fit" "$fitsha" "$after" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
        > "$LOGDIR/boot${bootnum}_${ts}_ledger.json"

    say "================ Boot #$bootnum $result ================"
    say "原因       : $reason"
    say "串口日志   : $finalog (${logsize} B, sha256 $logsha) — 已保留"
    say "driver 日志: $dlog"
    say "未做盲目重试；锁随退出释放。"
    return "$rc"
}

# -----------------------------------------------------------------------------
main() {
    local cmd="${1:-}"
    case "$cmd" in
        status) do_status; exit $? ;;
        boot)   shift; do_boot "$@"; exit $? ;;
        -h|--help|help|'') usage; exit 2 ;;
        *) err "未知命令: $cmd"; usage; exit 2 ;;
    esac
}
main "$@"
