#!/bin/bash
export SSHPASS=1
G(){ timeout "${1:-40}" sshpass -e ssh -p 22671 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=8 -o LogLevel=ERROR admin@127.0.0.1 "$2"; }
DBG(){ DBG_HOST=127.0.0.1 DBG_PORT=22672 DBG_TIMEOUT=${1:-60} python3 /home/free/xg-ros/qemu-xg/ros_dbgsh.py "$2"; }
