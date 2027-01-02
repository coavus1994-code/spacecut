"""px.py all <out.mp4> [crf]                     every frame + out/mix.wav -> finished video (film.py gives NF and frame(i))
px.py sheet <out.jpg> <f,f,f> <cols> <scale>    draw only these frames
px.py peek  <out.jpg> <f,f,f> <cols> <scale>    the same frames out of the last finished video (out/final.mp4)"""
import sys,os,subprocess,numpy as np,cv2
FF=['ffmpeg','-v','error','-y']
def part(a,b,o,crf):
    from film import frame
    t=o[:-4]+'.part.mp4'; p=subprocess.Popen(FF+['-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf',crf,'-g','30','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',t],stdin=subprocess.PIPE)
    for i in range(a,b):
        q=frame(i); assert q.shape==(1920,1080,3) and q.dtype==np.uint8,q.shape; p.stdin.write(q.tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(t,o)
def every(o,crf='17'):
    from film import NF
    os.makedirs('seg',exist_ok=True); [os.remove('seg/'+f) for f in os.listdir('seg')]; n=min(8,max(2,os.cpu_count() or 2)); e=[round(NF*k/n) for k in range(n+1)]
    P=[subprocess.Popen([sys.executable,'px.py','part',str(e[k]),str(e[k+1]),f'seg/{k}.mp4',crf]) for k in range(n)]; bad=[k for k,p in enumerate(P) if p.wait()]
    if bad: sys.exit(f'render failed in part {bad}')
    open('seg/l.txt','w').write(''.join(f"file '{k}.mp4'\n" for k in range(n))); subprocess.run(FF+['-f','concat','-safe','0','-i','seg/l.txt','-i','out/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart','out/final.part.mp4'],check=True); os.replace('out/final.part.mp4','out/final.mp4')
    if o!='out/final.mp4': subprocess.run(['cp','out/final.mp4',o],check=True)
def grid(o,I,ii,cols,s):
    J=[]
    for i,q in zip(ii,I): q=cv2.resize(q,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); cv2.putText(q,str(i),(4,q.shape[0]-6),0,.5,(0,255,0),1); J.append(q)
    J+=[J[0]*0]*((-len(J))%cols); cv2.imwrite(o,np.vstack([np.hstack(J[k:k+cols]) for k in range(0,len(J),cols)])[...,::-1],[1,92])
def grab(ii):
    v=cv2.VideoCapture('out/final.mp4'); w=set(ii); D={}; k=0
    while len(D)<len(w):
        ok,f=v.read()
        if not ok: break
        if k in w: D[k]=f[...,::-1].copy()
        k+=1
    return [D[i] for i in ii]
if __name__=='__main__':
    A=sys.argv[1:]
    if A[:1]==['part']: part(int(A[1]),int(A[2]),A[3],A[4])
    elif A[:1]==['all']: every(*A[1:3])
    elif A[:1] in (['sheet'],['peek']):
        ii=[int(x) for x in A[2].split(',')]
        if A[0]=='peek' and os.path.exists('out/final.mp4'): I=grab(ii)
        else:
            from film import frame; I=[frame(i) for i in ii]
        grid(A[1],I,ii,int(A[3]),float(A[4]))
    else: sys.exit(__doc__)
