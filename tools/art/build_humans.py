#!/usr/bin/env python3
"""Bakes the Warden and the villagers to assets/props/<name>.glb. Usage: build_humans.py [name ...]"""
import sys
from build_props import *; from build_props import _box
def human(name,hair,vest,shirt,pants,skin,hairstyle="short",pack=True,robe=None):
    """1 unit = 1 m, height about 1.72, facing -Z"""
    sk,hr_,vs,sh,pt=map(X,(skin,hair,vest,shirt,pants)); lt=X("#7a5236"); dk=X("#4a3024"); s=Sculpt()
    B=dict(root=((0,.92,0),None),chest=((0,1.12,0),"root"),neck=((0,1.42,.01),"chest"),head=((0,1.5,0),"neck"),leg0u=((-.1,.88,0),"root"),leg0l=((-.11,.48,-.01),"leg0u"),leg1u=((.1,.88,0),"root"),leg1l=((.11,.48,-.01),"leg1u"),arm0=((-.2,1.36,0),"chest"),arm0b=((-.27,1.1,.0),"arm0"),arm1=((.2,1.36,0),"chest"),arm1b=((.27,1.1,.0),"arm1"),eyes=((0,1.6,-.1),"head"),hand1=((.31,.86,-.04),"arm1b"))
    for k,(p,q) in B.items(): s.bone(k,V(*p),q)
    s.ell(V(0,.94,0),V(.155,.13,.115),"root","pants",.04); s.ell(V(0,1.1,0),V(.14,.16,.1),"chest","vest",.06); s.ell(V(0,1.27,0),V(.185,.16,.12),"chest","vest",.06); s.cone(V(0,1.36,.01),V(0,1.5,0),.062,.055,"neck","skin",.03)
    s.ell(V(0,1.61,0),V(.125,.145,.135),"head","skin",.03); s.ell(V(0,1.53,-.035),V(.085,.07,.09),"head","skin",.05); s.ell(V(0,1.575,-.135),V(.014,.018,.02),"head","skin",.02)
    for i,q in enumerate((-1,1)):
        s.cone(V(q*.095,.88,0),V(q*.105,.5,-.01),.095,.07,f"leg{i}u","pants",.03); s.cone(V(q*.105,.5,-.01),V(q*.11,.3,.0),.07,.068,f"leg{i}l","pants",.02); s.cone(V(q*.11,.33,.0),V(q*.11,.1,.015),.078,.062,f"leg{i}l","boot",.015); s.ell(V(q*.112,.06,-.045),V(.062,.06,.125),f"leg{i}l","boot",.03)
        s.cone(V(q*.195,1.36,0),V(q*.265,1.13,.0),.07,.055,f"arm{i}","sleeve",.03); s.cone(V(q*.265,1.13,.0),V(q*.3,.92,-.03),.05,.046,f"arm{i}b","glove" if i else "skin",.015); s.ell(V(q*.31,.85,-.04),V(.036,.058,.045),f"arm{i}b","skin",.02)
    if robe: s.cone(V(0,1.0,0),V(0,.4,0),.16,.3,"root","robe",.05)
    m=s.bake(3600,.017); v,n,PW=m["v"],m["n"],m["pw"]; P=np.array(m["part"]); cm=dict(pants=pt,vest=vs,skin=sk,sleeve=sh,glove=dk*1.2,boot=lt,robe=X(robe) if robe else pt); c=np.zeros((len(v),3)); [c.__iadd__(PW[k][:,None]**3*cm[k]) for k in PW]; c/=sum(PW[k]**3 for k in PW)[:,None]
    c[(P=="vest")&(np.abs(v[:,0])<.045)&(n[:,2]<-.3)]=sh; c[(P=="boot")&(v[:,1]>.27)]=lt*1.25; blush=smooth(.05,.0,np.minimum(np.linalg.norm(v-V(.065,1.555,-.105),axis=1),np.linalg.norm(v-V(-.065,1.555,-.105),axis=1)))*(P=="skin"); c=mix(c,X("#f0907a"),(blush*.35)[:,None]); c*=1+.1*np.clip(n[:,1:2],-1,1)
    M=Mesh(s.bones); M.add(v,m["f"],n,c,(0,0),w=m["w"])
    for q in(-1,1): p=s.surf(V(0,1.6,0),V(q*.42,-.02,-1)); nn=norm(s.grad(p[None])[0]+V(0,0,-.8)); M.eye(p-nn*.001,nn,V(0,1,0),.0265,X("#4a78a0"),"eyes"); M.tube([p+V(-.03,.044+.004*q,-.004),p+V(0,.05,-.006),p+V(.03,.044-.004*q,-.004)],[.003,.006,.003],"head",hr_*.8,hr_*.8,4)
    H=V(0,1.63,.012); rng=np.random.default_rng(5); M.ball(H+V(0,.012,.012),V(.138,.14,.142),"head",hr_*1.1,0,12,8,hr_*.7)
    for i in range(46):
        a=i*2.4; y=1-(i/46)*1.05; rr=np.sqrt(max(0,1-y*y)); d=V(np.cos(a)*rr,y,np.sin(a)*rr)
        if d[2]<-.45 and d[1]<.35: continue
        L=(.13 if hairstyle=="short" else .22 if d[2]>-.1 else .13)*rng.uniform(.85,1.2); fr=d[2]<-.2; M.blade(H+d*.128,norm(V(d[0]*.6,-.55 if not fr else -.35,d[2]*.5-.2*fr)+d*.45),d,L*(.75 if fr else 1),.042,"head",hr_*.95,hr_*1.28,0,.06,curl=-.12,th=.35,rings=3)
    if hairstyle=="long": [M.blade(V(x*.045,1.55,.12),V(x*.1,-1,.12),V(0,0,1),.42,.06,"head",hr_*.9,hr_*1.2,0,.25,curl=-.05,th=.3) for x in(-2,-1,0,1,2)]
    if robe is None:
        M.tube([V(np.cos(a)*.16,.97,np.sin(a)*.122) for a in np.linspace(0,2*np.pi,15)],[.024]*15,"root",dk,dk,5); box2=lambda c_,h_,col,b:_box(M,c_,h_,col,b); box2((0,.97,-.128),(.03,.03,.012),X("#d8b050"),"root"); [box2((q*.15,.9,-.03),(.03,.055,.055),lt,"root") for q in(-1,1)]; box2((.185,.7,0),(.022,.07,.05),lt,"leg1u")
    [M.blade(V(np.cos(a)*.075,1.42,np.sin(a)*.07),norm(V(np.cos(a),.12,np.sin(a))),V(0,1,0),.075,.055,"chest",X("#e8dcc4"),X("#f8f0e0"),0,0,curl=.15,th=.4,rings=2) for a in np.linspace(0,2*np.pi,10)[:-1]]
    if pack:
        q=Sculpt(); q.bone("root",V(0,0,0)); q.ell(V(0,1.17,.2),V(.155,.2,.1),"root",k=.03); q.ell(V(0,1.05,.215),V(.16,.12,.11),"root",k=.04); q.ell(V(0,1.07,.31),V(.1,.075,.05),"root",k=.015); mm=q.bake(500,.025); M.add(mm["v"],mm["f"],mm["n"],mix(np.tile(lt*.8,(len(mm["v"]),1)),lt*1.2,np.clip(mm["n"][:,1:2]*.5+.5,0,1)),(0,0),"chest")
        M.tube([V(-.21,1.42,.2),V(-.2,1.42,.2),V(.2,1.42,.2),V(.21,1.42,.2)],[.05,.072,.072,.05],"chest",X("#d8c4a0"),X("#ecdcbc"),10); [M.tube([V(x,1.42+np.cos(a)*.077,.2+np.sin(a)*.077) for a in np.linspace(0,6.283,11)],[.01]*11,"chest",dk,dk,4) for x in(-.1,.1)]
        [M.tube([V(x*.1,1.36,.12),V(x*.12,1.44,.02),V(x*.125,1.36,-.105),V(x*.13,1.2,-.115),V(x*.15,1.1,-.02)],[.018]*5,"chest",dk,dk,5) for x in(-1,1)]
    write_glb(OUT/f"{name}.glb",M,s.bones); return name,len(np.concatenate(M.f))
HUM=[("warden","#4a2e20","#3f5a7a","#e8dfcc","#4a4038","#f0c8a4"),("warden_b","#2a2430","#6a3f4a","#e0e4d8","#3f4450","#c88f68","long"),("npc_elder","#d8d4cc","#5a6a4a","#e0d4b8","#5a4a3a","#e8bc98","long",False,"#6a7a52"),("npc_smith","#8a3a20","#5a4030","#c8b89a","#3a3a40","#d89a70","short",False),("npc_scout","#e0b860","#4a7a5a","#f0e8d8","#5a5048","#f4d0b0","short",True),("npc_healer","#3a2a40","#e0d0e0","#f4ecf0","#8a7a9a","#a87250","long",False,"#c8a8c8")]
if __name__=="__main__":
    a=sys.argv[1:]
    with ProcessPoolExecutor(3) as ex: print(*[f"{n}:{t}" for n,t in ex.map(human,*zip(*[(tuple(h)+("short",True,None)[len(h)-6:])[:9] for h in HUM if not a or h[0] in a]))])
