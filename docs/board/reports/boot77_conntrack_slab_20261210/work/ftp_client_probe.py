import ftplib, os, sys, time
h = os.environ['ROS_HOST']
u = os.environ['ROS_USER']
p = os.environ['ROS_PASSWORD']
f = ftplib.FTP()
f.connect(h, 21, timeout=10)
print('WELCOME:', f.getwelcome(), flush=True)
print('LOGIN:', f.login(u, p), flush=True)
print('PWD:', f.sendcmd('PWD'), flush=True)
print('PASV:', f.sendcmd('PASV'), flush=True)
print('HOLD', flush=True)
time.sleep(35)
try:
    print('QUIT:', f.quit(), flush=True)
except Exception as e:
    print('QUIT_EXC:', type(e).__name__, str(e)[:80], flush=True)
