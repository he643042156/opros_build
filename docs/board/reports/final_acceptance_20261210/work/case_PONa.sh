#!/bin/bash
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work
. "$W/lib.sh" PON_cli_read.txt
D 'echo PON_CONF_BEFORE; cat /ros/ram/pon.conf; echo PON_PROVIDER_LOG; tail -5 /ros/ram/pon-provider.log 2>/dev/null'
R ':put "=== PON official pon print detail ==="; /interface ethernet pon print detail; :put "=== PON mode print detail ==="; /interface ethernet pon mode print detail; :put "=== PON omci print detail ==="; /interface ethernet pon omci print detail; :put "=== PON oam print detail ==="; /interface ethernet pon oam print detail; :put "=== PON status print ==="; /interface ethernet pon status print; :put "=== PON status print detail ==="; /interface ethernet pon status print detail; :put "=== PON mode value-list ==="; /interface ethernet pon mode print value-list'
R ':put "=== NEG config (expect bad command name config) ==="; /interface ethernet pon config'
R ':put "=== NEG config print ==="; /interface ethernet pon config print'
D 'echo PON_CONF_AFTER_READ; cat /ros/ram/pon.conf'
