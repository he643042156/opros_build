#!/bin/bash
. "$(dirname "$0")/lib.sh" G34_queues.txt
D 'grep -E "sch_pcq|sch_sfq|sch_red" /proc/modules'
R ':put "=== G34 STEP1 pcq add ==="; /queue type add name=tst-pcq kind=pcq pcq-rate=1M pcq-limit=50; :put "=== STEP2 sfq add ==="; /queue type add name=tst-sfq kind=sfq sfq-perturb=5; :put "=== STEP3 red add ==="; /queue type add name=tst-red kind=red red-avg-packet=1000 red-burst=20 red-limit=60 red-max-threshold=50 red-min-threshold=10; :put "=== STEP4 print detail ==="; /queue type print detail where name~"tst-"; :put "=== STEP5 remove ==="; /queue type remove [find name=tst-pcq]; /queue type remove [find name=tst-sfq]; /queue type remove [find name=tst-red]; :put "=== STEP6 print after ==="; /queue type print where name~"tst-"; :put "=== STEP7 resource ==="; /system resource print'
D 'grep -E "sch_pcq|sch_sfq|sch_red" /proc/modules'
