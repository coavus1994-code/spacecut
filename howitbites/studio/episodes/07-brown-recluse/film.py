import sys,numpy as np,cv2
from cam import shoot
NF=896
def frame(i):
    i=i%NF
    if 80<=i<736:
        from inner import inner
        a,g,c,h=inner(i); fl={96:.55,97:.25}.get(i,0); return shoot(a,g,c,h,fl,i if i in(360,361,362,363,366) else 0)
    from outer import outer
    return outer(i)
def sheet(out,ii,cols,s):
    I=[]
    for i in ii: q=cv2.resize(frame(i),None,fx=s,fy=s,interpolation=cv2.INTER_AREA); cv2.putText(q,str(i),(4,q.shape[0]-6),0,.5,(0,255,0),1); I.append(q)
    I+=[I[0]*0]*((-len(I))%cols); cv2.imwrite(out,np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)])[...,::-1],[1,92])
if __name__=='__main__': sheet(sys.argv[1],[int(x) for x in sys.argv[2].split(',')],int(sys.argv[3]),float(sys.argv[4]))
