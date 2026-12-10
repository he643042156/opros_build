#!/bin/bash
. "$(dirname "$0")/lib.sh" G15_serviceports.txt
R ':put "=== G15 service-port print detail ==="; /ip firewall service-port print detail; :put "=== service-port print ==="; /ip firewall service-port print'
