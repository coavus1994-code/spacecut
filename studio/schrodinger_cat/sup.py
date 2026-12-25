# The Space Cut - render queue for the "cat" video. Runs render.py of THIS folder in a background Blender for each file in jobs/.
# Stops when a file called STOP exists here, or after 40 hours without work. Nothing is installed and nothing starts with Windows.
import os,subprocess,sys,time
exe,B=sys.argv[1],sys.argv[2]; J=os.path.join(B,'jobs'); os.makedirs(J,exist_ok=True); L=os.path.join(B,'log.txt')
E=lambda *a: os.path.exists(os.path.join(*a))
def log(m): open(L,'a',encoding='utf-8').write(time.strftime('%m-%d %H:%M:%S ')+m+'\n')
def put(p,t): open(p,'w',encoding='utf-8').write(t)
lock=os.path.join(B,'alive.txt')
if E(lock) and time.time()-os.path.getmtime(lock)<20: log('already running'); sys.exit()
last=time.time(); log('queue up')
while not E(B,'STOP') and time.time()-last<40*3600:
    put(lock,time.strftime('%m-%d %H:%M:%S'))
    todo=[f[:-5] for f in sorted(os.listdir(J)) if f.endswith('.json') and not any(E(J,f[:-5]+x) for x in ('.done','.fail'))]
    if not todo: time.sleep(1.5); continue
    j=todo[0]; ok=False
    for k in range(60):
        log(f'{j} start {k}'); out=open(os.path.join(J,j+'.out'),'a',encoding='utf-8',errors='replace'); hb=os.path.join(J,j+'.hb'); put(hb,'')
        p=subprocess.Popen([exe,'-b','--factory-startup','--python',os.path.join(B,'render.py'),'--',j,str(k)],stdout=out,stderr=subprocess.STDOUT,creationflags=0x08000000|0x00004000)
        t0=time.time()
        while p.poll() is None:
            time.sleep(1); put(lock,time.strftime('%m-%d %H:%M:%S'))
            if E(B,'STOP') or E(J,j+'.cancel') or time.time()-os.path.getmtime(hb)>420: log(f'{j} killed'); p.kill(); p.wait()
        log(f'{j} exit {p.returncode} {time.time()-t0:.0f}s'); out.close()
        if p.returncode==0: ok=True; break
        if p.returncode==3 or E(B,'STOP') or E(J,j+'.cancel'): break
        time.sleep(15)
    put(os.path.join(J,j+('.done' if ok else '.fail')),''); last=time.time()
log('queue down'); os.path.exists(lock) and os.remove(lock)
