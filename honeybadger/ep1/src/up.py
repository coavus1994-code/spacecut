import torch,torch.nn as nn,torch.nn.functional as F,cv2,sys,subprocess,numpy as np,time
class V(nn.Module):
    def __init__(s,nf=64,nc=16,up=4):
        super().__init__();s.up=up
        b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b+=[nn.Conv2d(nf,3*up*up,3,1,1)];s.body=nn.ModuleList(b);s.ps=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return s.ps(o)+F.interpolate(x,scale_factor=s.up,mode='nearest')
torch.set_num_threads(2)
sd=torch.load('/home/claude/hb/realesr-animevideov3.pth',map_location='cpu',weights_only=True);sd=sd.get('params',sd)
m=V();m.load_state_dict(sd);m.eval()
src,dst,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
c=cv2.VideoCapture(src);fps=c.get(5)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',dst],stdin=subprocess.PIPE)
n=0;t=time.time()
with torch.inference_mode():
    while 1:
        ok,f=c.read()
        if not ok:break
        x=torch.from_numpy(f[:,:,::-1].copy()).permute(2,0,1)[None].float()/255
        y=(m(x)[0].clamp(0,1)*255).byte().permute(1,2,0).numpy()[:,:,::-1]
        p.stdin.write(cv2.resize(y,(W,H),interpolation=cv2.INTER_AREA).tobytes());n+=1
p.stdin.close();p.wait();print(n,round((time.time()-t)/n,2),'s/frame')
