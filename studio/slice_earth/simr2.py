import pybullet as pb,numpy as np,json
FPS=30;SUB=8;G=-15.;Z0=1.62; T=np.array(json.load(open('geo/beats.json'))['r2']); F=int(T[-1]+56)
pb.connect(pb.DIRECT); pb.setGravity(0,0,G); pb.setPhysicsEngineParameter(fixedTimeStep=1/FPS/SUB,numSolverIterations=80,contactBreakingThreshold=.004,enableConeFriction=0)
b=pb.createMultiBody(0,pb.createCollisionShape(pb.GEOM_BOX,halfExtents=(1.75,1.25,.12)),basePosition=(0,.05,-.12)); t=pb.createMultiBody(0,pb.createCollisionShape(pb.GEOM_BOX,halfExtents=(7,4.5,.5)),basePosition=(0,.6,-.74))
for x in(b,t): pb.changeDynamics(x,-1,lateralFriction=.7,restitution=.15,rollingFriction=.002,spinningFriction=.002)
z=np.load('geo/r2.npz'); v,pid,com,vol=z['v'],z['pid'],z['com'],z['vol']; ids=[]; rng=np.random.default_rng(1)
for i in range(len(com)):
    q=v[pid==i]-com[i]; d=rng.normal(size=(240,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); q=q[np.unique((q@d.T).argmax(0))]
    k=pb.createMultiBody(0,pb.createCollisionShape(pb.GEOM_MESH,vertices=(q*.997).tolist()),basePosition=(com[i]+[0,0,Z0]).tolist()); ids.append(k); pb.changeDynamics(k,-1,lateralFriction=.45,restitution=.08,rollingFriction=.01,spinningFriction=.01,linearDamping=.02,angularDamping=.05,collisionMargin=.0015)
n=np.array([.8,-.6,0]); D=com@n; o=np.argsort(-D); rel=set(); N=len(ids); P=np.zeros((F,N,3));Q=np.zeros((F,N,4)); H=np.zeros(F); pv=np.zeros((N,3)); ax=np.cross([0,0,1.],n); TT=np.r_[T,T[-1]+.6]
for f in range(F):
    for i,k in enumerate(ids): P[f,i],Q[f,i]=pb.getBasePositionAndOrientation(k)
    for s in range(SUB):
        for m,i in enumerate(o):
            if i not in rel and f+s/SUB>=TT[m]:
                rel.add(i); u=D[i]; pb.changeDynamics(ids[i],-1,mass=float(vol[i])); pb.resetBaseVelocity(ids[i],(n*(1.05*u+.05)).tolist(),(ax*(.55+.9*max(u,0)-.5*max(-u,0))).tolist())
        pb.stepSimulation()
    V=np.array([pb.getBaseVelocity(k)[0] for k in ids]); H[f]=np.maximum(np.linalg.norm(V-pv-[0,0,G/FPS],axis=1)-.6,0).sum(); pv=V
for f in range(1,F): sg=np.sign((Q[f]*Q[f-1]).sum(1)); sg[sg==0]=1; Q[f]*=sg[:,None]
np.savez_compressed('geo/b_r2x.npz',p=np.round(np.clip(P,-7.9,7.9)*4096).astype(np.int16),q=np.round(np.clip(Q,-1,1)*32000).astype(np.int16)); np.save('geo/hit_r2x.npy',H); print(F,np.abs(P[-1]).max(0),P[-1,:,2].round(2))
