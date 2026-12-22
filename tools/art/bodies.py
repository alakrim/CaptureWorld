"""Twenty body plans. Every plan is normalised so shoulder/body height is about 1 unit."""
import numpy as np
from sculpt import Sculpt, V, norm

def toes(s,at,foot,bone,n=3):
    for k in range(n):
        q=(k/(n-1)-.5)*2
        s.ell(at+V(q*foot*.66,-foot*.2,-foot*(1.0-.22*q*q)),V(foot*.42,foot*.42,foot*.55),bone,"paw",.018)

def legs4(s,fx,bx,fz,bz,top_f,top_b,r,bulk,style,foot,soft=False):
    """style: digit (canine), hoof, plant (bear)"""
    for i,(x,z,t,back) in enumerate(((-fx,fz,top_f,0),(fx,fz,top_f,0),(-bx,bz,top_b,1),(bx,bz,top_b,1))):
        sx=np.sign(x); hip=V(x*.86,t,z)
        if style=="digit": knee=V(x,.46 if back else .42,z-(.07 if back else -.03)); ank=V(x,.2 if back else .13,z+(.13 if back else .0)); toe=V(x,foot*.62,z-(.02 if back else .07))
        elif style=="hoof": knee=V(x,.42,z-(.05 if back else 0)); ank=V(x,.17,z+(.07 if back else .0)); toe=V(x,foot*.7,z-(.0 if back else .02))
        else: knee=V(x*1.04,.36,z-(.06 if back else 0)); ank=V(x*1.04,.12,z+.02); toe=V(x*1.04,foot*.7,z-.08)
        u,l=f"leg{i}u",f"leg{i}l"; s.bone(u,hip,"root" if back else "chest"); s.bone(l,knee,u)
        if back: s.ell(hip+V(-sx*.02,-.08,-.01),V(r*1.55,r*2.9,r*2.45),u,"body",.09,pitch=-.35)
        else: s.ell(hip+V(-sx*.02,-.03,.0),V(r*1.45,r*2.3,r*1.85),u,"body",.09,pitch=.3)
        if style=="hoof":
            s.cone(hip,knee,r*1.55,r*.9,u,"body",.07); s.cone(knee,ank,r*.92,r*.62,l,"sock",.035); s.cone(ank,toe+V(0,foot*.25,0),r*.62,r*.72,l,"sock",.025)
            s.cone(toe+V(0,foot*.3,-foot*.15),toe+V(0,-foot*.35,-foot*.4),foot*.7,foot*.98,l,"paw",.015)
        elif style=="digit":
            s.cone(hip,knee,r*1.55,r*.9,u,"body",.07); s.cone(knee,ank,r*.98,r*.62,l,"sock",.04); s.cone(ank,toe,r*.64,r*.8,l,"sock",.03)
            s.ell(toe+V(0,-foot*.05,-foot*.3),V(foot*.98,foot*.66,foot*1.1),l,"paw",.03); toes(s,toe,foot,l)
        else:
            s.cone(hip,knee,r*1.55,r*1.08,u,"body",.08); s.cone(knee,ank,r*1.05,r*.76,l,"sock",.05); s.cone(ank,toe,r*.76,r*.86,l,"sock",.04)
            s.ell(toe+V(0,0,-foot*.35),V(foot*1.0,foot*.64,foot*1.3),l,"paw",.035); toes(s,toe+V(0,0,-foot*.2),foot,l)
        if not soft:   # the joints that make a leg read: point of the elbow, hock, haunch muscle, a clear break above the foot
            if back:
                s.cone(ank+V(0,.015,r*.2),ank+V(0,.05,r*1.25),r*.62,r*.2,l,"sock",.025)
                s.ell(hip+V(sx*.012,-.09,.02),V(r*1.75,r*2.8,r*2.5),u,"body",.04,pitch=-.35)
                s.cone(knee+V(0,.03,-r*.1),knee+V(0,.02,-r*.85),r*.55,r*.25,u,"body",.03)
            else:
                s.cone(knee+V(0,.02,r*.2),knee+V(0,.05,r*1.35),r*.62,r*.18,u,"body",.025)
                s.ell(hip+V(sx*.01,-.02,-.035),V(r*1.5,r*2.2,r*1.65),u,"body",.035,pitch=.3)
            if style=="hoof": s.cone(toe+V(0,foot*.52,-foot*.2),toe+V(0,foot*.36,-foot*.24),foot*.86,foot*.92,l,"paw",.006)
            else: s.cone(toe+V(0,foot*.85,foot*.02),toe+V(0,foot*.55,-foot*.08),foot*.6,foot*.72,l,"sock",.012)
        s.anchor.setdefault("feet",[]).append((toe+V(0,-foot*.15,-foot*1.45),l,foot,style))

def tailchain(s,pts,rads,parent="root",part="body",pre="tail"):
    for i in range(len(pts)-1): s.bone(f"{pre}{i+1}",pts[i],parent if i==0 else f"{pre}{i}")
    s.tube(pts,rads,[f"{pre}{i+1}" for i in range(len(pts)-1)],part,.06); s.anchor["tail"]=[np.asarray(p) for p in pts]; s.anchor["tail_r"]=rads

def head(s,c,r,parent,muzzle=(.3,.12,.09),drop=.1,eye=.24,eyedir=(.8,.28,-.75),cheek=0,wide=1.,part_m="belly",jaw=True,nose=True,flat=1.):
    ml,m0,m1=muzzle; c=np.asarray(c,float)
    s.bone("head",c+V(0,-.2*r,.5*r),parent); s.ell(c,V(r*wide,r*.95*flat,r*1.05),"head","body",.06)
    tip=c+V(0,-r*.25-ml*drop,-r*.6-ml)
    if ml>0:
        s.cone(c+V(0,-r*.2,-r*.45),tip,m0,m1,"head","muzzle",.07)
        if jaw: s.bone("jaw",c+V(0,-r*.5,-r*.2),"head"); s.cone(c+V(0,-r*.55,-r*.35),tip+V(0,-m1*.75,m1*.55),m0*.62,m1*.62,"jaw",part_m,.03)
    if cheek: 
        for q in(-1,1): s.ell(c+V(q*r*.62,-r*.42,-r*.25),V(1,1,1)*r*cheek,"head","muzzle",.06)
    s.anchor.update(head=c,head_r=r,wide=wide,flat=flat,muzzle_tip=tip+V(0,m1*.25,-m1*.9),nose=nose and ml>0,nose_r=m1,eye_r=r*eye,eyedir=[V(q*eyedir[0],eyedir[1],eyedir[2]) for q in(-1,1)],mouth=tip)

def quad(L=1.05,cr=.27,hr=.23,wid=.82,nl=.36,na=.95,head_r=.19,muz=(.24,.12,.08),drop=.15,leg=.075,foot=.085,style="digit",tail=((.0,.05,.2),(.02,.0,.24),(.06,-.02,.24)),tr=(.06,.07,.05,.03),fx=.17,bx=.16,
         neck_r=(.19,.14),cheek=0,eye=.25,eyedir=(.8,.28,-.75),wide=1.,belly_sag=0,hump=0,h=1.,flat=1.,jaw=True,waist=.78,keel=0.):
    def f(b,tail=tail,tr=tr,soft=False):
        s=Sculpt(); w=wid*(.55+.45*b); c=cr*(.6+.4*b); hh=hr*(.6+.4*b); yb=h-c*.95; zf,zb=-L*.3,L*.3; yh=h-hh*1.1
        s.bone("root",V(0,yh,zb*.6)); s.bone("chest",V(0,yb,0),"root")
        s.ell(V(0,yb,zf),V(c*w,c*1.02,c*1.2),"chest","body",.12); s.ell(V(0,yh,zb),V(hh*w*1.02,hh,hh*1.25),"root","body",.12)
        mid=(yb+yh)/2-belly_sag+c*max(0,.78-waist)*.8; mr=c*waist+belly_sag*.6
        s.cone(V(0,yb-.01-belly_sag*.5,zf),V(0,mid,0),c*.86,mr,"chest","body",.12); s.cone(V(0,mid,0),V(0,yh,zb),mr,hh*.82,"root","body",.12)
        if keel: s.ell(V(0,yb-c*.3,zf-c*.25),V(c*w*.8,c*.8,c*.8)*keel,"chest","body",.12)
        if hump: s.ell(V(0,yb+c*.55,zf+.04),V(c*.55,c*.6*hump,c*.95),"chest","body",.14)
        d=V(0,np.sin(na),-np.cos(na)); n0=V(0,yb+c*.35,zf-c*.45); n1=n0+d*nl
        s.bone("neck",n0,"chest"); s.tube([n0,(n0+n1)/2,n1],[neck_r[0]*(.7+.3*b),(neck_r[0]+neck_r[1])/2*(.7+.3*b),neck_r[1]],["neck","neck"],"body",.11)
        head(s,n1+d*head_r*.35+V(0,.0,-head_r*.35),head_r,"neck",muz,drop,eye,eyedir,cheek,wide,flat=flat,jaw=jaw)
        legs4(s,fx*(.6+.4*b),bx*(.6+.4*b),zf-.01,zb+.02,yb-.02,yh-.02,leg*(.65+.35*b),b,style,foot,soft)
        if not soft:
            for q in(-1,1): s.ell(V(q*c*w*.36,yb-c*.3,zf-c*.82),V(c*w*.46,c*.55,c*.42),"chest","body",.05)   # two breast muscles with a hollow between
        p=[V(0,yh+hh*.45,zb+hh*.85)]
        for t in tail: p.append(p[-1]+V(*t))
        tailchain(s,p,tr); s.anchor.update(neck=[n0,n1],neck_r=neck_r,back=[V(0,yb+c*.2,zf-.02),V(0,(yb+yh)/2,0),V(0,yh+.02,zb)],body_r=c,chest=V(0,yb-.02,zf-c*.6),side=V(c*w,yb,zf+.06),chest_bone="chest")
        return s
    return f

def bird(up=.55,body=(.27,.26,.42),y=.62,nl=.12,head_r=.2,beak=.0,leg=.5,tail=.32,span=1.15):
    def f(b):
        s=Sculpt(); c=V(0,y,0); ca,sa=np.cos(up),np.sin(up); fw=V(0,sa,-ca); s.bone("root",c); s.bone("chest",c+fw*.1,"root")
        s.ell(c,V(body[0]*(.6+.4*b),body[1]*(.7+.3*b),body[2]),"root","body",.1,pitch=up); s.ell(c+fw*body[2]*.45,V(body[0]*.92,body[1]*.98,body[2]*.6),"chest","body",.1)
        n0=c+fw*body[2]*.7; n1=n0+norm(V(0,1,-.35))*(nl+.1); s.bone("neck",n0,"chest"); s.cone(n0,n1,.15,.12,"neck","body",.1)
        head(s,n1+V(0,head_r*.5,-head_r*.3),head_r,"neck",(0,0,0),eye=.3,eyedir=(.85,.18,-.55),jaw=False,nose=False)
        for i,q in enumerate((-1,1)):
            hip=V(q*.13,y-.12,.06); kn=V(q*.14,y-.27,-.02); an=V(q*.14,.05,.03); s.bone(f"leg{i}u",hip,"root"); s.bone(f"leg{i}l",kn,f"leg{i}u"); s.cone(hip,kn,.11,.06,f"leg{i}u","body",.06); s.cone(kn,an,.034,.03,f"leg{i}l","paw",.02)
            for a in(-.55,0,.55): s.cone(an,an+V(np.sin(a)*.13,-.025,-np.cos(a)*.13),.028,.016,f"leg{i}l","paw",.015)
            s.cone(an,an+V(0,-.02,.08),.025,.014,f"leg{i}l","paw",.015)
        t0=c-fw*body[2]*.8; tailchain(s,[t0,t0-fw*tail*.4+V(0,-.0,0),t0-fw*tail*.8],[.12,.08,.04]); s.anchor["tail_flat"]=True
        s.anchor.update(neck=[n0,n1],neck_r=(.16,.13),back=[c+fw*.22,c,c-fw*.25],body_r=body[1],chest=c+fw*.3+V(0,-.05,0),side=V(body[0]*.8,y+.1,-.05),wing_root=c+fw*.16+V(0,.07,0),span=span,auto_wings="feather",beak=.17,chest_bone="chest")
        return s
    return f

def lizard(b): return quad(L=1.5,cr=.25,hr=.23,wid=1.1,nl=.3,na=.55,head_r=.255,muz=(.24,.15,.1),drop=.05,leg=.085,foot=.1,style="plant",tail=((0,-.08,.34),(0,-.12,.36),(0,-.04,.36)),tr=(.17,.13,.08,.03),fx=.27,bx=.27,neck_r=(.2,.17),eye=.3,eyedir=(.7,.4,-.65),h=.86,flat=.82,wide=1.05)(b)
def turtle(b):
    s=quad(L=1.0,cr=.3,hr=.3,wid=1.25,nl=.25,na=.5,head_r=.2,muz=(.1,.13,.11),drop=.0,leg=.11,foot=.12,style="plant",tail=((0,-.05,.12),(0,-.05,.1),(0,-.02,.08)),tr=(.08,.06,.04,.02),fx=.34,bx=.33,neck_r=(.15,.14),eye=.27,h=.74)(b); s.anchor["auto_shell"]=True; return s
def frog(b):
    s=Sculpt(); s.bone("root",V(0,.42,.2)); s.bone("chest",V(0,.5,0),"root"); w=.75+.25*b
    s.ell(V(0,.46,.06),V(.42*w,.34,.46),"root","body",.12,pitch=.35); s.ell(V(0,.36,-.1),V(.36*w,.27,.33),"chest","belly",.1); s.bone("neck",V(0,.58,-.12),"chest")
    head(s,V(0,.7,-.28),.3,"neck",(.05,.24,.22),.0,.0,(.6,.8,-.35),wide=1.25,flat=.72,nose=False); s.anchor["eye_r"]=.105
    for q in(-1,1): s.ell(V(q*.23,.9,-.3),V(.12,.12,.12),"head","body",.05)
    s.anchor["eyes_at"]=[(V(q*.23,.92,-.3),V(q*.55,.25,-.8)) for q in(-1,1)]
    for i,q in enumerate((-1,1)):
        a=V(q*.3,.42,-.18);k=V(q*.4,.22,-.24);t=V(q*.36,.06,-.34); s.bone(f"leg{i}u",a,"chest"); s.bone(f"leg{i}l",k,f"leg{i}u"); s.cone(a,k,.09,.07,f"leg{i}u"); s.cone(k,t,.065,.055,f"leg{i}l","sock",.04)
        for c in(-.6,0,.6): s.cone(t,t+V(np.sin(c)*.14,-.03,-np.cos(c)*.14),.04,.035,f"leg{i}l","paw",.03)
    for i,q in((2,-1),(3,1)):
        a=V(q*.3,.4,.3);k=V(q*.52,.42,.02);t=V(q*.5,.07,.26); s.bone(f"leg{i}u",a,"root"); s.bone(f"leg{i}l",k,f"leg{i}u"); s.cone(a,k,.16,.12,f"leg{i}u"); s.cone(k,t,.1,.06,f"leg{i}l","sock",.04); s.ell(t+V(0,-.02,-.12),V(.1,.045,.2),f"leg{i}l","paw",.03)
    tailchain(s,[V(0,.36,.45),V(0,.33,.55),V(0,.3,.63)],[.1,.07,.03])
    s.anchor.update(neck=[V(0,.5,-.1),V(0,.68,-.2)],neck_r=(.3,.28),back=[V(0,.62,-.05),V(0,.55,.15),V(0,.42,.36)],body_r=.34,chest=V(0,.45,-.38),side=V(.36,.5,0),chest_bone="chest"); return s
def serpent(b):
    s=Sculpt(); r=.15*(.65+.35*b); s.bone("root",V(0,r,.1)); s.bone("chest",V(0,.35,-.22),"root"); s.bone("neck",V(0,.72,-.2),"chest")
    up=[V(0,r,.12),V(0,r+.05,-.12),V(0,.38,-.26),V(0,.66,-.2),V(0,.92,-.22)]; s.tube(up,[r*1.15,r*1.2,r*1.12,r,r*.92],["root","chest","chest","neck"],"body",.07)
    head(s,V(0,1.06,-.32),.265,"neck",(.17,.17,.12),.12,.3,(.62,.3,-.8),wide=1.1,flat=.86)
    pts=[V(0,r,.12)]; 
    for i in range(1,7): pts.append(V(np.sin(i*1.05)*.3*(1-.04*i),r*(1-.1*i)+.01,.12+i*.24))
    tailchain(s,pts,[r*1.15,r*1.12,r*1.02,r*.88,r*.7,r*.48,r*.2]); s.anchor.update(neck=[V(0,.5,-.24),V(0,.9,-.22)],neck_r=(r,r),back=[V(0,.8,-.2),V(0,.4,-.24),V(0,r,.1),pts[1],pts[2],pts[3]],body_r=r,chest=V(0,.45,-.35),side=V(r,.6,-.2),chest_bone="chest"); return s
def fish(b):
    s=Sculpt(); y=.5; s.bone("root",V(0,y,0)); s.bone("chest",V(0,y,-.1),"root"); w=.6+.4*b
    s.ell(V(0,y,0),V(.22*w,.33*w,.55),"root","body",.1); s.ell(V(0,y-.01,-.3),V(.21*w,.27*w,.34),"chest","body",.1); s.bone("neck",V(0,y,-.3),"chest")
    head(s,V(0,y+.01,-.48),.2,"neck",(.08,.13,.1),.1,.32,(.95,.2,-.35),jaw=True,nose=False,wide=.85)
    tailchain(s,[V(0,y,.4),V(0,y+.01,.62),V(0,y+.02,.8),V(0,y+.03,.95)],[.17*w,.1,.06,.04]); s.anchor.update(neck=[V(0,y,-.2),V(0,y,-.4)],neck_r=(.24,.2),back=[V(0,y+.08,-.25),V(0,y+.08,0),V(0,y+.04,.3)],body_r=.3*w,chest=V(0,y-.1,-.5),side=V(.2*w,y-.05,-.15),auto_fins=True,chest_bone="chest"); return s
def ray(b):
    s=Sculpt(); y=.45; s.bone("root",V(0,y,0)); s.bone("chest",V(0,y,-.1),"root"); s.ell(V(0,y,0),V(.36,.15*b,.5),"root","body",.12); s.bone("neck",V(0,y,-.3),"chest")
    head(s,V(0,y+.09,-.44),.26,"neck",(.03,.15,.14),0,.34,(.7,.45,-.55),jaw=False,nose=False,wide=1.2,flat=.82)
    for i,q in enumerate((-1,1)):
        a,c,e=V(q*.25,y,-.02),V(q*.62,y+.02,.05),V(q*1.1,y+.17,.22); s.bone(f"wing{i}",a,"chest"); s.bone(f"wing{i}b",c,f"wing{i}")
        s.ell((a+c)/2+V(0,0,-.02),V(.36,.07,.4),f"wing{i}","body",.12); s.ell((c+e)/2,V(.34,.04,.22),f"wing{i}b","body",.1,yaw=-q*.45); s.cone(V(q*.14,y,-.5),V(q*.2,y,-.72),.05,.03,"head","body",.05)
    tailchain(s,[V(0,y,.42),V(0,y+.02,.75),V(0,y+.04,1.05),V(0,y+.05,1.35)],[.09,.05,.035,.02]); s.anchor.update(neck=[V(0,y,-.2),V(0,y,-.35)],neck_r=(.2,.2),back=[V(0,y,-.25),V(0,y,0),V(0,y,.25)],body_r=.16,chest=V(0,y-.05,-.4),side=V(.4,y,0),chest_bone="chest"); return s
def crab(b):
    s=Sculpt(); y=.5; s.bone("root",V(0,y,0)); s.bone("chest",V(0,y,-.05),"root"); s.ell(V(0,y,0),V(.48*b**.5,.27,.38),"root","body",.1); s.ell(V(0,y-.1,-.02),V(.42*b**.5,.18,.33),"root","belly",.08); s.bone("neck",V(0,y,-.2),"chest")
    head(s,V(0,y+.04,-.26),.17,"neck",(0,0,0),eye=0,jaw=False,nose=False,wide=1.4); s.anchor["eye_r"]=.095; s.anchor["eyes_at"]=[]
    for q in(-1,1): s.cone(V(q*.13,y+.10,-.34),V(q*.22,y+.44,-.47),.045,.038,"head","body",.03); s.ell(V(q*.23,y+.50,-.48),V(.105,.105,.105),"head","body",.03); s.anchor["eyes_at"].append((V(q*.23,y+.50,-.48),V(q*.3,.12,-1)))
    n=0
    for z in(-.12,.06,.24):
        for q in(-1,1):
            a=V(q*.36,y-.05,z);k=V(q*.72,y+.12,z*1.6);t=V(q*.88,.02,z*2.); s.bone(f"leg{n}u",a,"root"); s.bone(f"leg{n}l",k,f"leg{n}u"); s.cone(a,k,.07,.055,f"leg{n}u","body",.04); s.cone(k,t,.052,.02,f"leg{n}l","sock",.03); n+=1
    for i,q in enumerate((-1,1)):
        a=V(q*.38,y,-.24);k=V(q*.66,y+.05,-.42);c=V(q*.58,y+.12,-.68); s.bone(f"arm{i}",a,"chest"); s.bone(f"arm{i}b",k,f"arm{i}"); s.cone(a,k,.075,.08,f"arm{i}","body",.05); s.ell(c,V(.16,.18,.22),f"arm{i}b","body",.06)
        s.cone(c+V(q*.05,.06,-.12),c+V(-q*.02,.1,-.42),.075,.025,f"arm{i}b","sock",.03); s.cone(c+V(-q*.07,-.05,-.12),c+V(-q*.09,-.0,-.36),.055,.02,f"arm{i}b","sock",.02)
    s.anchor.update(neck=[V(0,y,-.1),V(0,y,-.2)],neck_r=(.25,.2),back=[V(0,y+.08,-.15),V(0,y+.1,0),V(0,y+.06,.22)],body_r=.27,chest=V(0,y-.1,-.3),side=V(.4,y,0),tail=[V(0,y,.3),V(0,y,.4),V(0,y+.02,.5)],tail_r=[.1,.08,.05],tail_bone="root",chest_bone="chest"); return s
def beetle(b):
    s=Sculpt(); y=.52; s.bone("root",V(0,y,.1)); s.bone("chest",V(0,y,-.2),"root"); s.ell(V(0,y+.04,.2),V(.38*b**.5,.33,.5),"root","shell",.05); s.ell(V(0,y-.12,.18),V(.33*b**.5,.2,.44),"root","belly",.05); s.ell(V(0,y,-.28),V(.3*b**.5,.25,.22),"chest","body",.05); s.bone("neck",V(0,y,-.42),"chest")
    head(s,V(0,y+.04,-.58),.235,"neck",(.02,.13,.1),.2,.33,(.62,.2,-.85),jaw=False,nose=False,wide=1.1)
    n=0
    for z in(-.3,.0,.3):
        for q in(-1,1):
            a=V(q*.24,y-.14,z);k=V(q*.54,y-.02,z*1.25);t=V(q*.66,.02,z*1.6); s.bone(f"leg{n}u",a,"chest" if z<-.1 else "root"); s.bone(f"leg{n}l",k,f"leg{n}u"); s.cone(a,k,.065,.05,f"leg{n}u","sock",.03); s.cone(k,t,.048,.022,f"leg{n}l","sock",.03); n+=1
    s.anchor.update(neck=[V(0,y,-.2),V(0,y,-.42)],neck_r=(.24,.2),back=[V(0,y+.1,-.25),V(0,y+.15,.1),V(0,y+.1,.45)],body_r=.33,chest=V(0,y-.1,-.4),side=V(.3,y,-.1),tail=[V(0,y,.65),V(0,y,.75),V(0,y+.05,.88)],tail_r=[.1,.07,.04],tail_bone="root",wing_root=V(0,y+.25,-.1),span=1.0,chest_bone="chest",shell_line=True); return s
def moth(b):
    s=Sculpt(); y=.62; s.bone("root",V(0,y,.08)); s.bone("chest",V(0,y+.05,-.1),"root"); s.ell(V(0,y+.05,-.1),V(.2*b,.2*b,.22),"chest","ruff",.08); s.bone("neck",V(0,y+.1,-.24),"chest")
    head(s,V(0,y+.14,-.36),.17,"neck",(0,0,0),eye=.42,eyedir=(.75,.15,-.75),jaw=False,nose=False); tailchain(s,[V(0,y,.08),V(0,y-.08,.3),V(0,y-.18,.5),V(0,y-.24,.66)],[.17*b,.15*b,.11,.04])
    n=0
    for z in(-.2,-.08):
        for q in(-1,1): a=V(q*.1,y-.08,z);k=V(q*.22,y-.22,z-.05);t=V(q*.18,y-.42,z-.02); s.bone(f"leg{n}u",a,"chest"); s.bone(f"leg{n}l",k,f"leg{n}u"); s.cone(a,k,.035,.025,f"leg{n}u","sock",.02); s.cone(k,t,.024,.014,f"leg{n}l","sock",.02); n+=1
    s.anchor.update(neck=[V(0,y+.05,-.12),V(0,y+.1,-.26)],neck_r=(.19,.16),back=[V(0,y+.08,-.15),V(0,y+.05,.05),V(0,y-.02,.25)],body_r=.18,chest=V(0,y,-.3),side=V(.15,y,-.1),wing_root=V(0,y+.15,-.1),span=1.1,auto_wings="insect",chest_bone="chest"); return s
def golem(b):
    s=Sculpt(); s.bone("root",V(0,.5,0)); s.bone("chest",V(0,.72,0),"root"); s.ell(V(0,.78,0),V(.3*b**.35,.2,.2),"chest","body",.05); s.ell(V(0,.5,0),V(.16*b**.35,.14,.13),"root","body",.05); s.bone("neck",V(0,.98,-.08),"chest")
    head(s,V(0,1.11,-.18),.11,"neck",(.02,.13,.12),.1,.27,(.55,.1,-1),jaw=True,nose=False,wide=1.15)
    for i,q in enumerate((-1,1)):
        a=V(q*.18,.42,0);k=V(q*.2,.22,-.03);t=V(q*.21,.07,-.03); s.bone(f"leg{i}u",a,"root"); s.bone(f"leg{i}l",k,f"leg{i}u"); s.cone(a,k,.07,.07,f"leg{i}u"); s.cone(k,t,.07,.07,f"leg{i}l","sock",.03); s.ell(t+V(0,-.01,-.05),V(.09,.05,.11),f"leg{i}l","paw",.03)
        a=V(q*.46*b**.5,.86,-.02);k=V(q*.62,.55,-.06);t=V(q*.6,.24,-.12); s.bone(f"arm{i}",a,"chest"); s.bone(f"arm{i}b",k,f"arm{i}"); s.ell(a,V(.11,.11,.11),f"arm{i}","body",.04); s.cone(a,k,.06,.06,f"arm{i}"); s.cone(k,t,.07,.08,f"arm{i}b","sock",.03); s.ell(t,V(.1,.09,.11),f"arm{i}b","paw",.03)
    s.anchor.update(neck=[V(0,.85,0),V(0,1.0,-.1)],neck_r=(.3,.18),back=[V(0,.98,.0),V(0,.8,.1),V(0,.55,.1)],body_r=.3,chest=V(0,.75,-.28),side=V(.38,.8,0),tail=[V(0,.45,.18),V(0,.4,.32),V(0,.4,.46)],tail_r=[.1,.08,.05],tail_bone="root",chest_bone="chest",upright=True); return s
def wisp(b):
    s=Sculpt(); y=.68; s.bone("root",V(0,y,0)); s.bone("chest",V(0,y+.05,0),"root"); s.bone("neck",V(0,y+.08,0),"chest"); s.ell(V(0,y-.05,.02),V(.3*b,.3,.28*b),"chest","body",.1)
    head(s,V(0,y+.1,-.03),.27,"neck",(0,0,0),eye=.3,eyedir=(.5,.05,-1),jaw=False,nose=False); tailchain(s,[V(0,y-.18,.05),V(.03,y-.38,.12),V(-.03,y-.54,.22),V(.02,y-.62,.36)],[.23*b,.15,.09,.03])
    for i,q in enumerate((-1,1)): a=V(q*.26,y-.04,-.03); s.bone(f"arm{i}",a,"chest"); s.cone(a,a+V(q*.17,-.12,-.08),.075,.05,f"arm{i}","sock",.05)
    s.anchor.update(neck=[V(0,y-.1,0),V(0,y+.05,0)],neck_r=(.27,.25),back=[V(0,y+.1,.05),V(0,y,.08),V(0,y-.2,.08)],body_r=.28,chest=V(0,y-.12,-.25),side=V(.25,y,0),wing_root=V(0,y+.05,.1),span=.75,chest_bone="chest",upright=True); return s
def biped(b):
    s=Sculpt(); s.bone("root",V(0,.5,0)); s.bone("chest",V(0,.68,-.02),"root"); w=.7+.3*b; s.ell(V(0,.5,.02),V(.22*w,.2,.2*w),"root","body",.1); s.ell(V(0,.72,-.01),V(.22*w,.2,.17*w),"chest","body",.1); s.bone("neck",V(0,.86,-.03),"chest"); s.cone(V(0,.82,-.02),V(0,.98,-.06),.11,.1,"neck","body",.08)
    head(s,V(0,1.1,-.1),.2,"neck",(.1,.11,.08),.15,.27,(.7,.15,-.85),cheek=0)
    for i,q in enumerate((-1,1)):
        a=V(q*.13,.45,.02);k=V(q*.16,.27,-.06);t=V(q*.16,.08,.04); s.bone(f"leg{i}u",a,"root"); s.bone(f"leg{i}l",k,f"leg{i}u"); s.cone(a,k,.12*w,.08,f"leg{i}u"); s.cone(k,t,.075,.05,f"leg{i}l","sock",.04); s.ell(V(q*.16,.045,-.07),V(.075,.05,.15),f"leg{i}l","paw",.03)
        a=V(q*.21*w,.82,-.01);k=V(q*.34,.62,-.02);t=V(q*.36,.44,-.12); s.bone(f"arm{i}",a,"chest"); s.bone(f"arm{i}b",k,f"arm{i}"); s.cone(a,k,.08*w,.058,f"arm{i}"); s.cone(k,t,.056,.045,f"arm{i}b","sock",.04); s.ell(t,V(.07,.07,.07),f"arm{i}b","paw",.03)
    tailchain(s,[V(0,.42,.18),V(0,.32,.4),V(0,.32,.62),V(0,.42,.8)],[.09,.075,.055,.03])
    s.anchor.update(neck=[V(0,.8,-.02),V(0,.98,-.06)],neck_r=(.16,.12),back=[V(0,.88,.02),V(0,.7,.06),V(0,.5,.08)],body_r=.2,chest=V(0,.72,-.18),side=V(.2,.75,0),wing_root=V(0,.8,.12),span=1.,chest_bone="chest",upright=True); return s

BODY=dict(
 canine=quad(L=1.0,cr=.298,hr=.232,wid=.8,nl=.3,na=1.0,head_r=.208,muz=(.165,.115,.064),drop=.14,leg=.07,foot=.094,waist=.58,keel=1.0,tail=((0,.03,.2),(0,.1,.24),(0,.18,.2)),tr=(.055,.075,.07,.03),fx=.15,bx=.15,neck_r=(.175,.13),eyedir=(.68,.26,-.8),eye=.27),
 feline=quad(L=1.08,cr=.225,hr=.2,wid=.8,nl=.27,na=.85,head_r=.185,muz=(.09,.105,.075),drop=.25,leg=.075,foot=.09,tail=((0,-.05,.25),(0,.03,.28),(0,.16,.24)),tr=(.045,.042,.04,.036),fx=.15,bx=.15,neck_r=(.16,.13),cheek=.42,eye=.27,eyedir=(.66,.2,-.85),h=.95),
 bovine=quad(L=1.18,cr=.345,hr=.265,wid=.82,nl=.3,na=.62,head_r=.228,muz=(.19,.135,.105),drop=.42,leg=.1,foot=.102,waist=.72,keel=.9,style="hoof",tail=((0,-.03,.12),(0,-.2,.13),(0,-.24,.05)),tr=(.045,.03,.026,.025),fx=.21,bx=.2,neck_r=(.24,.18),belly_sag=.05,hump=.8,eye=.2,eyedir=(.95,.2,-.35),h=1.05),
 cervine=quad(L=1.02,cr=.21,hr=.2,wid=.78,nl=.48,na=1.05,head_r=.15,muz=(.19,.095,.062),drop=.28,leg=.062,foot=.068,style="hoof",tail=((0,.04,.08),(0,-.03,.08),(0,-.05,.05)),tr=(.05,.055,.04,.02),fx=.13,bx=.13,neck_r=(.13,.088),eye=.27,eyedir=(.95,.2,-.35)),
 ursine=quad(L=1.12,cr=.33,hr=.32,wid=.95,nl=.2,na=.5,head_r=.22,muz=(.17,.125,.085),drop=.2,leg=.115,foot=.12,style="plant",tail=((0,-.02,.07),(0,-.02,.05),(0,-.02,.04)),tr=(.07,.07,.05,.03),fx=.22,bx=.22,neck_r=(.26,.21),hump=.55,eye=.17,eyedir=(.65,.25,-.85)),
 rodent=quad(L=.95,cr=.27,hr=.31,wid=.95,nl=.12,na=.6,head_r=.25,muz=(.12,.12,.06),drop=.2,leg=.07,foot=.085,style="plant",tail=((0,-.05,.18),(0,.04,.22),(0,.14,.18)),tr=(.045,.04,.034,.025),fx=.17,bx=.2,neck_r=(.24,.22),eye=.28,eyedir=(.85,.2,-.65),h=.82,cheek=.4),
 lizard=lizard,serpent=serpent,avian=bird(),raptor=bird(up=.75,body=(.25,.25,.44),y=.72,nl=.14,head_r=.18,tail=.45,span=1.5),fish=fish,ray=ray,crab=crab,beetle=beetle,moth=moth,frog=frog,turtle=turtle,golem=golem,wisp=wisp,biped=biped)
