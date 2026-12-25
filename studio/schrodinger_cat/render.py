# started by sup.py inside a background Blender: python render.py -- <job id> <try>
import os,sys,time,json,traceback,bpy
B=os.path.dirname(os.path.abspath(__file__)); J=os.path.join(B,'jobs'); jid,TRY=sys.argv[sys.argv.index('--')+1],int(sys.argv[sys.argv.index('--')+2])
def beat(*a):
    open(os.path.join(J,jid+'.hb'),'a',encoding='utf-8').write(time.strftime('%H:%M:%S ')+' '.join(map(str,a))+'\n')
code=0
try:
    job=json.load(open(os.path.join(J,jid+'.json'),encoding='utf-8')); g=globals(); g.update(CAT_BASE=B,JOB=job,ON_PC=True)
    for f in job['code']: exec(compile(open(os.path.join(B,f),encoding='utf-8').read(),f,'exec'),g)
    beat('ready'); g[job['call']](**job.get('args',{}))
except Exception:
    beat('ERR',traceback.format_exc()[-1800:]); code=3
sys.stdout.flush(); os._exit(code)
