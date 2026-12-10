import ftplib, os, sys, time
mode = sys.argv[1] if len(sys.argv) > 1 else 'login'
h = os.environ['ROS_HOST']
u = os.environ['ROS_USER']
p = os.environ['ROS_PASSWORD']
f = ftplib.FTP()
f.connect(h, 21, timeout=10)
print('WELCOME:', f.getwelcome(), flush=True)
print('LOGIN:', f.login(u, p), flush=True)
if mode == 'pasv':
    print('PASV:', f.sendcmd('PASV'), flush=True)
print('HOLD', mode, flush=True)
time.sleep(20)
try:
    print('QUIT:', f.quit(), flush=True)
except Exception as e:
    print('QUIT_EXC:', type(e).__name__, str(e)[:80], flush=True)
