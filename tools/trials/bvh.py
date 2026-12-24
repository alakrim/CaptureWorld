import numpy as np,sys
def load(p):
    T=open(p).read().split('MOTION'); H=T[0].split('\n'); names=[];par=[];off=[];ch=[];st=[]; end=False
    for l in H:
        w=l.split()
        if not w: continue
        if w[0] in('ROOT','JOINT'): names.append(w[1]); par.append(st[-1] if st else -1); off.append(None); ch.append(None); st.append(len(names)-1); end=False
        elif w[0]=='End': st.append(st[-1]); end=True
        elif w[0]=='OFFSET' and not end: off[st[-1]]=[float(x) for x in w[1:4]]
        elif w[0]=='CHANNELS': ch[st[-1]]=w[2:]
        elif w[0]=='}': st.pop(); end=False
    M=T[1].strip().split('\n'); dt=float(M[1].split()[-1]); D=np.array([np.fromstring(l,sep=' ') for l in M[2:]]); return names,par,np.array(off),ch,D,dt
def rot(ax,a):
    a=np.radians(a); c,s=np.cos(a),np.sin(a); R=np.zeros((len(a),3,3)); i,j,k={'X':(0,1,2),'Y':(1,2,0),'Z':(2,0,1)}[ax]; R[:,i,i]=1; R[:,j,j]=c; R[:,k,k]=c; R[:,j,k]=-s; R[:,k,j]=s; return R
def fk(names,par,off,ch,D):
    P=[];R=[];k=0
    for i,n in enumerate(names):
        r=np.tile(np.eye(3),(len(D),1,1)); t=np.tile(off[i],(len(D),1))
        for c in ch[i]:
            v=D[:,k]; k+=1
            if 'position' in c: t[:,'XYZ'.index(c[0])]=v
            else: r=r@rot(c[0],v)
        if par[i]<0: P.append(t); R.append(r)
        else: P.append(P[par[i]]+np.einsum('nij,nj->ni',R[par[i]],t)); R.append(R[par[i]]@r)
    return np.array(P),np.array(R)
if __name__=='__main__':
    from numpy.lib.stride_tricks import sliding_window_view as sw
    for f in sys.argv[1:]:
        n,p,o,c,D,dt=load(f); P,R=fk(n,p,o,c,D); h=P[0][:,[0,2]]/100; k=int(round(.25/dt))|1; ker=np.hanning(k+2)[1:-1]; ker/=ker.sum(); s=np.stack([np.convolve(h[:,i],ker,'same') for i in(0,1)],1)[k:-k]
        v=np.gradient(s,dt,axis=0); sp=np.linalg.norm(v,axis=1); a=np.gradient(sp,dt); q=lambda x,z: np.round(np.percentile(x,z),2)
        yaw=np.unwrap(np.arctan2(R[0][:,0,2],R[0][:,2,2]))[k:-k]; yr=np.abs(np.gradient(np.convolve(yaw,ker,'same'),dt))[k:-k]
        print(f.split('/')[-1],len(names) if 0 else len(n),'joints',round(len(D)*dt,1),'s | speed p50/p95/max',q(sp,50),q(sp,95),round(sp.max(),2),'| gain p95/p99',q(a[a>0],95),q(a[a>0],99),'| loss p95/p99',q(-a[a<0],95),q(-a[a<0],99),'| turn rad/s p95/p99',q(yr,95),q(yr,99))
        # single starts and stops: time between 10% and 90% of the plateau
        top=np.percentile(sp,90); st=[];en=[];i=0
        lo=sp<.15*top; hi=sp>.85*top; last=None
        for t in range(len(sp)):
            if lo[t]:
                if last and last[0]=='h': en.append((t-last[1])*dt)
                last=('l',t)
            elif hi[t]:
                if last and last[0]=='l': st.append((t-last[1])*dt)
                last=('h',t)
        print('   starts 15-85% s',np.round(sorted(st),2)[:12],'stops s',np.round(sorted(en),2)[:12])
