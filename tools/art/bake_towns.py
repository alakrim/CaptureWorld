"""Ground work for the places in data/towns.json: levelled clearings, trodden streets, a brook, and room between the trees.
Everything in that file is measured from the middle of its town."""
import json, pathlib, numpy as np
from scipy.ndimage import gaussian_filter
TOWNS=json.loads((pathlib.Path(__file__).resolve().parents[2]/"data/towns.json").read_text())
KINDS=TOWNS["kinds"]
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def line(px,pz,p,closed=False):
    """distance to a run of points, and how far along it (in points)"""
    best=np.full(np.shape(px),1e9); at=np.zeros(np.shape(px))
    for n,(a,b) in enumerate(zip(p[:-1],p[1:])):
        e=np.array((b[0]-a[0],b[1]-a[1]),float); t=np.clip(((px-a[0])*e[0]+(pz-a[1])*e[1])/max(e@e,1e-6),0,1)
        d=np.hypot(px-a[0]-t*e[0],pz-a[1]-t*e[1]); m=d<best; best=np.where(m,d,best); at=np.where(m,n+t,at)
    return best,at
def soft(p,n=3):
    """corners of a street rounded off"""
    p=[np.array(q,float) for q in p]
    for _ in range(n):
        q=[p[0]]
        for a,b in zip(p[:-1],p[1:]): q+=[a*.75+b*.25,a*.25+b*.75]
        p=q+[p[-1]]
    return p
def turned(x,z,yaw): return x*np.cos(yaw)+z*np.sin(yaw),-x*np.sin(yaw)+z*np.cos(yaw)
class Shape: pass
def shape(h,wet,X,Z,H,S,fine):
    out=Shape(); h=h.copy(); wet=wet.copy(); trod=np.zeros_like(h); out.sites={}; out.pools=[]; out.rooms=[]
    for t in TOWNS["towns"]:
        cx,cz,R=t["x"],t["z"],t["r"]; n=int(R*1.8/S)+4; i0,j0=int((cx+H)/S),int((cz+H)/S); sl=(slice(max(0,j0-n),j0+n+1),slice(max(0,i0-n),i0+n+1))
        x,z=X[sl]-cx,Z[sl]-cz; g=h[sl].copy(); d=np.hypot(x,z); f=fine[sl]
        y=float(np.median(g[d<R*.8])); g=g+(y-g)*t.get("flat",0.)*ss(R*1.45,R*.92,d)
        for q in t.get("pads",[]):
            e=np.hypot(x-q[0],z-q[1])
            if len(q)>3: g=g+(q[3]-g)*ss(q[4],q[2]*.95,e)*(1. if len(q)>5 else ss(-.35,.45,g))      # to a level of its own; water stays water unless told to fill
            else: g=g+(float(np.median(g[e<q[2]*.8]))-g)*ss(q[2]*1.7,q[2]*.95,e)
        for q in t.get("dig",[]):                                                      # a harbour basin: straight sides, the walls stand in front of them
            in_=(x>q[0]+.1)&(x<q[2]-.1)&(z>q[1]+.1)&(z<q[3]-.1); g=np.where(in_,np.minimum(g,q[4]),g)
        te=t.get("terraces")
        if te:      # level ground in steps up the slope: a runs along them, b uphill; gentle where a way climbs
            ux,uz=te["up"]; b_=x*ux+z*uz; a_=-x*uz+z*ux; climb=np.zeros_like(g)
            for ar in te["ramps"]: climb=np.maximum(climb,ss(4.2,2.6,np.abs(a_-ar)))
            wide=1.0+4.8*climb; lv_=np.full_like(g,te["levels"][0])
            for i,e_ in enumerate(te["edges"]): lv_=lv_+(te["levels"][i+1]-te["levels"][i])*ss(e_-wide,e_+wide,b_)
            m_=ss(te["r"]+12,te["r"],np.hypot(a_*.85,b_))*ss(te["low"]-4,te["low"],b_); g=g*(1-m_)+lv_*m_
        T=np.zeros_like(g); near=np.full_like(g,99.)       # how trodden; how far from anything that needs room
        for s in t["streets"]:
            e,_=line(x,z,soft(s["p"])); w=s["w"]/2; T=np.maximum(T,ss(w+.9,w-.9,e+.9*f)*(1. if s["w"]>4 else .9)); near=np.minimum(near,e-w-.4)
        for q in t["squares"]: e=np.hypot(x-q[0],z-q[1]); T=np.maximum(T,ss(q[2]+1.2,q[2]-1.6,e+1.4*f)*.95); near=np.minimum(near,e-q[2]-.4)
        streets=[p for s in t["streets"] for p in soft(s["p"],2)]+[np.array((q[0]+np.cos(a)*q[2]*.8,q[1]+np.sin(a)*q[2]*.8)) for q in t["squares"] for a in np.arange(12)*np.pi/6]
        for p in t["parts"]:
            k=KINDS.get(p[0],{}); foot=k.get("foot",[.7,.7]); yaw=np.radians(p[3]); a,b=turned(x-p[1],z-p[2],-yaw)
            e=np.hypot(np.maximum(np.abs(a)-foot[0],0),np.maximum(np.abs(b)-foot[1],0)); near=np.minimum(near,e-(1.7 if foot[0]>1.2 else .9))
            if t.get("paved") and "door" in k: T=np.maximum(T,.95*ss(3.4,1.6,e))
            if "door" in k and "deck" not in k:                                # a path from the door to the nearest street
                dx,dz=turned(k["door"][0],k["door"][1],yaw); door=np.array((p[1]+dx,p[2]+dz)); to=min(streets,key=lambda q:np.hypot(*(q-door)))
                e,_=line(x,z,[door,(door*.5+to*.5)+np.array((.5,-.4)),to]); T=np.maximum(T,ss(1.5,.3,e+.8*f)*.85); near=np.minimum(near,e-1.2)
        b=t.get("brook")
        if b:
            lv=round(y+b["level"],3); px,pz,pr=b["pond"]; e=np.hypot(x-px,z-pz); th=np.arctan2(z-pz,x-px); rn=e/(pr*(1+.13*np.sin(3*th)+.07*np.sin(5*th)))
            new=np.where(rn<1,lv-1.15*np.clip(1-rn**2,0,1)**.8+.04,lv+.04+.40*ss(1,1.3,rn)); k=ss(1.75,1.3,rn); g=g*(1-k)+new*k; wet[sl]=np.minimum(wet[sl],rn); near=np.minimum(near,e-pr*1.25)
            P=soft([(q[0],q[1]) for q in b["p"]],2); e,at=line(x,z,P); u=np.linspace(0,len(P)-1,len(b["p"])); hw=np.interp(at,u,[q[2] for q in b["p"]]); hw=hw*(1+.16*np.sin(at*1.9)+.08*np.sin(at*4.3))
            fade=ss(len(P)-1.02,len(P)-9.,at); bed=lv-.50*np.clip(1-(e/hw)**2,0,1)*fade+.05*(1-fade)
            bank=(lv+.04+.42*ss(hw,hw+1.5,e))*(1-ss(hw+1.2,hw+4.2,e))+g*ss(hw+1.2,hw+4.2,e)
            cut=np.where(e<hw,bed,np.minimum(bank,g)); dry=np.ones_like(g)
            for q in b.get("dry",[]): dry=dry*ss(q[2]-1.1,q[2]+.4,np.hypot(x-q[0],z-q[1]))      # the street goes over it
            keep=ss(1.05,1.3,rn); g=np.where(e<hw+4.2,g*(1-dry*keep)+cut*dry*keep,g); wet[sl]=np.where(dry>.5,np.minimum(wet[sl],e/(hw*(.75+.45*fade))),wet[sl]); near=np.minimum(near,e-hw-1.0)
            path=[[round(float(q[0]+cx),2),round(float(q[1]+cz),2),lv,round(float(np.interp(k,u,[r[2] for r in b["p"]]))*(1.+.16*float(np.sin(k*1.9))+.08*float(np.sin(k*4.3))),2)] for k,q in enumerate(P)]
            out.pools.append(dict(id=t["id"],x=round(cx+px,2),z=round(cz+pz,2),r=pr,y=lv,phase=0,stream=path))
        h[sl]=g; trod[sl]=np.maximum(trod[sl],T); mid=g[np.unravel_index(np.argmin(d),d.shape)]
        out.sites[t["id"]]=[cx,round(float(mid),2),cz,R]; out.rooms.append((cx,cz,R,x.min(),z.min(),near))
        print("town",t["id"],"level %.1f"%y,"relief %.1f"%float(np.ptp(g[d<R*.9])))
    out.h=np.round((h+30)*200)/200-30; out.wet=wet; out.trod=trod
    def clear(recs,TY):
        """trees keep clear of houses and streets; what is left of the wood inside a town stands wide apart"""
        BIG={"giant":3.2,"oak":1.7,"birch":1.2,"mushtree":1.4,"pine":1.3,"rock_b":1.6,"rock_c":3.4,"rock_a":1.,"stormpine":1.2,"crystal":1.2,"oreknob":1.2,"deadtree":1.2}; kept=[]; gone=0
        for r in recs:
            ok=True
            for cx,cz,R,x0,z0,near in out.rooms:
                a,b=r[1]-cx,r[2]-cz; d=np.hypot(a,b)
                if d>R*1.5: continue
                j,i=int((b-z0)/S+.5),int((a-x0)/S+.5)
                if not(0<=j<near.shape[0] and 0<=i<near.shape[1]): continue
                n=TY[r[0]]; room=near[j,i]
                if room<BIG.get(n,.2)*min(r[3],1.3) or (d<R*.92 and (n in("rock_c","mushtree","deadtree") or n in BIG and int(r[4]*997)%5>1 and n!="giant")): ok=False
            if ok: kept.append(r)
            else: gone+=1
        print("towns: cleared",gone); return kept
    out.clear=clear; return out
