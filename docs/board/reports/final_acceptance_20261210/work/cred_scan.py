import os
import sys

root = sys.argv[1]
pw = None
for line in open(os.path.expanduser('~/.ros_env')):
    line = line.strip()
    if line.startswith('export '):
        line = line[len('export '):].strip()
    if line.startswith('ROS_PASSWORD='):
        pw = line.split('=', 1)[1].strip().strip('"').strip("'")
if not pw:
    print('SCAN_ERROR: no password in env')
    sys.exit(2)
needle = pw.encode()
leaks = []
count = 0
for dp, dn, fn in os.walk(root):
    for f in fn:
        p = os.path.join(dp, f)
        try:
            data = open(p, 'rb').read()
        except OSError:
            continue
        count += 1
        if needle in data:
            leaks.append(p)
print('SCAN_FILES=%d' % count)
print('SCAN_PASSWORD_LEAKS=%d' % len(leaks))
for p in leaks:
    print('LEAK_FILE:', p)
copies = [os.path.join(dp, f) for dp, dn, fn in os.walk(root) for f in fn if f in ('.ros_env', 'ros_env')]
print('ENV_FILE_COPIES=%d' % len(copies))
