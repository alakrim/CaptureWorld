"""Amberquay, the capital on the coast: warm pale stone below, cream plaster above, terracotta tiles with a
wave ridge, amber glass, deep teal doors and awnings. y=0 is the street. Fronts face -Z."""
from prop_town import *

ASHLAR=(X("#c2ae8c"),X("#e4d4b0")); PLASTER=X("#fae0a8"); TILE=(X("#a8472c"),X("#dc7a44")); QTEAL=X("#15636a"); QTEAL2=X("#2b8a8c")
TRIM=X("#efe2c2"); AMBER=(X("#f0941e"),X("#ffd468")); DARKW=X("#4a3020")
FAR=0   # set by the stand-in pass
SP=(-.45,1.); TP=(-.5,.3)

WALLS=lambda x0,x1,z0,z1: {"f":((x0,z0),(x1,z0),(0,0,-1)),"b":((x1,z1),(x0,z1),(0,0,1)),"l":((x0,z1),(x0,z0),(-1,0,0)),"r":((x1,z0),(x1,z1),(1,0,0))}

def ashlar(M,rng,x0,x1,z0,z1,y0,y1,sides="fblr",bh=.42):
    """coursed blocks with softened edges, in broad warm tones; a moulded band on top"""
    for k in sides:
        (ax,az),(bx,bz),n=WALLS(x0,x1,z0,z1)[k]; o=V(ax,y0,az); u=V(bx-ax,0,bz-az); n=V(*n); L=np.linalg.norm(u)
        rows=max(1,int(round((y1-y0)/(bh if not FAR else 1.4)))); h=(y1-y0)/rows; dressed=k=="f" 
        if not FAR: face(M,[o,o+u,o+u+V(0,y1-y0,0),o+V(0,y1-y0,0)],n,ASHLAR[0]*.78,SP)
        for r in range(rows):
            s=0.; first=True
            while s<L-.02:
                w=(rng.uniform(.55,.95)*(1 if dressed else 1.35) if not FAR else rng.uniform(1.6,2.6))*(.55 if first and r%2 else 1); first=False
                e=min(L,s+w)
                if L-e<.3: e=L
                c=mix(*ASHLAR,rng.random())*(1-.12*(r==0)); g=.012 if not FAR else 0; y=r*h
                q=[o+u*(s/L+g/L)+V(0,y+g,0),o+u*(e/L-g/L)+V(0,y+g,0),o+u*(e/L-g/L)+V(0,y+h-g,0),o+u*(s/L+g/L)+V(0,y+h-g,0)]
                if FAR or not dressed: face(M,[p+n*.02 for p in q],n,[c*.92,c*.92,c*1.04,c*1.04],SP)
                else:
                    t=u/L
                    inner=[q[0]+t*.05+V(0,.05,0)+n*.05,q[1]-t*.05+V(0,.05,0)+n*.05,q[2]-t*.05-V(0,.05,0)+n*.05,q[3]+t*.05-V(0,.05,0)+n*.05]
                    face(M,inner,n,[c*.93,c*.93,c*1.05,c*1.05],SP)
                    for i,nn in enumerate((V(0,-1,0),t,V(0,1,0),-t)):
                        a,b=i,(i+1)%4; face(M,[q[a],q[b],inner[b],inner[a]],norm(n+nn),c*(1.1 if i==2 else .86 if i==0 else .97),SP)
                s=e
        beam(M,[o+V(0,y1-y0,0)+n*.08-u*(.08/L),o+u*.5+V(0,y1-y0,0)+n*.09,o+u*(1+.08/L)+V(0,y1-y0,0)+n*.08],.17,TRIM,rng,paint=SP)

def plaster(M,rng,x0,x1,z0,z1,y0,y1,col=PLASTER,sides="fblr",quoins=True,cornice=True):
    for k in sides:
        (ax,az),(bx,bz),n=WALLS(x0,x1,z0,z1)[k]; o=V(ax,y0,az); u=V(bx-ax,0,bz-az); n=V(*n); L=np.linalg.norm(u)
        wall_panel(M,o,u,(0,y1-y0,0),n,max(3,int(L*1.2)),4,col,rng,.02)
        if cornice:
            beam(M,[o+V(0,y1-y0-.02,0)+n*.09-u*(.1/L),o+u*(1+.1/L)+V(0,y1-y0-.02,0)+n*.09],.16,TRIM,rng,paint=SP)
    if quoins and FAR<2:
        for x,z in ((x0,z0),(x1,z0),(x0,z1),(x1,z1)):
            k=int((y1-y0)/.34) if not FAR else 2
            for i in range(k):
                y=y0+(i+.5)*(y1-y0)/k; w=.2 if i%2 else .14
                obox(M,(x,y,z),(w,(y1-y0)/k*.45,.34-w),mix(*ASHLAR,.55+.45*rng.random()),paint=SP,skip=((1,-1),(1,1)))

def strip(M,a,b,n,w,col,paint=(-.55,.18)):
    """a thin member as one flat strip on a wall facing n"""
    a,b,n=V(*a),V(*b),V(*n); s=norm(np.cross(b-a,n))*w*.5
    face(M,[a-s,b-s,b+s,a+s],n,col,paint,both=True)

def amber_window(M,rng,c,w,h,normal=NF,shutters=True,sill=True,arch=True):
    """a round-headed window of amber glass in a pale stone frame, teal shutters"""
    c=V(*c); n=V(*normal); t=np.cross(V(0,1,0),n)
    at=lambda a,y,d: c+t*a+V(0,y,0)+n*d
    rise=w*.75 if arch else 0.
    k=6 if not FAR else 2
    head=[(np.cos(a)*w,h-rise+np.sin(a)*rise) for a in np.linspace(0,np.pi,k+1)] if arch else [(w,h),(-w,h)]
    pts=[(-w,-h),(w,-h)]+head
    lo,hi=AMBER
    face(M,[at(a,y,.045) for a,y in pts],n,[mix(lo,hi,smooth(-h,h,y)) for a,y in pts],glow=.45 if FAR<2 else .4)
    if FAR<2:
        outer=[(a*(w+.11)/w,(y+.11 if y>h-rise-.01 else y)) for a,y in head]
        for (a,y),(b,z),(A,Y),(B,Z) in zip(head,head[1:],outer,outer[1:]):
            face(M,[at(a,y,.1),at(A,Y,.1),at(B,Z,.1),at(b,z,.1)],n,TRIM*(.94+.1*rng.random()),SP)
        for s in (-1,1): strip(M,at(s*(w+.055),-h,.105),at(s*(w+.055),h-rise,.105),n,.11,TRIM*.97,SP)
    if not FAR:
        strip(M,at(0,-h,.075),at(0,h,.075),n,.05,DARKW); strip(M,at(-w,-h*.05,.08),at(w,-h*.05,.08),n,.05,DARKW)
    if sill: beam(M,[at(-w-.16,-h-.05,.11),at(w+.16,-h-.05,.11)],.13,TRIM,rng,paint=SP)
    if shutters:
        for s in (-1,1):
            x0,x1=s*(w+.12),s*(w+.12+w*.9); top=h-rise
            face(M,[at(x0,-h,.09),at(x1,-h,.2),at(x1,top,.2),at(x0,top+rise*.5,.09)],n,QTEAL*(1+.12*rng.random()),(-.45,.2),both=True)
            if not FAR:
                for y in (-h*.6,top*.6): strip(M,at(x0,y,.11),at(x1,y,.22),n,.06,QTEAL2)

def teal_door(M,rng,c,w,h,normal=NF,step=True):
    """a double teal door under a round arch of voussoirs, a fanlight of amber above"""
    c=V(*c); n=V(*normal); t=np.cross(V(0,1,0),n)
    at=lambda a,y,d: c+t*a+V(0,y,0)+n*d
    sh=h-w; k=8 if not FAR else 3; ang=np.linspace(0,np.pi,k+1)
    for s in (-1,1):
        col=QTEAL*(1.08 if s>0 else .95)
        face(M,[at(0,0,.09),at(s*w,0,.09),at(s*w,sh,.09),at(0,sh,.09)],n,[col*.75,col*.75,col,col],(-.55,.18))
        if not FAR:
            for y0,y1 in ((.2,sh*.45),(sh*.55,sh-.15)):
                face(M,[at(s*.1,y0,.115),at(s*(w-.1),y0,.115),at(s*(w-.1),y1,.115),at(s*.1,y1,.115)],n,QTEAL2,(-.55,.18))
            lump(M,at(s*.09,sh*.5,.15),.045,lambda p,d: GOLD[1]*(1+.2*d[1]),rng,0,.02)
    face(M,[at(np.cos(a)*w,sh+np.sin(a)*w,.07) for a in ang],n,[AMBER[1] if i%2 else AMBER[0] for i in range(k+1)],glow=.45)
    if not FAR:
        for a in ang[1:-1:2]: beam(M,[at(0,sh,.1),at(np.cos(a)*w,sh+np.sin(a)*w,.1)],.045,DARKW,rng)
        beam(M,[at(-w,sh,.12),at(w,sh,.12)],.1,DARKW,rng)
    for i,(a,b) in enumerate(zip(ang,ang[1:])):
        col=mix(*ASHLAR,.9 if i%2 else .35)*(1.06 if not FAR else 1)
        face(M,[at(np.cos(a)*w,sh+np.sin(a)*w,.14),at(np.cos(a)*(w+.26),sh+np.sin(a)*(w+.26),.14),at(np.cos(b)*(w+.26),sh+np.sin(b)*(w+.26),.14),at(np.cos(b)*w,sh+np.sin(b)*w,.14)],n,col,SP)
    for s in (-1,1): face(M,[at(s*w,0,.14),at(s*(w+.26),0,.14),at(s*(w+.26),sh,.14),at(s*w,sh,.14)],n,mix(*ASHLAR,.7),SP)
    if step:
        for i,(ww,d,y) in enumerate(((w+.45,.55,.07),(w+.25,.3,.18))):
            obox(M,at(0,y,d/2),np.abs(t)*ww+V(0,.075,0)+np.abs(n)*(d/2+.05),mix(*ASHLAR,.4+.3*i),paint=SP,skip=((1,-1),))

def awning(M,rng,c,w,d,drop=.45,normal=NF):
    """striped teal cloth on two iron arms, a scalloped hem"""
    c=V(*c); n=V(*normal); t=np.cross(V(0,1,0),n)
    at=lambda a,y,dd: c+t*a+V(0,y,0)+n*dd
    k=max(3,int(w*2/.42)) if not FAR else 3
    for i in range(k):
        a,b=-w+2*w*i/k,-w+2*w*(i+1)/k; col=QTEAL if i%2==0 else X("#5aa8a2")
        mid=lambda x: at(x,-drop*.35,d*.6)
        face(M,[at(a,0,.02),at(b,0,.02),mid(b),mid(a)],norm(V(0,1,0)+n*.5),col*1.05,both=True)
        face(M,[mid(a),mid(b),at(b,-drop,d),at(a,-drop,d)],norm(V(0,1,0)+n),col*.95,both=True)
        if not FAR: face(M,[at(a,-drop,d),at(b,-drop,d),at((a+b)/2,-drop-.17,d+.02)],n,col*.82,both=True)
    if not FAR:
        for s in (-1,1): beam(M,[at(s*(w-.05),-drop-.35,.02),at(s*(w-.05),-drop,d-.04)],.035,PITCHQ,rng)
PITCHQ=X("#34343a")

def tile_slope(M,rng,pt,width,rows=5,lip=True):
    """barrel tiles: rounded ribs running from ridge to eave, every tile its own fired tone. pt(u,v)"""
    cnt=max(3,int(round(width/(.37 if not FAR else 1.0 if FAR==1 else 2.4))))
    rows=rows if not FAR else (3 if FAR==1 else 1)
    def nrm(u,v):
        a,b=min(max(u,.02),.98),min(max(v,.02),.98)
        n=norm(np.cross(pt(a+.02,b)-pt(a-.02,b),pt(a,b+.02)-pt(a,b-.02))); return n if n[1]>0 else -n
    for i in range(cnt):
        a,b=i/cnt,(i+1)/cnt; m=(a+b)/2; base=rng.random()
        for r in range(rows):
            v0,v1=r/rows,(r+1.02)/rows
            c=mix(*TILE,np.clip(base*.3+rng.random()*.7,0,1))
            if rng.random()<.05: c=mix(c,X("#e8b070"),.5)
            if FAR:
                face(M,[pt(a,v0)+nrm(a,v0)*.04,pt(b,v0)+nrm(b,v0)*.04,pt(b,v1)+nrm(b,v1)*.07,pt(a,v1)+nrm(a,v1)*.07],nrm(m,(v0+v1)/2),[c*.9,c*.9,c*1.06,c*1.06],TP); continue
            h0,h1=.075,.115
            P=[pt(a,v0)+nrm(a,v0)*.01,pt(m,v0)+nrm(m,v0)*h0,pt(b,v0)+nrm(b,v0)*.01,pt(a,v1)+nrm(a,v1)*.04,pt(m,v1)+nrm(m,v1)*h1,pt(b,v1)+nrm(b,v1)*.04]
            side=norm(pt(b,v1)-pt(a,v1)); nm=nrm(m,(v0+v1)/2)
            face(M,[P[0],P[1],P[4],P[3]],norm(nm-side*.6),[c*.72,c*.95,c*1.06,c*.8],TP)
            face(M,[P[1],P[2],P[5],P[4]],norm(nm+side*.6),[c*1.04,c*.8,c*.86,c*1.14],TP)
            if lip and r==rows-1: face(M,[P[3],P[4],P[5],pt(m,v1)-nm*.05],norm(pt(m,1)-pt(m,.9)),c*.55,TP)

def wave_ridge(M,rng,line,h=.3,n=9):
    """the Amberquay ridge: a row of curling waves along the top. line(t) -> point"""
    pts=[line(t) for t in np.linspace(0,1,9)]
    beam(M,pts,.2,TILE[0]*.9,rng,paint=TP)
    d=norm(line(1)-line(0)); side=norm(np.cross(d,V(0,1,0)))
    if FAR==2: n=4
    for i in range(n):
        o=line((i+.5)/n)+V(0,.07,0); w=np.linalg.norm(line(1)-line(0))/n*.62
        curl=[(-1,0),(-.45,.45),(.1,.95),(.55,1.05),(.8,.82),(.62,.62),(.48,.74)] if not FAR else [(-1,0),(.2,1.),(.75,.8)]
        outer=[o+d*(a*w)+V(0,b*h,0) for a,b in curl]
        base=o+d*w*.35
        for p,q in zip(outer,outer[1:]):
            for s in (-1,1): face(M,[base+side*s*.05,p+side*s*.05,q+side*s*.05],side*s,[TILE[0],TILE[1]*1.05,TILE[1]*1.05],TP)
    for t,s in ((0,-1),(1,1)):
        p=line(t)+d*s*.08
        lump(M,p+V(0,.22,0),.14,lambda q,dd: QTEAL2*(1+.25*dd[1]),rng,0,.04)

def tile_roof(M,rng,hx,hz,eave,ridge,rows=5,flare=.14,gable=True,wall=None,wx=None,wz=None):
    """a gable roof with the ridge along x, gently hollow, the eaves kicking up at the corners"""
    def pt(x,v,side):
        k=(x/hx)**2
        y=ridge+(eave-ridge)*v-flare*np.sin(np.pi*v)+.22*(x/hx)**6*v+.12*(k-.5)*(1-v)
        return V(x,y,side*hz*v)
    for side in (-1,1):
        tile_slope(M,rng,lambda u,v,s=side: pt(-hx+2*hx*u,v,s),2*hx,rows)
        if FAR<2:
            for i in range(3):
                a,b=-hx+2*hx*i/3,-hx+2*hx*(i+1)/3
                face(M,[pt(a,0,side)-V(0,.1,0),pt(b,0,side)-V(0,.1,0),pt(b,1,side)-V(0,.08,0),pt(a,1,side)-V(0,.08,0)],V(0,-1,0),DARKW*.8,(-.4,.3))
        for x in (-hx,hx): beam(M,[pt(x*1.01,t,side)+V(0,.06,0) for t in np.linspace(0,1.03,5)],.17,TRIM,rng,paint=SP)
        beam(M,[pt(x,1.02,side)-V(0,.06,0) for x in np.linspace(-hx,hx,5)],.12,DARKW,rng)
    wave_ridge(M,rng,lambda t: pt(-hx+2*hx*t,0,1)+V(0,.08,0),.32,max(5,int(hx*2/.75)))
    if gable:
        wx=hx-.35 if wx is None else wx; wz=hz-.35 if wz is None else wz
        y0=eave if wall is None else wall
        for s in (-1,1):
            apex=ridge-.12
            wall_panel(M,(s*wx,y0,-wz),(0,0,2*wz),(0,apex-y0,0),(s,0,0),8,4,PLASTER*.98,rng,.0,top=lambda t: max(.02,min(1,(pt(0,abs(2*t-1)*wz/hz,1)[1]-.12-y0)/(apex-y0))))
    return pt

def plinth_q(M,rng,hx,hz):
    """a spreading foot of darker stone"""
    for (ax,az),(bx,bz),n in WALLS(-hx,hx,-hz,hz).values():
        a,b,n=V(ax,0,az),V(bx,0,bz),V(*n); u=norm(b-a)
        k=max(1,int(np.linalg.norm(b-a)/(.9 if not FAR else 9)))
        for i in range(k):
            p,q=mix(a,b,i/k)-u*(.16 if i==0 else 0),mix(a,b,(i+1)/k)+u*(.16 if i==k-1 else 0); c=ASHLAR[0]*(.7+.2*rng.random())
            face(M,[p+n*.17,q+n*.17,q+n*.09+V(0,.34,0),p+n*.09+V(0,.34,0)],norm(n+V(0,.25,0)),c,SP)
            face(M,[p+n*.09+V(0,.34,0),q+n*.09+V(0,.34,0),q+V(0,.4,0),p+V(0,.4,0)],norm(n+V(0,1.4,0)),c*1.2,SP)

def chimney_q(M,rng,x,z,y0,y1):
    """a plastered chimney with a little tiled hat"""
    obox(M,(x,(y0+y1)/2,z),(.25,(y1-y0)/2,.25),PLASTER*.93,paint=(-.32,1.),skip=((1,-1),(1,1)))
    obox(M,(x,y1,z),(.33,.07,.33),mix(*ASHLAR,.6),paint=SP)
    for s in (-1,1):
        face(M,[V(x-.36,y1+.22,z+s*.36),V(x+.36,y1+.22,z+s*.36),V(x+.3,y1+.46,z),V(x-.3,y1+.46,z)],norm(V(0,1,s*.7)),TILE[0]*1.1,TP,both=True)
        if not FAR:
            for t in (-1,1): beam(M,[V(x+s*.24,y1,z+t*.24),V(x+s*.26,y1+.25,z+t*.26)],.09,TRIM,rng,paint=SP)

def amber_lamp(M,p,s=1.):
    """a small amber globe on a bracket"""
    p=V(*p); n=6 if not FAR else 4
    ring=lambda y,r: [p+V(np.cos(k*2*np.pi/n)*r*s,y*s,np.sin(k*2*np.pi/n)*r*s) for k in range(n)]
    prof=[ring(-.16,.05),ring(-.07,.14),ring(.05,.14),ring(.14,.06)]
    for a,b in zip(prof,prof[1:]):
        for k in range(n):
            j=(k+1)%n; face(M,[a[k],a[j],b[j],b[k]],norm((a[k]+a[j]+b[j]+b[k])/4-p),X("#ffc050") if k%2 else X("#ffe08a"),glow=.9)
    if not FAR: rod(M,p+V(0,.13*s,0),p+V(0,.2*s,0),.08*s,.03*s,PITCHQ,6); lump(M,p+V(0,-.18*s,0),.035*s,lambda q,d: PITCHQ,np.random.default_rng(1),0,0)

def bloom_q(M,rng,p,r,col,jit=.2):
    octa(M,p,r,lambda q,d: col*(1+.2*d[1]),rng,jit,.85)

def pot_tree(M,rng,x,z,s=1.,y=0.):
    """a clipped little bush in a glazed pot"""
    rod(M,(x,y,z),(x,y+.36*s,z),.16*s,.23*s,QTEAL2,8 if not FAR else 4)
    if not FAR:
        for i,(dy,r) in enumerate(((.55,.27),(.82,.2),(1.02,.12))):
            lump(M,(x,y+dy*s,z),r*s,lambda p,d: mix(X("#44703a"),X("#8cb04e"),.5+.5*d[1]),rng,0,.16)

# ---------------- houses
def quay_house_a(M,rng):
    """two floors and a loft: stone shop front with an awning, plaster above, a flower balcony"""
    hx,hz,ym,y1,J=2.7,2.2,2.9,5.55,.3
    ashlar(M,rng,-hx,hx,-hz,hz,0,ym)
    plinth_q(M,rng,hx,hz)
    plaster(M,rng,-hx-.06,hx+.06,-hz-J,hz,ym,y1)
    for x in (-2.55,-.45,.3,2.55):
        beam(M,[V(x,ym-.6,-hz-.02),V(x,ym-.28,-hz-.08),V(x,ym-.06,-hz-J-.1)],.13,DARKW,rng)
    with turned(M,0,(0,0,-J/2)): tile_roof(M,rng,hx+.45,hz+J/2+.55,y1-.08,y1+2.35,wall=y1,wx=hx+.06,wz=hz+J/2)
    teal_door(M,rng,(-1.35,0,-hz),.62,2.45)
    amber_window(M,rng,(1.05,1.45,-hz-.04),.85,.72,shutters=False)
    awning(M,rng,(1.05,2.55,-hz-.08),1.25,1.0,.4)
    for x in (-1.5,0,1.5): amber_window(M,rng,(x,4.25,-hz-J),.34,.68)
    for x in (-1.2,1.2):
        amber_window(M,rng,(x,4.25,hz),.34,.66,(0,0,1),shutters=False); amber_window(M,rng,(x,1.5,hz),.36,.6,(0,0,1),shutters=False)
    for s in (-1,1):
        amber_window(M,rng,(s*(hx+.06),4.25,0),.34,.66,(s,0,0)); amber_window(M,rng,(s*hx,1.55,.5),.34,.6,(s,0,0),shutters=False)
        amber_window(M,rng,(s*(hx+.06),6.2,-J/2),.24,.34,(s,0,0),shutters=False,sill=False)
    # flower box under the middle windows
    beam(M,[V(-2.0,3.36,-hz-J-.2),V(2.0,3.36,-hz-J-.2)],.2,DARKW,rng)
    if not FAR:
        for i in range(12):
            x=-1.9+i*.345+rng.uniform(-.06,.06)
            bloom_q(M,rng,(x,3.5,-hz-J-.34),.17,X("#62903e"))
            bloom_q(M,rng,(x+.06,3.62,-hz-J-.4),.08,[X("#e8705a"),X("#ffd060"),X("#fff2e0")][i%3],.1)
        beam(M,[V(-.55,2.45,-hz),V(-.55,2.5,-hz-.36)],.045,PITCHQ,rng)
    amber_lamp(M,(-.55,2.28,-hz-.36),.9)
    chimney_q(M,rng,1.55,.75,6.0,8.0)
    pot_tree(M,rng,-2.3,-hz-.35); pot_tree(M,rng,-.35,-hz-.35,.8)

NAMES=("quay_house_a",)
STAND=("quay_house_a",)
