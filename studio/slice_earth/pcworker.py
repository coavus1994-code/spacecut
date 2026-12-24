import os,sys,time,traceback,zipfile,bpy
B=r"C:\PATH\TO\slice"
def log(*a): open(os.path.join(B,'log3.txt'),'a').write(time.strftime('%H:%M:%S ')+' '.join(map(str,a))+'\n')
code=1
try:
    if not os.path.exists(os.path.join(B,'v3.ok')):
        zipfile.ZipFile(os.path.join(B,'v3.zip')).extractall(B); open(os.path.join(B,'v3.ok'),'w').write('ok')
    SLICE_BASE=B; tries=int(sys.argv[sys.argv.index('--')+1]); g=globals()
    for n in('scene.py','anim.py','anim2.py'): exec(open(os.path.join(B,n),encoding='utf-8').read(),g)
    bpy.context.preferences.addons['cycles'].preferences.use_hiprt=False
    S=Show2(100,48,True); im=S.sc.render.image_settings; im.file_format='JPEG'; im.quality=97; os.makedirs(P('fr3'),exist_ok=True); log('V3 ready, start',tries,LEN)
    jobs=[(k,l) for k in('r3','r2','r1','r4','r5','r6') for l in range(LEN[k])]
    jobs=[('r2',27),('r5',60),('r6',100)]+jobs
    for i,(k,l) in enumerate(jobs):
        if os.path.exists(P('STOP3')): log('STOPPED'); os._exit(0)
        p=P('fr3',f'{k}_{l:03d}.jpg')
        if not os.path.exists(p): t=P('fr3','tmp.jpg'); a,b=S.render2(k,l,t); os.replace(t,p); log(k,l,round(a,2),round(b,2))
        if i>=3 and l==LEN[k]-1:
            z=zipfile.ZipFile(P(f'v3_{k}.tmp'),'w',zipfile.ZIP_STORED)
            for m in range(LEN[k]): z.write(P('fr3',f'{k}_{m:03d}.jpg'),f'{k}_{m:03d}.jpg')
            z.close(); os.replace(P(f'v3_{k}.tmp'),P(f'v3_{k}.zip'))
    log('ALLDONE3'); code=0
except Exception: log('ERR',traceback.format_exc()[-400:])
os._exit(code)
