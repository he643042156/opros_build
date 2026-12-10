#!/bin/sh
set -u
. "$HOME/.ros_env"
SSHPASS="$ROS_PASSWORD"
export SSHPASS
exec timeout 30 sshpass -e ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=10 -o LogLevel=ERROR "$ROS_USER@$ROS_HOST" "$@"
