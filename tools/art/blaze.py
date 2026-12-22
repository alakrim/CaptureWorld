"""One broad flame-shaped lock with soft shared normals, used by dress.py for flame, fur and cloud manes."""
import numpy as np
from sculpt import V, norm, smooth
import locks

def clump(M,p,d,flow,L,W,bone,c0,c1,c2,g,fl,out=None,flick=.2,side=0.,th=.42,line=.8,soft=.55,path=None):
    """one broad flame of the mane: wide at the shoulder, a slow S along its length, a pointed tip that lifts.
    Normals lean towards the outward direction of the whole mane, so many flames read as one soft mass."""
    f=norm(flow); o=norm(d-f*np.dot(d,f)); r=norm(np.cross(f,o)); up=V(0,1,0); out=norm(d if out is None else out)
    P=(p-d*W*.35, p+f*L*.30+o*L*.20-r*L*side*.8, p+f*L*.68+o*L*.07+r*L*side, p+f*L*1.0+o*L*.13+up*L*flick-r*L*side*.4) if path is None else path; geo=[]
    xs,ys=zip((0,.62),(.16,.95),(.32,1.0),(.52,.80),(.72,.46),(.88,.20),(1,0)); ts=(0,.15,.32,.5,.68,.85)
    ring=((-1,0),(-.42,1),(.42,1),(1,0),(0,-.8)); n=len(ring); verts=[];nrm=[];col=[];uv=[];bw=[];a=[]
    for t in ts:
        c,dv=locks.bezier(P,t); dv=norm(dv); u=norm(o-dv*np.dot(o,dv)); x=np.cross(dv,u); w=W*np.interp(t,xs,ys)
        for q,(a_,b_) in enumerate(ring):
            pt=c+x*a_*w+u*b_*w*th; nl=norm(x*a_*.8+u*(b_ if b_ else .25)); verts.append(pt); geo.append(nl); nrm.append(norm(nl*(1-soft)+out*soft) if b_>=0 else norm(-u*.25+dv*.75+out*.35))
            tt=np.clip(t**1.1+(-.06 if b_==0 else .07 if b_>0 else -.02),0,1); col.append(np.clip(locks.grad3((c0,c1,c2),tt),0,1))
            uv.append((g*smooth(.2,.95,t),fl*t*t)); bw.append(bone); a.append(line*smooth(.15,.7,t))
    tip,dv=locks.bezier(P,1.); verts.append(tip); nrm.append(norm(norm(dv)*.4+out)); col.append(np.asarray(c2)); uv.append((g,fl)); bw.append(bone); a.append(line*.7)
    F=[]; m=len(ts)
    for i in range(m-1):
        for k in range(n): q,w_=i*n+k,i*n+(k+1)%n; F+=[(q,w_,q+n),(w_,w_+n,q+n)]
    for k in range(n): F.append(((m-1)*n+k,(m-1)*n+(k+1)%n,m*n))
    geo.append(norm(dv)); F=M._orient(np.array(verts),np.array(F),np.array(geo)); Wt=np.zeros((len(verts),len(M.names)))   # winding from the true shape, shading from the soft one
    for i,b in enumerate(bw):
        for nm,x in ({b:1} if isinstance(b,str) else b).items(): Wt[i,M.names.index(nm)]+=x
    M.add(np.array(verts),F,np.array(nrm),np.array(col),np.array(uv),w=Wt,line=np.asarray(a))
