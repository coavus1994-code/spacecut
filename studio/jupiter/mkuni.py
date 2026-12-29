import json,loc,path as P
V=[]
for f in range(P.NF): u=loc.uni(P.state(f),1080,1920); V.append([[float(x) for x in u[n]] for n in loc.UN])
json.dump(dict(names=loc.UN,v=V),open('/mnt/user-data/outputs/cat/pc/jup/uni.json','w'))
