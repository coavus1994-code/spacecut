"""accelerating cut schedules, in frames. first gap d0, J cuts, total span D (gaps shrink geometrically)"""
import numpy as np,json
def sched(J,d0,D,m=0.):
    """gap_j = m+(d0-m)*r^j ; r solved so that the whole run lasts D frames"""
    lo,hi=.2,1.
    for _ in range(80):
        r=(lo+hi)/2; g=m+(d0-m)*r**np.arange(J-1)
        if g.sum()>D: hi=r
        else: lo=r
    return np.r_[0,np.cumsum(g)]
B=dict(r2=sched(10,15,72),r3=sched(15,11,72),r4=sched(51,7,84,.7),r5=sched(108,5,100,.40),r6=sched(276,3.6,134,.20))
LEAD=dict(r1=40,r2=14,r3=11,r4=9,r5=9,r6=9); TAIL=4   # frames before the first cut / silent beat after the last one
if __name__=='__main__':
    for k,t in B.items(): d=np.diff(t); print(k,len(t),'span',round(t[-1],1),'gaps',np.round(d[:6],1),'...',np.round(d[-3:],2))
    json.dump({k:list(map(float,v)) for k,v in B.items()},open('geo/beats.json','w'))
