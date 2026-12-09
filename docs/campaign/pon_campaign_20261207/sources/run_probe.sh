#!/bin/bash
cd /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/system_shell_20261207/board
python3 -I probe_board.py probe_current.json probe_current_raw.txt 'TAB:/system/' '/system/shell cmd="echo BOARD_SHELL_PROBE"' 'sh' '/system/shell' 'exit'
