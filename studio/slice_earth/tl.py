"""output timeline of the accelerating version"""
import json,numpy as np
BT={k:np.array(v) for k,v in json.load(open('geo/beats.json')).items()}
LEAD=dict(r1=40,r2=14,r3=11,r4=9,r5=9,r6=9); TAIL=4; LEN=dict(r1=40,r2=150); LEN.update({k:int(np.ceil(LEAD[k]+BT[k][-1]+TAIL)) for k in('r3','r4','r5','r6')})
SEQ=[('h',i) for i in range(30)]
SEQ+=[('n','r1',l) for l in range(LEN['r1'])]+[('o',f) for f in range(67,135)]+[('n','r2',l) for l in range(LEN['r2'])]
for k,a,b in(('r3',280,345),('r4',383,435),('r5',473,540),('r6',592,810)): SEQ+=[('n',k,l) for l in range(LEN[k])]+[('o',f) for f in range(a,b) if not 655<=f<670]
N=len(SEQ); OLD={s[1]:i for i,s in enumerate(SEQ) if s[0]=='o'}; NEW={}
for i,s in enumerate(SEQ):
    if s[0]=='n' and s[2]==0: NEW[s[1]]=i
_k=sorted(OLD)
def T(f):   # second at which old frame f plays
    b=max(q for q in _k if q<=f) if f>=_k[0] else _k[0]; return (OLD[b]+min(f-b,1 if b+1 not in OLD and f-b<1 else f-b))/30
def Tn(k,l): return (NEW[k]+l)/30
def since(k,l):
    B=BT[k]; t=l-LEAD[k]; j=int(np.searchsorted(B,t+1e-6))-1
    if j<0: return 99.,-1,20.
    return t-B[j],j,B[min(j+1,len(B)-1)]-B[max(min(j,len(B)-2),0)]
if __name__=='__main__': print(N,N/30,LEN,{k:round(v/30,2) for k,v in NEW.items()},T(280),T(345-1),T(692))
