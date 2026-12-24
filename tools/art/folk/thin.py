"""Fewer triangles without holes. Edges are folded onto one of their own two corners, cheapest first (how far the surface
would move), and never where a face would turn over, the cloth would tear or a hem would draw in. Each level goes on from
the one before it and uses only corners of the finest mesh. trim: per corner, the half width of the band it belongs to;
narrow ones (piping, laces) are left out of the farthest level, so that the cloth itself keeps its corners there.
gentle: the first level is the finest mesh itself, made a little lighter only where nothing is seen to move."""
import heapq
import numpy as np

def levels(v,f,c,counts,limits=(.010,.022,.055),trim=None,gentle=False):
    """v corners, f triangles, c dye amounts, counts: triangles wanted at each level (falling); returns one index array each"""
    v=np.asarray(v,float); f=np.asarray(f,int); P=[tuple(x) for x in v.tolist()]; F=[list(t) for t in f.tolist()]; alive=[True]*len(F); n=len(P)
    at=[set() for _ in range(n)]
    for i,t in enumerate(F):
        for a in t: at[a].add(i)
    def normal(a,b,d):
        ax,ay,az=P[a]; ux,uy,uz=P[b][0]-ax,P[b][1]-ay,P[b][2]-az; wx,wy,wz=P[d][0]-ax,P[d][1]-ay,P[d][2]-az
        return (uy*wz-uz*wy,uz*wx-ux*wz,ux*wy-uy*wx)
    N0=[normal(*t) for t in F]
    # how far a corner may be moved: the squared distance to the planes of the faces round it, and to walls along its hems
    Q=np.zeros((n,4,4)); W=np.zeros(n)
    fn=np.array(N0).reshape(-1,3); L=np.linalg.norm(fn,axis=1); u=fn/np.maximum(L,1e-12)[:,None]; p=np.c_[u,-(u*v[f[:,0]]).sum(1)]; K=np.einsum("i,ij,ik->ijk",L+1e-12,p,p)
    for j in range(3): np.add.at(Q,f[:,j],K); np.add.at(W,f[:,j],L+1e-12)
    edges={}
    for i,t in enumerate(F):
        for j in range(3): edges.setdefault((min(t[j],t[(j+1)%3]),max(t[j],t[(j+1)%3])),[]).append(i)
    hem=[set() for _ in range(n)]
    for (a,b),ts in edges.items():
        if len(ts)!=1: continue
        hem[a].add(b); hem[b].add(a); e=v[b]-v[a]; w=np.cross(e,u[ts[0]]); l=np.linalg.norm(w)
        if l<1e-12: continue
        w/=l; q=np.r_[w,-w@v[a]]; k=(e@e)*3*np.outer(q,q); Q[a]+=k; Q[b]+=k; W[a]+=(e@e)*3; W[b]+=(e@e)*3
    C=[tuple(x) for x in np.asarray(c,float).tolist()]; stamp=[0]*n; gone=[False]*n; heap=[]
    def near(a): return {x for i in at[a] for x in F[i]}-{a}
    def cost(a,b):      # a goes onto b
        q=Q[a]+Q[b]; x=P[b]; h=np.array((x[0],x[1],x[2],1.)); d=max(float(h@q@h),0.)/(W[a]+W[b])
        dc=sum((i-j)**2 for i,j in zip(C[a],C[b])); l=sum((i-j)**2 for i,j in zip(P[a],P[b]))
        return d+dc*l*.10+l*.0006
    def push(a,b): heapq.heappush(heap,(cost(a,b),a,b,stamp[a],stamp[b]))
    for (a,b) in edges: push(a,b); push(b,a)
    live=len(F)
    def fold(a,b,turn):
        nonlocal live
        both=at[a]&at[b]
        if not both: return False
        if hem[a] and b not in hem[a]: return False      # a corner of a hem only slides along it
        if len(near(a)&near(b))!=len(both): return False      # it would pinch two sheets together
        new=[]
        for i in at[a]-both:
            t=F[i]; s=[b if x==a else x for x in t]; m=normal(*s); o=normal(*t); q=N0[i]
            lm=(m[0]*m[0]+m[1]*m[1]+m[2]*m[2])**.5
            if lm<1e-10: return False
            if (m[0]*o[0]+m[1]*o[1]+m[2]*o[2])<=turn*lm*(o[0]*o[0]+o[1]*o[1]+o[2]*o[2])**.5: return False
            if (m[0]*q[0]+m[1]*q[1]+m[2]*q[2])<=0: return False
            new.append((i,s))
        for i in both:
            alive[i]=False; live-=1
            for x in F[i]:
                if x!=a: at[x].discard(i)
        for i,s in new: F[i]=s; at[b].add(i)
        for x in hem[a]:
            hem[x].discard(a)
            if x!=b: hem[x].add(b); hem[b].add(x)
        hem[b].discard(a); at[a]=set(); gone[a]=True; Q[b]+=Q[a]; W[b]+=W[a]
        stamp[b]+=1
        for x in near(b): push(x,b); push(b,x)
        return True
    def run(want,limit,turn):
        later=[]
        while live>want and heap:
            d,a,b,sa,sb=heapq.heappop(heap)
            if gone[a] or gone[b] or sa!=stamp[a] or sb!=stamp[b]: continue
            if d>limit*limit: later.append((d,a,b,sa,sb)); break
            if not fold(a,b,turn): later.append((d,a,b,sa,sb))
        for x in later: heapq.heappush(heap,x)
    out=[]
    for k,(want,limit) in enumerate(zip(counts,limits)):
        if k==len(counts)-1 and trim is not None:
            for i,t in enumerate(F):
                if alive[i] and trim[t[0]]<.014:
                    alive[i]=False; live-=1
                    for x in t: at[x].discard(i)
        soft=gentle and k==0
        for lim,turn in(((limit,.8),) if soft else ((limit,.5),(limit*2,.2),(limit*5,0.),(.5,-.3))):
            if live<=want: break
            run(want,lim,turn)
        if live>want and not soft: _drop(P,F,alive,at,live-want); live=sum(alive)
        out.append(np.array([F[i] for i in range(len(F)) if alive[i]],int).reshape(-1,3))
    return out

def _drop(P,F,alive,at,spare):
    """when nothing more can be folded: the smallest loose parts (a button, a stud) go, being too small to be seen from there"""
    up=list(range(len(P)))
    def top(a):
        while up[a]!=a: up[a]=up[up[a]]; a=up[a]
        return a
    for i,t in enumerate(F):
        if alive[i]:
            for x in t[1:]: up[top(x)]=top(t[0])
    part={}
    for i,t in enumerate(F):
        if alive[i]: part.setdefault(top(t[0]),[]).append(i)
    size=lambda ts: float(np.linalg.norm(np.ptp(np.array([P[x] for i in ts for x in F[i]]),axis=0)))
    for d,ts in sorted((size(ts),ts) for ts in part.values()):
        if spare<=0 or d>.035: break
        for i in ts: alive[i]=False
        spare-=len(ts)
