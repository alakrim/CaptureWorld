"""Snowhold, the last warm place north: long lodges lying under one thick cushion of snow like sleeping beasts, their round fronts
painted red and cream, carved posts with the faces of beasts, steaming pools, lanterns built from snowballs. y=0 is the ground. Fronts face -Z."""
from prop_gale import *

FAR=0   # set by the stand-in pass
SN=X("#eef4fc"); SHA=X("#b9cfee"); DEEP=X("#86a4d0"); PINE=(X("#6e4a34"),X("#b98a5c")); RDP=X("#c2402e"); CRM=X("#f3e6c8"); OCH=X("#e0a03a"); BLU=X("#2f6f9c"); GRN=X("#3f7a5a"); LITE=X("#ffce73")
STN=(X("#5c6478"),X("#a6aec0")); SNP=(-.22,1.); BRD=(-.5,.25); PNT=(-.28,.4); FURC=(X("#8a6248"),X("#d8b892"),X("#5a4a48"),X("#c8c4c4"))

def arch(w,h,n,px=.72,py=.92):
    """a round front from the left foot over the top to the right foot"""
    a=np.linspace(np.pi,0,n+1); c,s=np.cos(a),np.maximum(np.sin(a),0); return np.c_[np.sign(c)*np.abs(c)**px*w,s**py*h]
def top_at(P,x): return float(np.interp(x,P[:,0],P[:,1]))
def quilt(M,G,col,paint=SNP,out=None):
    """a smooth skin over a grid of points G[i][j]; col(point, normal)"""
    G=np.asarray(G,float); a,b=G.shape[:2]; N=np.zeros_like(G)
    for i in range(a):
        for j in range(b):
            u=G[min(i+1,a-1),j]-G[max(i-1,0),j]; v=G[i,min(j+1,b-1)]-G[i,max(j-1,0)]; N[i,j]=norm(np.cross(u,v))
    if out is not None:
        m=(a//2,b//2)
        if np.dot(N[m],np.asarray(out(G[m]),float))<0: N=-N
    for i in range(a-1):
        for j in range(b-1):
            q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]; P=[G[k] for k in q]
            if np.linalg.norm(np.cross(P[2]-P[0],P[3]-P[1]))<1e-4: continue
            face(M,P,[N[k] for k in q],[col(G[k],N[k]) for k in q],paint)
def snowcol(p,n): return mix(mix(DEEP,SHA,np.clip(n[1]*1.6+.75,0,1)),SN,np.clip(n[1]*1.15+.28-.12*max(0,n[2]),0,1))
def icicle(M,p,L,r=.035): p=V(*p); rod(M,p,p-V(0,L,0),r,.004,X("#cfeaff"),4,paint=(-.2,1.),cap=False)

def den(M,rng,w,h,z0,z1,t=.42,cx=0.,skirt=.75,ice=True,back=True,low=0.):
    """the snow over a lodge: a deep cushion with a rolled lip in front, running out into drifts at the feet and behind"""
    n=(16,9,6)[FAR] if w>1.5 else (12,7,5)[FAR]; k=(max(4,int((z1-z0)/1.5)),2,1)[FAR]; ph=rng.uniform(0,6,4); A=arch(w,h,n); B=arch(w+t,h+t*1.05,n)
    lump_=lambda i,z: .075*np.sin(i*1.1+z*.9+ph[0])+.06*np.sin(i*2.3-z*1.7+ph[1])
    def ring_(s,z,e=0.,dy=0.):      # s: 0 the inside edge, 1 the outer skin
        R=[]
        for i in range(n+1):
            p=A[i]*(1-s)+B[i]*s; o=norm(V(A[i][0]/w,A[i][1]/h*.9,0)); y=max(p[1],0.); x=p[0]
            if s>.4 and not FAR: x+=o[0]*lump_(i,z); y+=o[1]*lump_(i,z)
            foot=max(0,1-y/(.55*h)); x+=np.sign(x)*skirt*foot**2*(s>.4); y=y-.12*(i in (0,n)); R.append(V(cx+x+e*o[0],y+dy+e*o[1],z))
        return R
    G=[ring_(0.,z0+.10),ring_(.10,z0-.30),ring_(.55,z0-.46),ring_(.93,z0-.26)] if FAR<2 else [ring_(.2,z0-.30)]
    if FAR==1: G=[G[0],G[2]]
    for i in range(k+1): G.append(ring_(1.,z0+(z1-z0)*i/k+(.12 if i==0 else 0)))
    if back:      # behind, the hill takes it back
        for sc,dz in ((.86,.9),(.55,1.9),(.12,2.7)) if FAR<2 else ((.4,1.6),):
            G.append([V(cx+(p[0]-cx)*(.35+.65*sc),p[1]*sc-.06,z1+dz) for p in ring_(1.,z1)])
    quilt(M,G,snowcol,SNP,lambda p: V(0,1,0))
    if ice and not FAR:
        for i in range(2,n-1):
            for f in (.0,.45):
                if rng.random()<.62: p=G[1][i]*(1-f)+G[1][i+1]*f; icicle(M,p+V(0,.03,rng.uniform(.0,.12)),rng.uniform(.14,.42)*(1.2 if abs(i-n/2)<3 else .8))
    return A

def boards(M,rng,A,z,col=RDP,cx=0.,wide=.34,skip=()):
    """the painted front: standing boards cut to the round, seams dark"""
    w=A[-1][0]; k=max(3,int(round(2*w/(wide*(1,2.2,6)[FAR])))); face(M,[V(cx+x*.985,y*.985-.1,z+.03) for x,y in A],NF,col*.38,BRD)
    for i in range(k):
        a,b=-w+2*w*i/k,-w+2*w*(i+1)/k; a_,b_=a+(.013 if not FAR else 0),b-(.013 if not FAR else 0); ya,yb=top_at(A,a_),top_at(A,b_)
        if max(ya,yb)<.15: continue
        c=col*rng.uniform(.86,1.12); m=(a+b)/2; P=[V(cx+a_,-.12,z),V(cx+b_,-.12,z),V(cx+b_,yb,z)]+([V(cx+m,top_at(A,m),z)] if FAR else [])+[V(cx+a_,ya,z)]
        face(M,P,NF,[c*.74,c*.74]+[c*1.04]*(len(P)-2),BRD)

def bow(M,rng,A,z,q0,q1,col,col2=None,teeth=0,cx=0.,d=.09,y0=0.):
    """a painted band that follows the round between two shares of its size, with a row of teeth in a second colour"""
    A=A if FAR<2 else A[::2]; I=[V(cx+x*q0,max(y*q0,y0),z-d) for x,y in A]; O=[V(cx+x*q1,max(y*q1,y0),z-d) for x,y in A]
    for i in range(len(A)-1):
        if O[i+1][1]<=y0+.01 and O[i][1]<=y0+.01: continue
        c=col*rng.uniform(.94,1.05); face(M,[I[i],I[i+1],O[i+1],O[i]],NF,c,PNT)
        if FAR<2: face(M,[I[i],I[i+1],I[i+1]+V(0,0,d),I[i]+V(0,0,d)],norm(V(cx,0,z)-(I[i]+I[i+1])/2+V(0,.2,0)),c*.7,PNT)
    if teeth and not FAR:
        L=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(I,I[1:])])]; at=lambda P,s: V(*[np.interp(s*L[-1],L,[p[j] for p in P]) for j in range(3)])
        for i in range(teeth):
            a,b=(i+.12)/teeth,(i+.88)/teeth; p,q,m=at(I,a),at(I,b),at(O,(a+b)/2)
            if max(p[1],q[1])<y0+.05: continue
            face(M,[p-V(0,0,.012),q-V(0,0,.012),(p+q)/2+(m-(p+q)/2)*.78-V(0,0,.012)],NF,col2,PNT)

def disc_(M,c,r,col,n=8,z=0.,glow=0.,paint=PNT,sy=1.):
    c=V(*c); n=n if not FAR else 5; face(M,[c+V(np.cos(i*TWO/n+.39)*r,np.sin(i*TWO/n+.39)*r*sy,-z) for i in range(n)],NF,col,paint if not glow else (0,0),glow=glow)
def warm_window(M,rng,x,y,z,w=.34,h=.38,col=BLU,shutters=True):
    """a deep square window in a cream frame, snow on its sill, painted shutters"""
    face(M,[V(x-w,y-h,z-.05),V(x+w,y-h,z-.05),V(x+w,y+h,z-.05),V(x-w,y+h,z-.05)],NF,[X("#ffb85c"),X("#ffb85c"),X("#ffe6a4"),X("#ffe6a4")],(0,0),glow=.55)
    if FAR==2: return
    for s in (-1,1): strip(M,V(x+s*(w+.05),y-h-.1,z-.09),V(x+s*(w+.05),y+h+.1,z-.09),NF,.13,CRM,PNT); strip(M,V(x-w-.12,y+s*(h+.05),z-.10),V(x+w+.12,y+s*(h+.05),z-.10),NF,.13,CRM,PNT)
    if FAR: return
    strip(M,V(x,y-h,z-.07),V(x,y+h,z-.07),NF,.05,CRM*.95,PNT); strip(M,V(x-w,y+.04,z-.07),V(x+w,y+.04,z-.07),NF,.05,CRM*.95,PNT)
    lump(M,(x,y-h-.05,z-.17),V(w*1.12,.09,.13),lambda p,d: snowcol(p,d),rng,0,.08)
    if shutters:
        for s in (-1,1):
            a,b=x+s*(w+.14),x+s*(w+.14+w*.95); c=col*rng.uniform(.95,1.08); face(M,[V(a,y-h,z-.10),V(b,y-h,z-.17),V(b,y+h,z-.17),V(a,y+h,z-.10)],NF,[c*.8,c*.8,c*1.08,c*1.08],PNT,both=True); m=(a+b)/2
            face(M,[V(m-.07,y,z-.165),V(m,y-.13,z-.165),V(m+.07,y,z-.165),V(m,y+.13,z-.165)],NF,OCH,PNT)
def round_top_door(M,rng,x,z,w=.62,h=2.05,col=OCH,frame=CRM,emblem=0):
    """a thick door with a round head, painted; iron straps; a frame with small painted lights"""
    D=arch(w,h,8 if not FAR else 5,.45,.6); F=arch(w+.2,h+.2,8 if not FAR else 5,.45,.6)
    face(M,[V(x+a,b,z-.10) for a,b in D],NF,[mix(col*.62,col*1.08,b/h) for a,b in D],BRD)
    for i in range(len(D)-1): a,b,c,d=D[i],D[i+1],F[i+1],F[i]; face(M,[V(x+a[0],a[1],z-.15),V(x+b[0],b[1],z-.15),V(x+c[0],c[1],z-.15),V(x+d[0],d[1],z-.15)],NF,frame,PNT); face(M,[V(x+a[0],a[1],z-.15),V(x+b[0],b[1],z-.15),V(x+b[0],b[1],z-.08),V(x+a[0],a[1],z-.08)],norm(V(-(a[0]+b[0])/2,-(a[1]+b[1])/2+h*.4,0)),frame*.7,PNT)
    if FAR: return
    for i in range(1,5): u=-w+2*w*i/5; strip(M,V(x+u,.03,z-.115),V(x+u,h*.93,z-.115),NF,.02,col*.4,BRD)
    for y in (.42,h*.66): strip(M,V(x-w*.95,y,z-.125),V(x+w*.55,y,z-.125),NF,.09,IRONG[0]*1.3,(-.3,1.)); face(M,[V(x+w*.55,y-.09,z-.125),V(x+w*.78,y,z-.125),V(x+w*.55,y+.09,z-.125)],NF,IRONG[0]*1.3,(-.3,1.))
    disc_(M,(x+w*.62,h*.45,z-.14),.075,IRONG[1],6)
    if emblem==1:   # a sun
        disc_(M,(x,h*.78,z-.13),.17,RDP,8); [face(M,[V(x+np.cos(a-.2)*.2,h*.78+np.sin(a-.2)*.2,z-.13),V(x+np.cos(a+.2)*.2,h*.78+np.sin(a+.2)*.2,z-.13),V(x+np.cos(a)*.31,h*.78+np.sin(a)*.31,z-.13)],NF,RDP,PNT) for a in np.linspace(0,TWO,9)[:-1]]
    if emblem==2:   # a hare's print
        [disc_(M,(x+u,h*.74+v,z-.13),r,CRM,7) for u,v,r in ((0,0,.13),(-.13,.17,.06),(0,.23,.065),(.13,.17,.06))]
    obox(M,(x,.0,z-.75),(w+.45,.09,.55),mix(*STN,.75),paint=STP); lump(M,(x-w-.5,.05,z-.8),V(.35,.18,.4),lambda p,d: snowcol(p,d),rng,0,.1); lump(M,(x+w+.55,.04,z-.6),V(.3,.2,.4),lambda p,d: snowcol(p,d),rng,0,.1)

def carved(M,rng,p,h=3.2,r=.24,who=("owl","hare"),cap=True):
    """a post carved into beasts sitting one on the other, painted; they look towards -Z"""
    p=V(*p); k=8 if not FAR else 5; m=len(who); H=h/m
    for j,b in enumerate(who):
        y0=j*H; base={"owl":X("#a87a4a"),"hare":CRM*.97,"bear":X("#7a4e38"),"seal":BLU,"fox":RDP}[b]; prof=((0,.92),(.10,1.0),(.42,1.02),(.52,.86),(.62,1.04),(.88,1.0),(1.,.86)) if not FAR else ((0,1.),(1.,1.))
        for (t0,a0),(t1,a1) in zip(prof,prof[1:]):
            for i in range(k):
                a,c=i*TWO/k+.39,(i+1)*TWO/k+.39; mm=(a+c)/2; cc=base*(.88+.2*t1)*(1.12 if .4<t1<.6 else 1.); belly=t1<.5 and np.sin(mm)<-.6
                if belly and not FAR: cc=mix(base,CRM,.65)
                face(M,[p+V(np.cos(q)*r*s,y0+H*t,np.sin(q)*r*s) for q,s,t in ((a,a0,t0),(c,a0,t0),(c,a1,t1),(a,a1,t1))],V(np.cos(mm),0,np.sin(mm)),cc,PNT)
        if FAR: continue
        y=y0+H*.76; z=-r*1.02
        for s in (-1,1):
            big=.13 if b=="owl" else .075; disc_(M,p+V(s*r*.42,y,z-.005),big*r/.24,CRM if b!="hare" else X("#d8a8a0"),8); disc_(M,p+V(s*r*.42,y,z-.02),big*.55*r/.24,X("#2a2228"),6)
        q=p+V(0,y-H*.10,z)
        if b=="owl":
            for n_,A_ in ((V(-1,.2,-1),-.06),(V(1,.2,-1),.06)): face(M,[q+V(0,.09,-.02),q+V(A_,.03,-.01),q+V(0,-.10,-.12)],norm(n_),OCH,PNT)
            for s in (-1,1): face(M,[p+V(s*r*.35,y0+H*.93,-r*.7),p+V(s*r*.95,y0+H*.86,-r*.4),p+V(s*r*1.05,y0+H*1.10,-r*.6)],norm(V(s*.3,.2,-1)),base*.8,PNT,both=True); [strip(M,p+V(s*r*(.35+.2*w_),y0+H*(.18+.09*w_),z*.93),p+V(s*r*(.75+.05*w_),y0+H*(.24+.09*w_),z*.72),norm(V(s*.4,0,-1)),.03,base*.6,PNT) for w_ in range(3)]
        else:
            obox(M,q+V(0,-.01,-.03),(r*.34,r*.24,.09),mix(base,CRM,.6),paint=PNT); obox(M,q+V(0,.03,-.13),(r*.13,r*.10,.025),X("#2a2228"),paint=PNT)
            if b=="hare": [face(M,[p+V(s*r*.62,y0+H*.94,-r*.3),p+V(s*r*.12,y0+H*.96,-r*.3),p+V(s*r*.30,y0+H*1.34,-r*.15),p+V(s*r*.75,y0+H*1.28,-r*.12)],NF,base,PNT,both=True) for s in (-1,1)] if j==m-1 else None
            elif b!="seal": [lump(M,p+V(s*r*.72,y0+H*.97,-r*.25),r*.34,lambda P,d: base*(.9+.2*d[1]),rng,0,.0) for s in (-1,1)]
            else: [strip(M,q+V(s*.05,-.02,-.10),q+V(s*r*1.0,-.02+.05*w_,-.03),NF,.015,CRM,PNT) for s in (-1,1) for w_ in (-1,1)]
        for i in range(k): a,c=i*TWO/k+.39,(i+1)*TWO/k+.39; face(M,[p+V(np.cos(t)*r*1.06,y0+H*yy,np.sin(t)*r*1.06) for t,yy in ((a,.50),(c,.50),(c,.56),(a,.56))],V(np.cos((a+c)/2),0,np.sin((a+c)/2)),(OCH,RDP,BLU)[j%3],PNT)
    if cap: lump(M,p+V(0,h+.05,0),V(r*1.35,r*.72,r*1.35),lambda P,d: snowcol(P,d),rng,0 if FAR else 1,.08) if who[-1]!="hare" or FAR else lump(M,p+V(0,h+.02,r*.2),V(r*.9,r*.4,r*.7),lambda P,d: snowcol(P,d),rng,0,.08)

def horn_lamp(M,p,s=1.):
    """a lantern of thin horn with a snow cap"""
    p=V(*p); k=6; prof=((-.24,.55),(-.12,1.),(.14,.92),(.24,.5))
    for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
        for i in range(k): a,b=i*TWO/k,(i+1)*TWO/k; R=.17*s; face(M,[p+V(np.cos(t)*R*r,y*s,np.sin(t)*R*r) for t,r,y in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))],norm(V(np.cos((a+b)/2),(r0-r1),np.sin((a+b)/2))),LITE if y0<.0 else X("#fff0c4"),(0,0),glow=.7)
    lump(M,p+V(0,.27*s,0),V(.17*s,.09*s,.17*s),lambda P,d: SN,np.random.default_rng(1),0,.06)
    if FAR: return
    for y,r in ((-.12,1.04),(.14,.97)):
        for i in range(k): a,b=i*TWO/k,(i+1)*TWO/k; strip(M,p+V(np.cos(a)*.175*s*r,y*s,np.sin(a)*.175*s*r),p+V(np.cos(b)*.175*s*r,y*s,np.sin(b)*.175*s*r),V(np.cos((a+b)/2),0,np.sin((a+b)/2)),.035*s,RDP,PNT)
def pipe(M,rng,x,z,y0,y1,r=.17):
    """a stove pipe with a hat"""
    rod(M,(x,y0,z),(x,y1,z),r,r,IRONG[0]*1.4,7,paint=(-.3,1.)); rod(M,(x,y1,z),(x,y1+.08,z),r*1.25,r*1.25,IRONG[1],7,paint=(-.3,1.)); rod(M,(x,y1+.2,z),(x,y1+.42,z),r*1.8,r*.2,IRONG[0]*1.6,7,paint=(-.3,1.)); lump(M,(x,y0+.05,z),V(r*2.3,r*1.1,r*2.3),lambda P,d: snowcol(P,d),rng,0,.1)

# ---------------- lodges
def front(M,rng,A,z,cx=0.,col=RDP,teeth=0,band=CRM,tooth=BLU):
    boards(M,rng,A,z,col,cx); bow(M,rng,A,z,.86,.985,band,tooth,teeth,cx)
def hold_lodge_a(M,rng):
    """the small lodge: one round red front, everything else is under the snow"""
    A=den(M,rng,2.5,3.35,-2.9,2.6); front(M,rng,A,-2.9,teeth=17)
    round_top_door(M,rng,-.55,-2.9,.58,1.95,OCH,CRM,1); warm_window(M,rng,.95,1.3,-2.9,.32,.36); disc_(M,(0,2.58,-2.98),.27,LITE,8,glow=.55); bow(M,rng,arch(.27,.27,8,1,1)+np.array([0,0]),-2.98,0.,0.,CRM) if False else None
    if not FAR: [strip(M,V(np.cos(a)*.31,2.58+np.sin(a)*.31,-3.0),V(np.cos(b)*.31,2.58+np.sin(b)*.31,-3.0),NF,.09,CRM,PNT) for a,b in zip(np.linspace(0,TWO,9),np.linspace(0,TWO,9)[1:])]; strip(M,(-.27,2.58,-3.0),(.27,2.58,-3.0),NF,.04,CRM,PNT); strip(M,(0,2.31,-3.0),(0,2.85,-3.0),NF,.04,CRM,PNT)
    carved(M,rng,(2.35,0,-3.55),2.5,.23,("bear","owl")); pipe(M,rng,1.1,.6,3.3,4.65); horn_lamp(M,(-1.62,1.75,-3.2),.95); beam(M,[V(-1.62,2.15,-2.9),V(-1.62,2.2,-3.25)],.08,IRONG[0],rng,paint=(-.3,1.)); [obox(M,(1.6+.0*i,.12+.17*i,-3.25),(.42-.04*i,.085,.10),mix(*PINE,.8),paint=BOARD) for i in range(3)] if not FAR else None

def hold_lodge_b(M,rng):
    """the long lodge: a loft behind a gallery, twice as deep, a side den with its own little door"""
    A=den(M,rng,3.3,4.9,-4.2,4.6,.5,skirt=.9); front(M,rng,A,-4.2,col=X("#a8382c"),teeth=23,tooth=GRN)
    round_top_door(M,rng,0,-4.2,.72,2.2,BLU,CRM,2)
    for s in (-1,1): warm_window(M,rng,s*1.75,1.35,-4.2,.36,.4,GRN)
    # the gallery under the loft window
    obox(M,(0,2.72,-4.62),(2.35,.07,.42),mix(*PINE,.7),paint=BOARD); warm_window(M,rng,0,3.62,-4.2,.46,.42,OCH)
    for x in (-2.3,2.3): beam(M,[V(x,-.1,-4.95),V(x,2.7,-4.95)],.17,mix(*PINE,.4),rng)
    if FAR<2: beam(M,[V(-2.4,3.42,-5.0),V(2.4,3.42,-5.0)],.11,CRM,rng,paint=PNT); obox(M,(0,3.52,-5.0),(2.42,.06,.10),SN,paint=SNP)
    if not FAR:
        for i in range(14): x=-2.2+4.4*(i+.5)/14; c=(RDP,CRM,OCH,CRM)[i%4]; face(M,[V(x-.11,2.79,-5.0),V(x+.11,2.79,-5.0),V(x+.11,3.38,-5.0),V(x-.11,3.38,-5.0)],NF,c,PNT,both=True)
        for x in (-1.2,1.2): horn_lamp(M,(x,2.28,-4.75),.95); rope(M,[(x,2.66,-4.75),(x,2.5,-4.75)],.02,IRONG[0])
    # the side den
    with turned(M,-np.pi/2,(3.4,0,1.2)):
        B=den(M,rng,1.25,2.1,-1.35,.4,.32,skirt=.45,back=False); boards(M,rng,B,-1.35,OCH*.95); bow(M,rng,B,-1.35,.84,.99,CRM,RDP,9); round_top_door(M,rng,0,-1.35,.46,1.55,GRN,CRM)
    pipe(M,rng,-1.4,1.8,4.7,6.4,.2); carved(M,rng,(-3.35,0,-4.9),3.4,.27,("seal","bear","owl")); carved(M,rng,(3.35,0,-4.9),3.0,.27,("fox","hare"))

def hold_lodge_c(M,rng):
    """two dens grown into one: a round one for sleeping, a small one that is all kitchen"""
    A=den(M,rng,2.2,3.0,-2.4,2.6,.42,-1.55); boards(M,rng,A,-2.4,X("#2f6a86"),-1.55); bow(M,rng,A,-2.4,.85,.985,CRM,RDP,15,-1.55)
    B=den(M,rng,1.6,2.25,-3.2,1.6,.36,1.75,skirt=.6); boards(M,rng,B,-3.2,RDP,1.75); bow(M,rng,B,-3.2,.84,.985,CRM,BLU,12,1.75)
    round_top_door(M,rng,1.45,-3.2,.52,1.75,OCH,CRM,1); warm_window(M,rng,2.55,1.0,-3.2,.22,.26,BLU,False); warm_window(M,rng,-2.1,1.3,-2.4,.34,.38,OCH); disc_(M,(-1.55,2.35,-2.5),.2,LITE,8,glow=.55)
    pipe(M,rng,1.9,-.6,2.3,3.9,.19); carved(M,rng,(-3.9,0,-3.0),2.3,.23,("seal","hare")); horn_lamp(M,(.35,1.55,-3.55),.9); beam(M,[V(.35,1.95,-3.2),V(.35,2.0,-3.6)],.08,IRONG[0],rng,paint=(-.3,1.))
    if not FAR:
        for i in range(9): x=-.72+.2*(i%5)+.1*(i//5); y=.13+.19*(i//5); rod(M,(x-.35,y,-2.95),(x-.35,y,-2.5),.10,.10,mix(*PINE,rng.uniform(.3,.9)),6,paint=BOARD)

def hold_hall(M,rng):
    """the old wardens' hall: a front three men high, doors wide enough for a beast, four carved posts, long banners"""
    A=den(M,rng,5.2,7.2,-6.2,7.0,.65,skirt=1.3); front(M,rng,A,-6.2,col=X("#a8382c"),teeth=31,tooth=BLU); bow(M,rng,A,-6.2,.70,.745,OCH,d=.07)
    # the double door
    D=arch(1.65,3.5,10 if not FAR else 6,.45,.6); F=arch(1.95,3.82,10 if not FAR else 6,.45,.6)
    face(M,[V(a,b,-6.32) for a,b in D],NF,[mix(BLU*.6,BLU*1.1,b/3.5) for a,b in D],BRD)
    for i in range(len(D)-1): a,b,c,d=D[i],D[i+1],F[i+1],F[i]; face(M,[V(a[0],a[1],-6.42),V(b[0],b[1],-6.42),V(c[0],c[1],-6.42),V(d[0],d[1],-6.42)],NF,CRM,PNT); face(M,[V(a[0],a[1],-6.42),V(b[0],b[1],-6.42),V(b[0],b[1],-6.3),V(a[0],a[1],-6.3)],norm(V(-(a[0]+b[0]),1.4-(a[1]+b[1])*.5,0)),CRM*.7,PNT)
    if FAR<2: strip(M,(0,.05,-6.35),(0,3.45,-6.35),NF,.07,BLU*.4,BRD)
    if not FAR:
        for s in (-1,1):
            for y in (.6,2.35): strip(M,(s*1.6,y,-6.36),(s*.35,y,-6.36),NF,.14,IRONG[0]*1.4,(-.3,1.)); disc_(M,(s*.35,y,-6.37),.16,IRONG[0]*1.4,8,paint=(-.3,1.))
            disc_(M,(s*.28,1.5,-6.4),.13,OCH,8); disc_(M,(s*.85,2.95,-6.36),.26,OCH,8); disc_(M,(s*.85,2.95,-6.37),.13,RDP,8)
    # a sun of lamps over it: the round window
    disc_(M,(0,5.0,-6.32),.78,X("#ffdc94"),12,glow=.6)
    n=12 if not FAR else 6
    for i in range(n):
        a,b=i*TWO/n,(i+1)*TWO/n; c=V(0,5.0,-6.36); f=lambda t,q,d=0.: c+V(np.cos(t)*q,np.sin(t)*q,-d); face(M,[f(a,.76),f(b,.76),f(b,.98),f(a,.98)],NF,CRM,PNT)
        if not FAR: face(M,[f(a+.06,1.02),f(b-.06,1.02),f((a+b)/2,1.42 if i%2 else 1.25)],NF,OCH if i%2 else RDP*1.15,PNT); strip(M,c+V(0,0,-.01),f(a,.78,.01),NF,.05,CRM*.9,PNT) if i%2==0 else None
    for s in (-1,1): warm_window(M,rng,s*2.95,1.7,-6.2,.42,.5,OCH)
    # banners with a print on them
    for s,c in ((-1,RDP*1.1),(1,GRN)):
        x=s*2.95; face(M,[V(x-.42,4.7,-6.42),V(x+.42,4.7,-6.42),V(x+.42,2.95,-6.46),V(x,2.65,-6.46),V(x-.42,2.95,-6.46)],NF,[c*1.1,c*1.1,c*.85,c*.8,c*.85],CL); 
        if not FAR: beam(M,[V(x-.55,4.72,-6.42),V(x+.55,4.72,-6.42)],.08,mix(*PINE,.8),rng); [disc_(M,(x+u,3.75+v,-6.47),r,CRM,7) for u,v,r in ((0,0,.17),(-.17,.23,.08),(0,.31,.085),(.17,.23,.08))]
    for x,h,who in ((-2.35,4.6,("bear","seal","owl")),(2.35,4.6,("bear","fox","owl")),(-5.2,3.9,("seal","bear","hare")),(5.2,3.9,("fox","owl","hare"))): carved(M,rng,(x,0,-7.3 if abs(x)<3 else -6.9),h,.36,who)
    beam(M,[V(-2.7,4.62,-7.3),V(2.7,4.62,-7.3)],.26,mix(*PINE,.4),rng); obox(M,(0,4.83,-7.3),(2.6,.09,.2),SN,paint=SNP)
    for x in (-1.2,0,1.2): horn_lamp(M,(x,4.0,-7.3),1.35); rope(M,[(x,4.55,-7.3),(x,4.3,-7.3)],.025,IRONG[0]) if not FAR else None
    pipe(M,rng,-2.2,1.5,6.7,9.1,.27); pipe(M,rng,2.0,4.0,6.7,8.7,.24); obox(M,(0,.02,-7.5),(2.3,.11,1.0),mix(*STN,.75),paint=STP)

# ---------------- walls, ways, lights
def hold_fence(M,rng):
    """4 m of drift fence: birch poles leaning on each other, a long roll of snow along the top; joins end to end"""
    for i in range(9 if not FAR else 3):
        x=-1.9+3.8*i/(8 if not FAR else 2); s=1 if i%2 else -1; beam(M,[V(x-.22*s,-.2,.12*s),V(x+.12*s,1.45,-.05*s)],.11 if not FAR else .3,mix(X("#8a7a70"),X("#efe6da"),rng.uniform(.4,1.)),rng,paint=BOARD)
    for y in (.45,1.0): beam(M,[V(-2,y,0),V(2,y,0)],.10,mix(*PINE,.5),rng)
    n=5 if not FAR else 2; quilt(M,[[V(-2+4*i/n,1.36+np.sin(a)*(.24+.03*np.sin(i*1.9+0.)*(0<i<n)),-np.cos(a)*(.24+.02*np.cos(i*2.3))) for i in range(n+1)] for a in np.linspace(-.5,np.pi+.5,6 if not FAR else 4)],snowcol,SNP,lambda p: V(0,1,0))
    for s in (-1,1): quilt(M,[[V(-2+4*i/n,(.42+.10*np.sin(i*1.7+s)*(0<i<n))*(1-t)**1.6-.03,s*(.06+t*(.95+.1*np.sin(i*2.2)*(0<i<n)))) for i in range(n+1)] for t in ((0,.35,.7,1.) if not FAR else (0,1.))],snowcol,SNP,lambda p: V(0,1,0))
def hold_gate(M,rng):
    """two great carved posts, a beam with lamps between them, a row of painted boards; clear width 4.2 m"""
    for s in (-1,1): carved(M,rng,(s*2.65,0,0),4.7,.42,("bear","owl") if s<0 else ("seal","owl"),False); carved(M,rng,(s*3.75,0,.1),2.3,.28,("fox","hare") if s<0 else ("bear","hare")); lump(M,(s*2.9,.05,.3),V(1.25,.42,.95),lambda p,d: snowcol(p,d),rng,1 if not FAR else 0,.1)
    beam(M,[V(-3.35,4.85,0),V(0,5.02,0),V(3.35,4.85,0)],.36,mix(*PINE,.4),rng)
    A=arch(1.,1.,8 if not FAR else 4,1,1); 
    for i in range(11 if not FAR else 5): k=11 if not FAR else 5; x=-2.1+4.2*i/(k-1); L=.55+.38*(abs(i-(k-1)/2)/((k-1)/2))**1.5; w=2.05/k; face(M,[V(x-w,4.72,-.12),V(x-w,4.72-L,-.12),V(x,4.72-L-.16,-.12),V(x+w,4.72-L,-.12),V(x+w,4.72,-.12)],NF,(RDP,CRM,BLU,CRM)[i%4],PNT,both=True)
    quilt(M,[[V(-3.4+6.8*i/6,5.02+.16*(1-abs(i-3)/3)+np.sin(a)*.27,-np.cos(a)*.32) for i in range(7)] for a in np.linspace(-.35,np.pi+.35,6 if not FAR else 3)],snowcol,SNP,lambda p: V(0,1,0))
    for x in (-1.15,1.15): horn_lamp(M,(x,3.45,0),1.3); rope(M,[(x,4.7,0),(x,3.72,0)],.022,IRONG[0]) if not FAR else None
def hold_post(M,rng):
    """a way post of three beasts with a drift at its foot"""
    carved(M,rng,(0,0,0),3.5,.32,("bear","seal","owl")); lump(M,(.1,.0,.15),V(.85,.28,.75),lambda p,d: snowcol(p,d),rng,1,.12)
def hold_lamp(M,rng):
    """a crooked birch with a horn lantern on its arm"""
    beam(M,[V(0,-.1,0),V(.06,1.2,.02),V(-.03,2.35,0)],.15,X("#e8ded0"),rng,paint=BOARD); beam(M,[V(-.02,2.1,0),V(0,2.32,-.32),V(0,2.25,-.58)],.10,X("#d8ccbc"),rng,paint=BOARD); horn_lamp(M,(0,1.82,-.55),1.25); rope(M,[(0,2.25,-.55),(0,2.08,-.55)],.02,IRONG[0])
    lump(M,(-.02,2.42,.0),V(.17,.12,.17),lambda p,d: SN,rng,0,.08); lump(M,(0,.0,.05),V(.5,.22,.5),lambda p,d: snowcol(p,d),rng,1,.12)
    for y in (.5,.85,1.3,1.7): strip(M,(-.08,y,-.10),(.07,y+.03,-.10),NF,.035,X("#5a4a48"),PNT)
def hold_glow(M,rng):
    """a snow lantern: balls of snow piled into a hollow cone with a light inside"""
    lump(M,(0,.32,0),V(.34,.42,.34),lambda p,d: mix(X("#ff9a3a"),LITE,.5+.5*d[1]),rng,0,.0,glow=.85)
    for j,(n,r,y) in enumerate(((9,.52,.13),(7,.40,.35),(5,.27,.55),(3,.14,.73),(1,.0,.88))):
        for i in range(n): a=i*TWO/n+j*.4; o=V(np.cos(a),0,np.sin(a)); lump(M,V(0,y,0)+o*r,.155,lambda p,d,o=o: mix(snowcol(p,d),X("#ffd9a0"),.55*max(0,-np.dot(d,o))),rng,0,.07)
def hold_spring(M,rng,R=3.1,small=False):
    """a hot pool among round stones: milky blue-green water, snow on the stones, a plank step to sit on"""
    n=18 if not small else 12; f=lambda a: R*(1+.10*np.sin(2*a+.6)+.06*np.sin(3*a+2)); E=[V(np.cos(a)*f(a),.17,np.sin(a)*f(a)) for a in np.linspace(0,TWO,n+1)]
    deep,mid,rim_=X("#2f9fb0"),X("#66d2cc"),X("#c8f4e6"); inner=[V(p[0]*.55,.17,p[2]*.55) for p in E]
    for i in range(n): face(M,[V(0,.17,0),inner[i],inner[i+1]],V(0,1,0),[deep,mid,mid],(0,0),glow=.22); face(M,[inner[i],E[i],E[i+1],inner[i+1]],V(0,1,0),[mid,rim_,rim_,mid],(0,0),glow=.18)
    for i in range(7 if not small else 3): a=i*2.4; r=R*.22*np.sqrt(i+.5); [strip(M,V(np.cos(a)*r+np.cos(t)*.3,.185,np.sin(a)*r+np.sin(t)*.22),V(np.cos(a)*r+np.cos(t+.7)*.3,.185,np.sin(a)*r+np.sin(t+.7)*.22),V(0,1,0),.03,X("#effff8"),(0,0)) for t in np.linspace(0,TWO*.6,5)]
    k=15 if not small else 10
    for i in range(k):
        a=i*TWO/k+rng.uniform(-.06,.06)
        if not small and abs(np.sin((a+np.pi/2)/2))<.13: continue      # the way in, in front
        r=f(a)+.22; z=rng.uniform(.36,.58)*(R/3.1)**.4; lump(M,(np.cos(a)*r,z*.30,np.sin(a)*r),V(z,z*.72,z),lambda p,d: mix(*STN,np.clip(.4+.4*d[1],0,1)),rng,1,.12); lump(M,(np.cos(a)*r*1.03,z*.30+z*.52,np.sin(a)*r*1.03),V(z*.78,z*.30,z*.78),lambda p,d: snowcol(p,d),rng,0,.10)
    if not small:
        for i in range(4): obox(M,(-.6+.4*i,.27,-f(-np.pi/2)-.02),(.18,.045,.62),mix(*PINE,rng.uniform(.5,.9)),paint=BOARD)
        for a in (.5,2.4): obox(M,(np.cos(a)*(R+.55),.42,np.sin(a)*(R+.55)),(.5,.05,.2),mix(*PINE,.8),yaw=-a+np.pi/2,paint=BOARD)
        x,z=np.cos(.5)*(R+.6),np.sin(.5)*(R+.6); obox(M,(x,.52,z),(.24,.06,.17),RDP,yaw=1.1,paint=CL); obox(M,(x,.63,z),(.22,.05,.16),CRM,yaw=1.0,paint=CL)
def hold_pool(M,rng):
    """the lower pool, for the beasts"""
    hold_spring(M,rng,1.7,True)

# ---------------- things people work with
def pelt(M,rng,c,w,h,col,yaw=0.,lean=0.):
    """a hide stretched flat: four legs, a neck, paler in the middle"""
    P=[(0,1.05),(.28,.98),(.62,1.02),(.98,1.12),(.72,.70),(.62,.30),(.68,-.25),(.95,-.72),(.55,-.62),(.25,-.70),(0,-.92),(-.25,-.70),(-.55,-.62),(-.95,-.72),(-.68,-.25),(-.62,.30),(-.72,.70),(-.98,1.12),(-.62,1.02),(-.28,.98)]
    with turned(M,yaw,c):
        q=[V(x*w,y*h,-lean*y*h) for x,y in P]; o=V(0,.1*h,-.02)
        for i in range(len(q)): a,b=q[i],q[(i+1)%len(q)]; face(M,[a,b,o],NF,[col*.72,col*.72,mix(col,CRM,.4)],CL); face(M,[a,b,o+V(0,0,.05)],V(0,0,1),mix(col,CRM,.65),CL)
def hold_furs(M,rng):
    """the furrier's corner: hides laced into frames, cloaks on a bar, a heap of finished furs on a sledge"""
    for x,yw,c,w in ((-1.25,.18,FURC[0],.52),(.2,-.08,FURC[3],.56)):
        with turned(M,yw,(x,0,.25)):
            for s in (-1,1): beam(M,[V(s*.82,-.05,.05),V(s*.78,2.1,.32)],.09,mix(*PINE,.6),rng)
            for y,z in ((.35,.10),(1.95,.30)): beam(M,[V(-.95,y,z),V(.95,y,z)],.08,mix(*PINE,.75),rng)
        pelt(M,rng,V(x,1.12,.18),w,.66,c,yw,-.12)
        for i in range(10): a=i*TWO/10; p=V(np.cos(a)*w*.9,1.12+np.sin(a)*.62,.17); q_=V(np.cos(a)*.80,1.12+np.sin(a)*.82,.20); R=rot(yw); rope(M,[R@p+V(x,0,0),R@q_+V(x,0,0)],.012,CRM)
    for s in (1.25,2.55): beam(M,[V(s,-.05,-.1),V(s,1.85,-.1)],.10,mix(*PINE,.4),rng)
    beam(M,[V(1.1,1.82,-.1),V(2.7,1.82,-.1)],.09,mix(*PINE,.7),rng)
    for x,c in ((1.55,X("#8a3a34")),(2.0,FURC[2]),(2.4,BLU)):
        for i in range(6): a,b=i*TWO/6,(i+1)*TWO/6; f=lambda t,r,y: V(x+np.cos(t)*r*.8,y,-.1+np.sin(t)*r); m=norm(V(np.cos((a+b)/2),.25,np.sin((a+b)/2))); face(M,[f(a,.24,.62),f(b,.24,.62),f(b,.13,1.6),f(a,.13,1.6)],m,[c*.75,c*.75,c*1.1,c*1.1],CL); face(M,[f(a,.20,1.50),f(b,.20,1.50),f(b,.12,1.76),f(a,.12,1.76)],m,mix(FURC[1],CRM,.5),CL); face(M,[f(a,.27,.55),f(b,.27,.55),f(b,.24,.70),f(a,.24,.70)],m,mix(FURC[1],CRM,.5),CL)
    lump(M,(-.5,.02,-.75),V(1.6,.14,.7),lambda p,d: snowcol(p,d),rng,1,.12)
    for i,c in enumerate((FURC[0],FURC[1],FURC[3])): lump(M,(-.55,.28+.15*i,-.8),V(.52-.06*i,.13,.36-.03*i),lambda p,d,c=c: c*(.85+.25*d[1]),rng,1,.08)
def hold_stove(M,rng):
    """the soup corner: a fat clay stove under a snowed roof, a black pot, a bench, a stack of split wood"""
    for (x,z),h in (((-1.7,.8),2.75),((1.7,.8),2.75),((-1.7,-1.0),2.25),((1.7,-1.0),2.25)): beam(M,[V(x,-.1,z),V(x,h,z)],.15,mix(*PINE,.45),rng)
    obox(M,(0,2.55,-.1),(2.0,.05,1.3),mix(*PINE,.6),pitch=-.26,paint=BOARD); quilt(M,[[V(-2.1+4.2*i/5,2.72+.26*t+.13*np.sin(np.pi*(j+.25)/5.5)+.05*np.sin(i*2.+j),-1.45+2.7*t) for i in range(6)] for j,t in enumerate(np.linspace(0,1,6))],snowcol,SNP,lambda p: V(0,1,0)); [icicle(M,(x,2.52,-1.42),rng.uniform(.12,.36)) for x in np.linspace(-1.9,1.9,14)]
    prof=((0,.72),(.35,.78),(.8,.72),(1.0,.62)); 
    for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
        for i in range(10): a,b=i*TWO/10,(i+1)*TWO/10; c=mix(CRM,X("#d8b48c"),rng.uniform(.0,.5)); face(M,[V(np.cos(t)*r,y,.25+np.sin(t)*r) for t,r,y in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))],V(np.cos((a+b)/2),.1,np.sin((a+b)/2)),c,CLAYP_)
    for i in range(10): a,b=i*TWO/10,(i+1)*TWO/10; face(M,[V(np.cos(t)*.79,y,.25+np.sin(t)*.79) for t,y in ((a,.36),(b,.36),(b,.48),(a,.48))],V(np.cos((a+b)/2),0,np.sin((a+b)/2)),RDP if i%2 else BLU,PNT)
    face(M,[V(np.cos(i*TWO/10)*.62,1.0,.25+np.sin(i*TWO/10)*.62) for i in range(10)],V(0,1,0),IRONG[0]*1.3,(-.3,1.))
    A=arch(.24,.34,6,.6,.7); face(M,[V(a,.12+b,-.53) for a,b in A],NF,[X("#ff8a2a"),HOTY,HOTY,HOTY,HOTY,HOTY,X("#ff8a2a")],(0,0),glow=.8)
    for (y0,r0),(y1,r1) in (((1.02,.30),(1.15,.42)),((1.15,.42),(1.42,.40)),((1.42,.40),(1.47,.46))):
        for i in range(9): a,b=i*TWO/9,(i+1)*TWO/9; face(M,[V(np.cos(t)*r,y,.2+np.sin(t)*r) for t,r,y in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))],norm(V(np.cos((a+b)/2),-.2,np.sin((a+b)/2))),IRONG[0]*1.5,(-.3,1.))
    face(M,[V(np.cos(i*TWO/9)*.42,1.43,.2+np.sin(i*TWO/9)*.42) for i in range(9)],V(0,1,0),X("#d8862e"),(0,0)); rod(M,(.1,1.3,.1),(.42,1.95,-.1),.025,.03,mix(*PINE,.9),5,paint=BOARD)
    rod(M,(.0,1.0,.75),(.0,3.45,.85),.12,.12,IRONG[0]*1.4,7,paint=(-.3,1.)); rod(M,(0,3.5,.85),(0,3.68,.85),.22,.03,IRONG[0]*1.6,7,paint=(-.3,1.))
    obox(M,(1.15,.42,-.55),(.42,.05,.17),mix(*PINE,.85),yaw=.2,paint=BOARD); [obox(M,(1.15+s*.3,.19,-.55),(.06,.2,.14),mix(*PINE,.5),yaw=.2,paint=BOARD) for s in (-1,1)]
    for j in range(4):
        for i in range(5-j%2): rod(M,(-1.55+.02*j,.11+.18*j,-.65+.23*i+.1*(j%2)),(-1.0,.11+.18*j,-.65+.23*i+.1*(j%2)),.10,.10,mix(*PINE,rng.uniform(.3,1.)),6,paint=BOARD)
def hold_den(M,rng):
    """a warm hollow for beasts: a low den open to the front, deep in straw, a trough, a painted board with a print"""
    A=den(M,rng,1.7,2.0,-1.0,1.4,.36,skirt=.6); face(M,[V(x*.97,y*.97-.05,.55) for x,y in A],NF,[mix(X("#3a2a28"),X("#7a5238"),y/2.) for x,y in A],BRD); bow(M,rng,A,-1.0,.86,.99,CRM,RDP,13)
    for i in range(len(A)-1): a,b=A[i]*.97,A[i+1]*.97; face(M,[V(a[0],a[1],-1.0),V(b[0],b[1],-1.0),V(b[0],b[1],.55),V(a[0],a[1],.55)],norm(V(-(a[0]+b[0]),1.-(a[1]+b[1])*.6,0)),mix(*PINE,.25),BRD)
    for i in range(9): a=i*2.4; r=.38*np.sqrt(i); lump(M,(np.cos(a)*r,.10,-.3+np.sin(a)*r*.55),V(.42,.2,.34),lambda p,d: X("#e4bc62")*(.82+.28*d[1]),rng,0,.18)
    obox(M,(1.55,.18,-1.55),(.42,.17,.2),mix(*PINE,.6),yaw=.3,paint=BOARD); obox(M,(1.55,.33,-1.55),(.36,.02,.14),X("#5aa8c8"),yaw=.3,paint=(0,0))
def hold_sled(M,rng):
    """a long sledge with curled runners, loaded with furs and a chest"""
    for s in (-1,1): beam(M,[V(s*.42,.62,-1.55),V(s*.42,.30,-1.72),V(s*.42,.06,-1.40),V(s*.42,.05,0),V(s*.42,.07,1.35)],.10,mix(*PINE,.8),rng); [beam(M,[V(s*.42,.06,z),V(s*.38,.42,z)],.07,PINE[0],rng) for z in (-.9,0,.9)]; beam(M,[V(s*.36,.42,1.1),V(s*.36,1.05,1.45)],.08,RDP,rng,paint=PNT)
    for i in range(5): obox(M,(-.36+.18*i,.44,.05),(.08,.03,1.25),mix(*PINE,rng.uniform(.5,1.)),paint=BOARD)
    beam(M,[V(-.42,1.03,1.44),V(.42,1.03,1.44)],.08,RDP,rng,paint=PNT); obox(M,(0,.70,.62),(.36,.22,.30),BLU,paint=PNT); obox(M,(0,.70,.62),(.37,.23,.05),OCH,paint=PNT)
    for i,c in enumerate((FURC[1],FURC[0],FURC[3])): lump(M,(0,.56+.15*i,-.45),V(.40-.04*i,.13,.62-.08*i),lambda p,d,c=c: c*(.85+.25*d[1]),rng,1,.08)
    rope(M,[(-.42,.45,-.15),(-.2,1.02,-.4),(.2,1.02,-.4),(.42,.45,-.15)],.022,HEMP)
def hold_stall(M,rng):
    """a counter under a snowed awning: mittens, boots, candles, jars of berries"""
    for x in (-1.5,1.5):
        for z,h in ((-.8,2.2),(.8,2.65)): beam(M,[V(x,-.1,z),V(x,h,z)],.13,mix(*PINE,.45),rng)
    obox(M,(0,2.45,0),(1.8,.045,1.2),mix(*PINE,.6),pitch=-.27,paint=BOARD); quilt(M,[[V(-1.9+3.8*i/5,2.27+.62*t+.14*np.sin(np.pi*(j+.25)/5.5)+.04*np.sin(i*2.+j),-1.25+2.45*t) for i in range(6)] for j,t in enumerate(np.linspace(0,1,6))],snowcol,SNP,lambda p: V(0,1,0))
    n=9 if not FAR else 3
    for i in range(n): x=-1.75+3.5*(i+.5)/n; w=1.72/n; c=(RDP,CRM)[i%2]; face(M,[V(x-w,2.18,-1.22),V(x+w,2.18,-1.22),V(x+w,1.94,-1.24),V(x,1.82,-1.24),V(x-w,1.94,-1.24)],NF,c,CL,both=True)
    obox(M,(0,.45,-.55),(1.45,.45,.34),RDP*.85,paint=BRD); obox(M,(0,.93,-.58),(1.6,.05,.44),mix(*PINE,.85),paint=BOARD)
    if FAR: return
    for i in range(7): x=-1.2+.4*i; face(M,[V(x-.13,.45,-.905),V(x,.25,-.905),V(x+.13,.45,-.905),V(x,.65,-.905)],NF,(OCH,CRM)[i%2],PNT)
    for x,c in ((-1.25,BLU),(-.95,RDP),(-.62,GRN)): lump(M,(x,1.03,-.62),V(.10,.06,.14),lambda p,d,c=c: c*(.9+.2*d[1]),rng,1,.05); lump(M,(x+.09,1.02,-.55),V(.04,.04,.06),lambda p,d,c=c: c,rng,0,.05); obox(M,(x,1.03,-.46),(.09,.05,.05),CRM,paint=CL)
    for x,h in ((-.2,.26),(-.05,.18),(.1,.32)): rod(M,(x,.98,-.6),(x,.98+h,-.6),.045,.045,CRM,6,paint=(-.2,1.)); lump(M,(x,1.03+h,-.6),V(.025,.06,.025),lambda p,d: LITE,rng,0,0,glow=.9)
    for x,c in ((.45,X("#a82840")),(.75,X("#4a4a9a")),(1.05,X("#d8702e"))): rod(M,(x,.98,-.58),(x,1.2,-.58),.10,.10,c,7,paint=(-.15,1.)); rod(M,(x,1.2,-.58),(x,1.26,-.58),.11,.09,CRM,7,paint=CL)
    horn_lamp(M,(1.5,1.62,-1.0),.9); rope(M,[(1.5,2.1,-.95),(1.5,1.85,-1.0)],.018,IRONG[0])
def hold_wood(M,rng):
    """a long row of split wood under its roll of snow, an axe in the block"""
    for x in (-1.75,1.75): beam(M,[V(x,-.1,0),V(x,1.3,0)],.11,mix(*PINE,.4),rng)
    for j in range(5):
        for i in range(12-j%2):
            x=-1.55+.28*i+.14*(j%2); y=.13+.22*j; c=mix(*PINE,rng.uniform(.3,1.)); disc_(M,(x,y,-.335),.135,mix(c,CRM,.5),6,paint=BOARD); disc_(M,(x,y,-.345),.06,c,5,paint=BOARD)
            if j==4 or i in (0,11-j%2): rod(M,(x,y,-.32),(x,y,.32),.13,.13,c*.8,6,paint=BOARD)
    face(M,[V(-1.68,0,-.29),V(1.68,0,-.29),V(1.68,1.1,-.29),V(-1.68,1.1,-.29)],NF,PINE[0]*.5,BOARD); face(M,[V(-1.68,0,.31),V(1.68,0,.31),V(1.68,1.1,.31),V(-1.68,1.1,.31)],V(0,0,1),mix(*PINE,.3),BOARD)
    quilt(M,[[V(-1.85+3.7*i/6,1.12+np.sin(a)*(.24+.04*np.sin(i*1.9)),-np.cos(a)*(.44+.03*np.cos(i*2.3))) for i in range(7)] for a in np.linspace(-.3,np.pi+.3,6)],snowcol,SNP,lambda p: V(0,1,0))
    rod(M,(1.2,-.05,-1.05),(1.2,.48,-1.05),.27,.25,mix(*PINE,.6),8,paint=BOARD); rod(M,(1.25,.52,-1.02),(1.62,1.05,-.9),.025,.03,PINE[1],5,paint=BOARD); obox(M,(1.2,.58,-1.05),(.14,.09,.025),IRONG[1],yaw=.3,roll=.6,paint=(-.3,1.))
HOTY=X("#ffd060"); CLAYP_=(-.4,.6)

NAMES=("hold_lodge_a","hold_lodge_b","hold_lodge_c","hold_hall","hold_fence","hold_gate","hold_post","hold_lamp","hold_glow","hold_spring","hold_pool","hold_furs","hold_stove","hold_den","hold_sled","hold_stall","hold_wood")
STAND=("hold_lodge_a","hold_lodge_b","hold_lodge_c","hold_hall","hold_fence","hold_gate","hold_stall","hold_den")
