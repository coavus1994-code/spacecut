# keeps one background Blender rendering until every frame exists; plain Python, so a GPU driver reset cannot take it down
import os,subprocess,sys,time
exe,B=sys.argv[1],sys.argv[2]; L=os.path.join(B,'log3.txt')
def log(m): open(L,'a').write(time.strftime('%H:%M:%S ')+m+'\n')
for k in range(60):
    if os.path.exists(os.path.join(B,'STOP3')): break
    log(f'launch {k}')
    p=subprocess.Popen([exe,'-b','--factory-startup','--python',os.path.join(B,'pcworker.py'),'--',str(k)],stdout=open(os.path.join(B,'worker_out.txt'),'w'),stderr=subprocess.STDOUT,creationflags=0x08000000|0x00004000)
    while p.poll() is None:
        time.sleep(5)
        if time.time()-os.path.getmtime(L)>330: log('stuck, killing'); p.kill(); p.wait()
    log(f'exit {p.returncode}')
    if p.returncode==0: break
    time.sleep(20)
