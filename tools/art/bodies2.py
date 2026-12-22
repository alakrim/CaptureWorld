"""Second family of twenty body plans: the ones that are not four-legged pets."""
import numpy as np
from sculpt import Sculpt, V, norm
from bodies import quad, head, tailchain, bird, BODY
from sculpt import mix

def limb(s,n,a,k,t,r,parent,part="body",foot=None,low="sock"):
    s.bone(n+"u" if n.startswith("leg") else n,a,parent); lo=n+"l" if n.startswith("leg") else n+"b"; up=n+"u" if n.startswith("leg") else n
    s.bone(lo,k,up); s.cone(a,k,r[0],r[1],up,part,.05); s.cone(k,t,r[1]*.95,r[2],lo,low,.03)
    if foot is not None: s.ell(np.asarray(t)+V(0,-r[2]*.2,-foot*.35),V(foot*.6,foot*.42,foot),lo,"paw",.03)
def std(s,**k): s.anchor.update(chest_bone="chest",**k); return s

def elephant(b):
    s=quad(L=1.05,cr=.34,hr=.33,wid=.9,nl=.16,na=.55,head_r=.24,muz=(.05,.13,.1),drop=.5,leg=.125,foot=.125,style="plant",tail=((0,-.04,.08),(0,-.2,.06),(0,-.18,.02)),tr=(.04,.03,.025,.02),fx=.21,bx=.21,neck_r=(.26,.22),eye=.17,eyedir=(.85,.25,-.5),h=1.02,jaw=False)(b)
    t=s.anchor["muzzle_tip"]; p=[t+V(0,.02,.1),t+V(0,-.2,-.06),t+V(0,-.42,-.07),t+V(0,-.58,-.13),t+V(0,-.62,-.24)]; prev="head"
    for i in range(4): s.bone(f"trunk{i+1}",p[i],prev); prev=f"trunk{i+1}"; s.cone(p[i],p[i+1],[.1,.08,.065,.052][i],[.08,.065,.052,.042][i],prev,"body",.05)
    s.anchor.update(nose=False,mouth=t+V(0,-.02,.08)); return s
def sauropod(b):
    s=quad(L=1.2,cr=.33,hr=.32,wid=.92,nl=.86,na=1.02,head_r=.235,muz=(.17,.14,.108),drop=.22,leg=.115,foot=.13,style="plant",tail=((0,-.08,.34),(0,-.14,.36),(0,-.06,.36)),tr=(.21,.14,.08,.025),fx=.23,bx=.23,neck_r=(.25,.1),eye=.29,eyedir=(.8,.28,-.6),h=.97)(b)
    nk=s.anchor["neck"]; br=s.anchor["body_r"]; bk=s.anchor["back"]; s.anchor["neck_r"]=(.19,.11)
    s.ell(mix(bk[0],bk[1],.15)+V(0,.1,0),V(br*.72,br*.7,br*.9),"chest","body",.14)                    # the shoulders
    s.ell(mix(bk[1],bk[2],.4)+V(0,-br*.62,0),V(br*.82,br*.55,br*1.25),"root","belly",.12)             # the belly
    for q in(-1,1):
        for bn,z in(("leg0",bk[0][2]),("leg1",bk[0][2]),("leg2",bk[2][2]),("leg3",bk[2][2])):
            if bn+"l" not in s.bones or np.sign(s.bones[bn+"u"][0][0])!=q: continue
            k=s.bones[bn+"l"][0]; s.ell(k+V(0,0,-.02),V(.1,.085,.11),bn+"l","body",.05)                 # knees
            for c in(-1,0,1): s.ell(V(k[0]+c*.058,.04,k[2]-.14+abs(c)*.025),V(.034,.042,.045),bn+"l","paw",.01)   # toes
    return s
def hedgehog(b):
    s=quad(L=.62,cr=.29,hr=.3,wid=.98,nl=.17,na=.3,head_r=.265,muz=(.14,.13,.062),drop=.14,leg=.085,foot=.11,style="plant",tail=((0,-.03,.05),(0,-.02,.04),(0,-.01,.03)),tr=(.05,.04,.03,.02),fx=.2,bx=.21,neck_r=(.24,.22),eye=.31,eyedir=(.6,.24,-.9),h=.84)(b); s.anchor["auto_quills"]=True; return s
def ape(b):
    """knuckle walker: a barrel chest, round shoulders, forearms that swell to the wrist and real fingers"""
    s=Sculpt(); w=.7+.3*b; s.bone("root",V(0,.5,.2)); s.bone("chest",V(0,.72,-.02),"root"); s.ell(V(0,.5,.2),V(.2*w,.19,.19),"root","body",.12); s.ell(V(0,.72,-.02),V(.29*w,.26,.23),"chest","body",.12); s.ell(V(0,.86,.06),V(.22*w,.16,.18),"chest","body",.12); s.ell(V(0,.66,-.17),V(.2*w,.19,.1),"chest","belly",.07); s.bone("neck",V(0,.9,-.2),"chest")
    head(s,V(0,1.04,-.34),.25,"neck",(.075,.15,.12),.25,.27,(.5,.1,-1),cheek=.46,nose=False,wide=1.08)
    s.cone(V(-.17,1.17,-.52),V(.17,1.17,-.52),.05,.05,"head","body",.05)
    for i,q in enumerate((-1,1)):
        s.ell(V(q*.33*w,.85,-.05),V(.15,.15,.14),"chest","body",.06); a,k,t=V(q*.36*w,.84,-.05),V(q*.5,.5,-.02),V(q*.43,.17,-.27)
        limb(s,f"arm{i}",a,k,t,(.11,.062,.07),"chest"); s.ell(mix(k,t,.6),V(.105,.125,.105),f"arm{i}b","body",.07); s.ell(V(q*.43,.11,-.31),V(.11,.085,.1),f"arm{i}b","paw",.04)
        for c in(-1,0,1): x=q*.43+c*.066; s.cone(V(x,.11,-.36),V(x,.07,-.44),.036,.032,f"arm{i}b","paw",.012); s.cone(V(x,.07,-.44),V(x,.025,-.43),.032,.028,f"arm{i}b","paw",.008)
        s.cone(V(q*.34,.12,-.28),V(q*.3,.05,-.36),.04,.028,f"arm{i}b","paw",.015)
        limb(s,f"leg{i}",V(q*.17,.45,.22),V(q*.27,.27,.04),V(q*.22,.08,.2),(.12,.072,.052),"root",foot=.14)
    s.anchor.update(tail=[V(0,.42,.38),V(0,.38,.5),V(0,.36,.6)],tail_r=[.07,.05,.03],tail_bone="root"); return std(s,neck=[V(0,.8,-.1),V(0,.98,-.26)],neck_r=(.24,.17),back=[V(0,.96,.02),V(0,.75,.1),V(0,.55,.26)],body_r=.25,chest=V(0,.66,-.27),side=V(.28,.75,0),wing_root=V(0,.9,.1),span=1.,upright=True)
def hopper(b):
    s=Sculpt(); w=.7+.3*b; s.bone("root",V(0,.46,.1)); s.bone("chest",V(0,.72,-.06),"root"); s.ell(V(0,.44,.1),V(.24*w,.26,.26),"root","body",.12); s.ell(V(0,.72,-.05),V(.17*w,.21,.17),"chest","body",.12); s.bone("neck",V(0,.86,-.1),"chest"); s.cone(V(0,.82,-.08),V(0,1.0,-.16),.12,.09,"neck","body",.08)
    head(s,V(0,1.09,-.2),.16,"neck",(.14,.09,.06),.18,.27,(.85,.25,-.6))
    for i,q in enumerate((-1,1)):
        s.ell(V(q*.2,.4,.12),V(.12,.22,.2),f"leg{i}u" if f"leg{i}u" in s.bones else "root","body",.08); limb(s,f"leg{i}",V(q*.2,.44,.12),V(q*.23,.24,-.1),V(q*.22,.07,.16),(.13,.08,.05),"root"); s.ell(V(q*.22,.045,-.08),V(.065,.045,.27),f"leg{i}l","paw",.03)
        limb(s,f"arm{i}",V(q*.16*w,.78,-.1),V(q*.21,.62,-.16),V(q*.17,.55,-.3),(.055,.042,.034),"chest"); s.ell(V(q*.17,.54,-.32),V(.045,.04,.05),f"arm{i}b","paw",.02)
    tailchain(s,[V(0,.34,.3),V(0,.17,.55),V(0,.08,.85),V(0,.07,1.12)],[.15,.11,.075,.035]); return std(s,neck=[V(0,.76,-.06),V(0,1.0,-.16)],neck_r=(.16,.11),back=[V(0,.82,.0),V(0,.64,.08),V(0,.42,.24)],body_r=.22,chest=V(0,.68,-.22),side=V(.16,.72,-.05),wing_root=V(0,.8,.06),span=1.,upright=True)
def strider(b):
    s=Sculpt(); s.bone("root",V(0,.92,.05)); s.bone("chest",V(0,.95,-.1),"root"); s.ell(V(0,.92,.05),V(.22*b**.5,.22,.33),"root","body",.1,pitch=.15); s.ell(V(0,.93,-.12),V(.18*b**.5,.19,.2),"chest","body",.1); n0,n1=V(0,.98,-.25),V(0,1.42,-.36); s.bone("neck",n0,"chest"); s.tube([n0,V(0,1.2,-.38),n1],[.1,.065,.06],["neck","neck"],"body",.08)
    head(s,V(0,1.5,-.4),.115,"neck",(0,0,0),eye=.36,eyedir=(.9,.2,-.5),jaw=False,nose=False)
    for i,q in enumerate((-1,1)):
        limb(s,f"leg{i}",V(q*.12,.84,.06),V(q*.15,.5,.0),V(q*.14,.06,.06),(.12,.045,.032),"root",low="paw"); s.cone(V(q*.15,.5,0),V(q*.145,.32,.12),.045,.034,f"leg{i}l","paw",.02); s.cone(V(q*.145,.32,.12),V(q*.14,.06,.03),.034,.03,f"leg{i}l","paw",.02)
        for a in(-.5,0,.5): s.cone(V(q*.14,.05,.02),V(q*.14+np.sin(a)*.15,.025,.02-np.cos(a)*.17),.032,.018,f"leg{i}l","paw",.015)
    tailchain(s,[V(0,.96,.34),V(0,1.0,.46),V(0,1.04,.56)],[.11,.08,.04]); return std(s,tail_flat=True,neck=[V(0,1.02,-.26),V(0,1.36,-.36)],neck_r=(.1,.07),back=[V(0,1.0,-.1),V(0,.98,.08),V(0,.94,.28)],body_r=.22,chest=V(0,.9,-.3),side=V(.19,.95,.02),wing_root=V(0,1.03,-.05),span=.7,beak=.2)
def treant(b):
    s=Sculpt(); s.bone("root",V(0,.4,0)); s.bone("chest",V(0,.75,0),"root"); w=.7+.3*b; s.tube([V(0,.25,0),V(.02,.6,.02),V(0,.98,0),V(0,1.22,.0)],[.25*w,.2*w,.23*w,.15*w],["root","chest","chest"],"body",.08); s.bone("neck",V(0,.95,0),"chest")
    head(s,V(0,.98,-.09),.19,"neck",(0,0,0),eye=.27,eyedir=(.5,.05,-1),jaw=False,nose=False)
    for i,q in enumerate((-1,1)):
        limb(s,f"leg{i}",V(q*.14,.34,0),V(q*.24,.2,-.03),V(q*.28,.05,-.08),(.13,.09,.08),"root"); [s.cone(V(q*.27,.07,-.06),V(q*.27+np.sin(a)*.26,.02,-.06-np.cos(a)*.26),.055,.018,f"leg{i}l","sock",.03) for a in(-.9*q,.2*q,1.3*q,2.4*q)]
        limb(s,f"arm{i}",V(q*.2*w,.88,0),V(q*.52,.94,-.04),V(q*.68,.6,-.2),(.08,.055,.05),"chest"); [s.cone(V(q*.68,.6,-.2),V(q*.68+x,.6+y,-.2+z),.036,.012,f"arm{i}b","sock",.02) for x,y,z in((q*.1,-.16,-.06),(0,-.19,-.1),(-q*.08,-.14,-.12))]; s.cone(V(q*.5,.93,-.04),V(q*.62,1.18,.03),.035,.012,f"arm{i}","body",.03)
    s.cone(V(.03,1.15,0),V(.12,1.42,.05),.07,.02,"head","body",.05); s.cone(V(-.04,1.15,0),V(-.17,1.36,-.02),.06,.018,"head","body",.05); s.anchor.update(tail=[V(0,.3,.2),V(0,.28,.32),V(0,.26,.42)],tail_r=[.08,.05,.03],tail_bone="root"); return std(s,neck=[V(0,.95,0),V(0,1.16,0)],neck_r=(.22,.17),back=[V(0,1.1,.05),V(0,.8,.08),V(0,.5,.08)],body_r=.23,chest=V(0,.6,-.22),side=V(.2,.8,0),upright=True,bark=True)
def bat(b):
    s=Sculpt(); y=.72; s.bone("root",V(0,y-.1,.05)); s.bone("chest",V(0,y,0),"root"); s.ell(V(0,y-.02,.0),V(.2*b,.24,.18*b),"chest","body",.08); s.ell(V(0,y-.18,.06),V(.13,.15,.13),"root","body",.08); s.bone("neck",V(0,y+.14,-.04),"chest"); head(s,V(0,y+.27,-.08),.19,"neck",(.06,.09,.07),.1,.3,(.7,.15,-.8))
    for i,q in enumerate((-1,1)): limb(s,f"leg{i}",V(q*.08,y-.28,.06),V(q*.1,y-.4,.03),V(q*.1,y-.5,.06),(.045,.03,.022),"root",foot=.06)
    tailchain(s,[V(0,y-.28,.12),V(0,y-.36,.22),V(0,y-.42,.32)],[.06,.04,.02]); return std(s,neck=[V(0,y+.05,-.02),V(0,y+.18,-.05)],neck_r=(.19,.16),back=[V(0,y+.1,.05),V(0,y-.02,.06),V(0,y-.2,.08)],body_r=.19,chest=V(0,y-.02,-.18),side=V(.18,y,0),wing_root=V(0,y+.12,.02),span=1.15,auto_wings="membrane",upright=True)
def dragonfly(b):
    s=Sculpt(); y=.6; s.bone("root",V(0,y,.1)); s.bone("chest",V(0,y+.03,-.12),"root"); s.ell(V(0,y+.03,-.12),V(.17*b,.18*b,.22),"chest","body",.07); s.bone("neck",V(0,y+.05,-.28),"chest"); head(s,V(0,y+.06,-.4),.15,"neck",(0,0,0),eye=.62,eyedir=(.8,.3,-.5),jaw=False,nose=False,wide=1.15); s.anchor["eye_r"]=.08
    tailchain(s,[V(0,y+.02,.05),V(0,y+.03,.35),V(0,y+.0,.68),V(0,y-.05,1.0),V(0,y-.02,1.28)],[.11*b,.075,.06,.055,.03]); n=0
    for z in(-.24,-.12,.0):
        for q in(-1,1): limb(s,f"leg{n}",V(q*.08,y-.1,z),V(q*.22,y-.18,z-.05),V(q*.2,y-.38,z-.08),(.032,.024,.014),"chest"); n+=1
    return std(s,neck=[V(0,y+.03,-.15),V(0,y+.05,-.3)],neck_r=(.16,.13),back=[V(0,y+.08,-.2),V(0,y+.05,.1),V(0,y+.03,.5)],body_r=.14,chest=V(0,y,-.3),side=V(.14,y,-.1),wing_root=V(0,y+.16,-.12),span=1.15,auto_wings="long",tail_bone=None)
def spider(b):
    s=Sculpt(); y=.45; s.bone("root",V(0,y+.05,.2)); s.bone("chest",V(0,y,-.12),"root"); s.ell(V(0,y+.13,.34),V(.33*b,.31*b,.38),"root","body",.05); s.ell(V(0,y,-.1),V(.22,.17,.24),"chest","body",.05); s.bone("neck",V(0,y,-.25),"chest"); head(s,V(0,y+.11,-.4),.235,"neck",(.02,.11,.09),.4,0,jaw=False,nose=False,wide=1.15); s.anchor["eye_r"]=.098; H=V(0,y+.11,-.4); s.anchor["eyes_at"]=[(H,V(x,yy,-1)) for x,yy in((-.43,.08),(.43,.08),(-.88,.55),(.88,.55),(-.2,.82),(.2,.82))]; n=0
    for z,f in((-.24,-.62),(-.13,-.2),(-.02,.25),(.08,.72)):
        for q in(-1,1): a=V(q*.17,y-.02,z);k=V(q*(.52),y+.36,z+f*.45);t=V(q*(.84-.1*abs(f)),.02,z+f*1.05); limb(s,f"leg{n}",a,k,t,(.055,.045,.018),"chest"); n+=1
    s.anchor.update(tail=[V(0,y+.13,.68),V(0,y+.13,.76),V(0,y+.13,.84)],tail_r=[.06,.04,.02],tail_bone="root"); return std(s,neck=[V(0,y,-.1),V(0,y,-.25)],neck_r=(.2,.17),back=[V(0,y+.2,.1),V(0,y+.22,.34),V(0,y+.15,.58)],body_r=.31,chest=V(0,y-.08,-.3),side=V(.2,y,0))
def scorpion(b):
    s=Sculpt(); y=.34; s.bone("root",V(0,y,.12)); s.bone("chest",V(0,y,-.15),"root"); s.tube([V(0,y,-.3),V(0,y+.02,0),V(0,y,.36)],[.2*b,.25*b,.16*b],["chest","root"],"body",.06); s.bone("neck",V(0,y,-.3),"chest"); head(s,V(0,y+.02,-.38),.16,"neck",(0,0,0),eye=.3,eyedir=(.55,.55,-.8),jaw=False,nose=False,wide=1.2); n=0
    for z in(-.16,.02,.2):
        for q in(-1,1): limb(s,f"leg{n}",V(q*.2,y-.03,z),V(q*.5,y+.16,z*1.7),V(q*.66,.02,z*2.3),(.055,.045,.018),"root"); n+=1
    for i,q in enumerate((-1,1)): limb(s,f"arm{i}",V(q*.19,y,-.3),V(q*.46,y+.08,-.46),V(q*.4,y+.08,-.72),(.065,.06,.06),"chest"); c=V(q*.38,y+.09,-.78); s.ell(c,V(.11,.09,.16),f"arm{i}b","body",.04); s.cone(c+V(q*.05,0,-.1),c+V(q*.0,.02,-.34),.05,.014,f"arm{i}b","sock",.02); s.cone(c+V(-q*.05,0,-.1),c+V(-q*.05,.0,-.3),.042,.012,f"arm{i}b","sock",.02)
    p=[V(0,y+.02,.36),V(0,y+.2,.6),V(0,y+.52,.68),V(0,y+.82,.5),V(0,y+.92,.2)]; tailchain(s,p,[.13,.115,.1,.09,.085]); s.cone(p[-1],p[-1]+V(0,-.08,-.26),.075,.012,"tail4","sock",.02); return std(s,neck=[V(0,y,-.15),V(0,y,-.3)],neck_r=(.22,.18),back=[V(0,y+.1,-.25),V(0,y+.1,0),V(0,y+.08,.3)],body_r=.22,chest=V(0,y-.1,-.35),side=V(.2,y,0),arched=True)
def mantis(b):
    s=Sculpt(); y=.5; s.bone("root",V(0,y,.15)); s.bone("chest",V(0,y+.1,-.08),"root"); s.tube([V(0,y,.55),V(0,y+.02,.25),V(0,y+.06,-.02)],[.09*b,.17*b,.12],["root","root"],"body",.06); s.tube([V(0,y+.05,-.02),V(0,y+.35,-.18),V(0,y+.58,-.22)],[.1,.075,.07],["chest","chest"],"body",.06); s.bone("neck",V(0,y+.58,-.22),"chest"); head(s,V(0,y+.7,-.28),.13,"neck",(.03,.07,.045),.9,.42,(.95,.3,-.45),jaw=False,nose=False,wide=1.35); n=0
    for z in(.0,.24):
        for q in(-1,1): limb(s,f"leg{n}",V(q*.1,y,z),V(q*.44,y+.16,z*1.8-.08),V(q*.56,.02,z*2.6-.14),(.045,.035,.016),"root"); n+=1
    for i,q in enumerate((-1,1)):
        a=V(q*.08,y+.46,-.22);k=V(q*.2,y+.24,-.5);t=V(q*.16,y+.56,-.72); limb(s,f"arm{i}",a,k,t,(.05,.06,.045),"chest"); s.cone(t,V(q*.13,y+.12,-.8),.05,.01,f"arm{i}b","sock",.02)
    s.anchor.update(tail=[V(0,y,.6),V(0,y,.7),V(0,y+.02,.8)],tail_r=[.06,.05,.03],tail_bone="root"); return std(s,neck=[V(0,y+.3,-.16),V(0,y+.56,-.22)],neck_r=(.1,.08),back=[V(0,y+.1,.05),V(0,y+.08,.28),V(0,y+.04,.5)],body_r=.15,chest=V(0,y+.3,-.26),side=V(.1,y+.2,0),wing_root=V(0,y+.18,.05),span=.8)
def centipede(b):
    s=Sculpt(); r=.15*(.7+.3*b); N=8; pts=[V(np.sin(i*.8)*.12,r+.12+(.32 if i==0 else .14 if i==1 else 0),-.42+i*.24) for i in range(N)]; s.bone("chest",pts[1],"root"); s.bones={"root":(pts[2],None),"chest":(pts[1],"root")}; s.bone("neck",pts[0],"chest"); [s.ell(p,V(r*1.12,r*.88,r*1.05),"chest" if i<2 else "root" if i==2 else f"tail{i-2}","body",.035) for i,p in enumerate(pts)]
    for i in range(3,N): s.bone(f"tail{i-2}",pts[i-1],"root" if i==3 else f"tail{i-3}")
    head(s,pts[0]+V(0,.08,-.17),.17,"neck",(.03,.1,.08),.3,.3,(.8,.4,-.55),jaw=False,nose=False,wide=1.1); n=0
    for i in range(1,N):
        for q in(-1,1): p=pts[i]; bn="chest" if i<2 else "root" if i==2 else f"tail{i-2}"; limb(s,f"leg{n}",p+V(q*r*.7,-.02,0),p+V(q*.3,.06,.0),V(p[0]+q*.4,.02,p[2]+.05),(.04,.032,.013),bn); n+=1
    T=pts[4:]+[pts[-1]+V(0,.04,.2)]; s.anchor.update(tail=T,tail_r=[r,r,r*.9,r*.8,.03]); return std(s,neck=[pts[1],pts[0]],neck_r=(r,r),back=[pts[1],pts[3],pts[5],pts[7]],body_r=r,chest=pts[0]+V(0,-.1,-.1),side=V(r,r+.12,0))
def worm(b):
    s=Sculpt(); r=.27*(.65+.35*b); pts=[V(0,1.05,-.42),V(0,.88,-.16),V(0,.55,.0),V(0,.26,.14),V(.1,.2,.45),V(-.05,.16,.78),V(.08,.09,1.08)]; s.bone("root",pts[3]); s.bone("chest",pts[2],"root"); s.bone("neck",pts[1],"chest")
    for i in range(5): t=i/4; [s.ell(pts[i]*(1-u)+pts[i+1]*u,V(1,1,1)*r*(1.0-.08*(i+u)),{0:"neck",1:"chest",2:"root",3:"root",4:"tail1"}[i],"body",.03) for u in(0,.5)]
    head(s,pts[0]+V(0,.02,-.1),r*1.05,"neck",(0,0,0),eye=.29,eyedir=(.6,.42,-.7),jaw=False,nose=False); tailchain(s,pts[4:],[r*.72,r*.55,r*.2]); return std(s,neck=[pts[2],pts[1]],neck_r=(r,r),back=[pts[1]+V(0,.05,.1),pts[2]+V(0,.05,.1),pts[3],pts[4],pts[5]],body_r=r,chest=V(0,.7,-.3),side=V(r,.6,0),maw=True)
def snail(b):
    s=Sculpt(); s.bone("root",V(0,.15,.2)); s.bone("chest",V(0,.25,-.2),"root"); w=.75+.25*b; s.tube([V(0,.1,.75),V(0,.13,.35),V(0,.15,-.1),V(0,.34,-.36),V(0,.6,-.44)],[.04,.15*w,.19*w,.15*w,.12],["root","root","chest","neck"],"body",.08); s.bone("neck",V(0,.34,-.36),"chest"); s.bones=dict(root=s.bones["root"],chest=s.bones["chest"],neck=s.bones["neck"])
    head(s,V(0,.7,-.5),.16,"neck",(.02,.11,.1),.3,0,jaw=False,nose=False); s.anchor["eye_r"]=.072; s.anchor["eyes_at"]=[]
    for q in(-1,1): e=V(q*.18,1.04,-.6); s.cone(V(q*.07,.8,-.5),e,.04,.03,"head","body",.03); s.ell(e,V(.1,.1,.1),"head","body",.02); s.anchor["eyes_at"].append((e,V(q*.35,.15,-1)))
    s.anchor.update(tail=[V(0,.1,.6),V(0,.08,.72),V(0,.07,.86)],tail_r=[.09,.06,.03],tail_bone="root"); return std(s,neck=[V(0,.4,-.36),V(0,.62,-.46)],neck_r=(.15,.13),back=[V(0,.3,-.1),V(0,.25,.1),V(0,.2,.4)],body_r=.2,chest=V(0,.4,-.5),side=V(.16,.25,-.1),spiral=True)
def blob(b):
    s=Sculpt(); s.bone("root",V(0,.1,0)); s.bone("chest",V(0,.35,0),"root"); s.bone("neck",V(0,.55,0),"chest"); w=.8+.2*b; s.ell(V(0,.4,0),V(.44*w,.42,.42*w),"chest","body",.15); s.ell(V(0,.14,0),V(.54*w,.15,.52*w),"root","body",.15); head(s,V(0,.6,-.02),.33,"neck",(0,0,0),eye=.25,eyedir=(.5,.0,-1),jaw=False,nose=False)
    for i,(x,z) in enumerate(((-.42,-.28),(.4,-.32),(.35,.38),(-.4,.34))): s.ell(V(x*w,.09,z*w),V(.17,.1,.17),"root","body",.1)
    s.anchor.update(tail=[V(0,.2,.4),V(0,.2,.52),V(0,.24,.64)],tail_r=[.12,.08,.04],tail_bone="root"); return std(s,neck=[V(0,.35,0),V(0,.6,0)],neck_r=(.42,.35),back=[V(0,.6,.0),V(0,.5,.12),V(0,.35,.2)],body_r=.4,chest=V(0,.3,-.4),side=V(.4,.4,0),wing_root=V(0,.55,.1),span=.8)
def seal(b):
    s=Sculpt(); w=.7+.3*b; s.bone("root",V(0,.25,.25)); s.bone("chest",V(0,.4,-.1),"root"); s.tube([V(0,.78,-.32),V(0,.5,-.2),V(0,.3,.12),V(0,.2,.5)],[.15,.25*w,.27*w,.15],["neck","chest","root"],"body",.1); s.bone("neck",V(0,.55,-.24),"chest"); s.bones=dict(root=s.bones["root"],chest=s.bones["chest"],neck=s.bones["neck"]); head(s,V(0,.9,-.38),.18,"neck",(.09,.1,.075),.2,.3,(.75,.25,-.75),cheek=.4)
    for i,q in enumerate((-1,1)): s.bone(f"wing{i}",V(q*.2,.32,-.15),"chest"); s.ell(V(q*.42,.17,-.05),V(.24,.045,.13),f"wing{i}","sock",.05,yaw=-q*.5,roll=q*.55)
    tailchain(s,[V(0,.2,.45),V(0,.13,.68),V(0,.1,.85)],[.16,.09,.05]); [s.ell(V(q*.13,.09,.95),V(.1,.03,.18),"tail2","sock",.05,yaw=q*.5) for q in(-1,1)]; return std(s,neck=[V(0,.5,-.22),V(0,.8,-.34)],neck_r=(.23,.16),back=[V(0,.6,-.12),V(0,.4,.05),V(0,.26,.4)],body_r=.26,chest=V(0,.5,-.42),side=V(.22,.35,-.1))
def seahorse(b):
    s=Sculpt(); w=.7+.3*b; s.bone("root",V(0,.55,.02)); s.bone("chest",V(0,.72,0),"root"); s.bone("neck",V(0,.92,.02),"chest"); s.tube([V(0,.5,.06),V(0,.7,-.06),V(0,.92,.02),V(0,1.1,-.02)],[.13*w,.19*w,.13*w,.1],["root","chest","neck"],"body",.07); head(s,V(0,1.18,-.1),.13,"neck",(.24,.06,.05),.35,.34,(.95,.2,-.25),jaw=False,nose=False)
    tailchain(s,[V(0,.5,.06),V(0,.3,.14),V(0,.13,.08),V(0,.1,-.08),V(0,.2,-.15),V(0,.24,-.06)],[.12*w,.09,.07,.055,.04,.025]); return std(s,neck=[V(0,.85,0),V(0,1.05,0)],neck_r=(.14,.11),back=[V(0,1.02,.06),V(0,.8,.08),V(0,.55,.12)],body_r=.17,chest=V(0,.72,-.18),side=V(.15,.78,.02),upright=True,back_fin=True,wing_root=V(0,.85,.08),span=.6)
def octopus(b):
    s=Sculpt(); s.bone("root",V(0,.42,0)); s.bone("chest",V(0,.5,0),"root"); s.bone("neck",V(0,.55,0),"chest"); w=.75+.25*b; s.ell(V(0,.46,0),V(.25*w,.17,.25*w),"root","body",.1); head(s,V(0,.62,-.02),.24,"neck",(0,0,0),eye=.26,eyedir=(.7,.05,-.85),jaw=False,nose=False); s.ell(V(0,.9,.12),V(.27*w,.33,.3*w),"head","body",.1,pitch=-.4)
    for i in range(8):
        a=(i+.5)*np.pi/4; d=V(np.sin(a),0,-np.cos(a)); s.bone(f"leg{i}u",d*.18+V(0,.38,0),"root"); s.bone(f"leg{i}l",d*.5+V(0,.14,0),f"leg{i}u"); s.cone(d*.16+V(0,.38,0),d*.5+V(0,.12,0),.1,.07,f"leg{i}u","body",.05); sd=V(-d[2],0,d[0])*(1 if i%2 else -1); s.cone(d*.5+V(0,.12,0),d*.78+sd*.1+V(0,.05,0),.068,.045,f"leg{i}l","sock",.04); s.cone(d*.78+sd*.1+V(0,.05,0),d*.86+sd*.28+V(0,.1,0),.045,.016,f"leg{i}l","sock",.04)
    s.anchor.update(tail=[V(0,.5,.3),V(0,.5,.4),V(0,.5,.5)],tail_r=[.06,.04,.02],tail_bone="root"); return std(s,neck=[V(0,.5,0),V(0,.68,0)],neck_r=(.26,.24),back=[V(0,1.1,.1),V(0,.95,.2),V(0,.75,.2)],body_r=.28,chest=V(0,.5,-.24),side=V(.24,.6,0),upright=True,head_top=V(0,.92,.05))
def jelly(b):
    s=Sculpt(); s.bone("root",V(0,.85,0)); s.bone("chest",V(0,.88,0),"root"); s.bone("neck",V(0,.9,0),"chest"); w=.8+.2*b; s.ell(V(0,.86,0),V(.42*w,.3,.42*w),"chest","body",.08); s.ell(V(0,.7,0),V(.47*w,.09,.47*w),"chest","sock",.08); head(s,V(0,.88,-.08),.3,"neck",(0,0,0),eye=.24,eyedir=(.42,-.12,-1),jaw=False,nose=False); s.bones["tail1"]=(V(0,.66,0),"root"); s.bones["tail2"]=(V(0,.42,0),"tail1"); s.bones["tail3"]=(V(0,.2,0),"tail2")
    s.anchor.update(tail=[V(0,.6,0),V(0,.4,0),V(0,.2,0)],tail_r=[.1,.08,.04],tail_bone="tail3"); return std(s,neck=[V(0,.72,0),V(0,.8,0)],neck_r=(.42,.4),back=[V(0,1.0,.0),V(0,.95,.12),V(0,.85,.2)],body_r=.3,chest=V(0,.8,-.4),side=V(.4,.8,0),upright=True,wing_root=V(0,.9,.1),span=.8,arms_trail=True)
def cluster(b):
    s=Sculpt(); y=.68; s.bone("root",V(0,y,0)); s.bone("chest",V(0,y,0),"root"); s.bone("neck",V(0,y+.02,0),"chest"); head(s,V(0,y,0),.31*b**.5,"neck",(0,0,0),eye=.34,eyedir=(.42,.05,-1),jaw=False,nose=False); s.ell(V(0,y,0),V(.22,.22,.22)*b**.5,"chest","body",.05)
    s.anchor.update(tail=[V(0,y-.2,0),V(0,y-.32,0),V(0,y-.42,0)],tail_r=[.08,.05,.02],tail_bone="root",orbit=V(0,y,0)); s.bone("orbit",V(0,y,0),"root"); s.bone("orbit2",V(0,y,0),"root"); return std(s,neck=[V(0,y-.1,0),V(0,y+.1,0)],neck_r=(.24,.24),back=[V(0,y+.1,.05),V(0,y,.1),V(0,y-.1,.05)],body_r=.24,chest=V(0,y-.1,-.22),side=V(.22,y,0),upright=True,wing_root=V(0,y,.1),span=.8)
def eyeling(b):
    s=Sculpt(); y=.7; r=.33*b**.4; s.bone("root",V(0,y,0)); s.bone("chest",V(0,y,0),"root"); s.bone("neck",V(0,y,0),"chest"); head(s,V(0,y,0),r,"neck",(0,0,0),eye=0,jaw=False,nose=False); s.anchor["eye_r"]=r*.62; s.anchor["eyes_at"]=[(V(0,y,0),V(0,.02,-1))]; tailchain(s,[V(0,y-.2,.15),V(0,y-.38,.3),V(0,y-.5,.48),V(0,y-.52,.68)],[.15,.1,.06,.02]); return std(s,neck=[V(0,y,.12),V(0,y,-.02)],neck_r=(r,r),back=[V(0,y+.15,.1),V(0,y+.05,.18),V(0,y-.1,.18)],body_r=r,chest=V(0,y-.2,-.2),side=V(r,y,0),upright=True,petals=True,wing_root=V(0,y+.1,.15),span=.8)
BODY.update({k:v for k,v in globals().items() if k in "elephant sauropod hedgehog ape hopper strider treant bat dragonfly spider scorpion mantis centipede worm snail blob seal seahorse octopus jelly cluster eyeling".split()})
