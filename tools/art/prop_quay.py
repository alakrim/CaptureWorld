"""Amberquay, the capital on the coast: warm pale stone below, cream plaster above, terracotta tiles with a
wave ridge, amber glass, deep teal doors and awnings. y=0 is the street. Fronts face -Z."""
from prop_town import *
from prop_prune import prune

ASHLAR=(X("#c2ae8c"),X("#e4d4b0")); PLASTER=X("#fae0a8"); TILE=(X("#a8472c"),X("#dc7a44")); QTEAL=X("#15636a"); QTEAL2=X("#2b8a8c")
TRIM=X("#efe2c2"); AMBER=(X("#d8740e"),X("#ffbc42")); DARKW=X("#4a3020"); EAVE=X("#7c3322"); IRONQ=X("#34343a"); CREAM=X("#f2e6c8")
FAR=0   # set by the stand-in pass
SP=(-.45,1.); TP=(-.5,.3); BOARD=(-.55,.18)

WALLS=lambda x0,x1,z0,z1: {"f":((x0,z0),(x1,z0),(0,0,-1)),"b":((x1,z1),(x0,z1),(0,0,1)),"l":((x0,z1),(x0,z0),(-1,0,0)),"r":((x1,z0),(x1,z1),(1,0,0))}

def ledge(M,a,b,n,h,col,paint):
    """a stone band standing out from a wall: its face, top and underside"""
    a,b,n=V(*a),V(*b),V(*n); u=V(0,h/2,0); o=n*h*.45
    face(M,[a+o-u,b+o-u,b+o+u,a+o+u],n,col,paint)
    if FAR: return
    face(M,[a+o+u,b+o+u,b-n*h*.8+u,a-n*h*.8+u],V(0,1,0),col*1.08,paint)
    face(M,[a-n*h*.8-u,b-n*h*.8-u,b+o-u,a+o-u],V(0,-1,0),col*.82,paint)

def ashlar(M,rng,x0,x1,z0,z1,y0,y1,sides="fblr",bh=.5,bevel=True):
    """coursed blocks with softened edges, in broad warm tones; a moulded band on top"""
    for k in sides:
        (ax,az),(bx,bz),n=WALLS(x0,x1,z0,z1)[k]; o=V(ax,y0,az); u=V(bx-ax,0,bz-az); n=V(*n); L=np.linalg.norm(u)
        if FAR==2:
            face(M,[o+n*.02,o+u+n*.02,o+u+V(0,y1-y0,0)+n*.02,o+V(0,y1-y0,0)+n*.02],n,mix(*ASHLAR,.5),SP); continue
        rows=max(1,int(round((y1-y0)/(bh if not FAR else 1.6)))); h=(y1-y0)/rows; dressed=bevel and k=="f"
        if not FAR: face(M,[o,o+u,o+u+V(0,y1-y0,0),o+V(0,y1-y0,0)],n,ASHLAR[0]*.78,SP)
        for r in range(rows):
            s=0.; first=True
            while s<L-.02:
                w=(rng.uniform(.78,1.34)*(1 if dressed else 1.2) if not FAR else rng.uniform(3.,4.6))*(.55 if first and r%2 else 1); first=False
                e=min(L,s+w)
                if L-e<.3: e=L
                c=mix(*ASHLAR,rng.random())*(1-.12*(r==0)); g=.012 if not FAR else 0; y=r*h
                q=[o+u*(s/L+g/L)+V(0,y+g,0),o+u*(e/L-g/L)+V(0,y+g,0),o+u*(e/L-g/L)+V(0,y+h-g,0),o+u*(s/L+g/L)+V(0,y+h-g,0)]
                if FAR or not dressed: face(M,[p+n*.02 for p in q],n,[c*.92,c*.92,c*1.04,c*1.04],SP)
                else:
                    t=u/L
                    inner=[q[0]+V(0,.05,0)+n*.05,q[1]+V(0,.05,0)+n*.05,q[2]-V(0,.05,0)+n*.05,q[3]-V(0,.05,0)+n*.05]
                    face(M,inner,n,[c*.93,c*.93,c*1.05,c*1.05],SP)
                    for i,nn in ((0,V(0,-1,0)),(2,V(0,1,0))):
                        a,b=i,(i+1)%4; face(M,[q[a],q[b],inner[b],inner[a]],norm(n+nn),c*(1.1 if i==2 else .86 if i==0 else .97),SP)
                s=e
        ledge(M,o+V(0,y1-y0,0)+n*.01-u*(.16/L),o+u*(1+.16/L)+V(0,y1-y0,0)+n*.01,n,.17,TRIM,SP)

def plaster(M,rng,x0,x1,z0,z1,y0,y1,col=PLASTER,sides="fblr",quoins=True,cornice=True):
    for k in sides:
        (ax,az),(bx,bz),n=WALLS(x0,x1,z0,z1)[k]; o=V(ax,y0,az); u=V(bx-ax,0,bz-az); n=V(*n); L=np.linalg.norm(u)
        if FAR:
            c=np.asarray(col,float); face(M,[o,o+u,o+u+V(0,y1-y0,0),o+V(0,y1-y0,0)],n,[c*.9,c*.9,c,c],(-.32,1.))
        else: wall_panel(M,o,u,(0,y1-y0,0),n,max(2,int(L*.65)),2,col,rng,.02)
        if cornice and FAR<2:
            ledge(M,o+V(0,y1-y0-.02,0)+n*.02-u*(.17/L),o+u*(1+.17/L)+V(0,y1-y0-.02,0)+n*.02,n,.16,TRIM,SP)
    if quoins and FAR<2:
        for x,z in ((x0,z0),(x1,z0),(x0,z1),(x1,z1)):
            k=int((y1-y0)/.5) if not FAR else 1
            for i in range(k):
                y=y0+(i+.5)*(y1-y0)/k; w=.2 if i%2 else .14
                c=mix(*ASHLAR,.55+.45*rng.random()); hh=(y1-y0)/k*.45
                sx,sz=(1 if x>(x0+x1)/2 else -1),(1 if z>(z0+z1)/2 else -1)
                for n,t,ww,out in ((V(0,0,sz),V(sx,0,0),w,.34-w),(V(sx,0,0),V(0,0,sz),.34-w,w)):
                    o=V(x,y,z)+n*out
                    face(M,[o-t*ww-V(0,hh,0),o+t*ww-V(0,hh,0),o+t*ww+V(0,hh,0),o-t*ww+V(0,hh,0)],n,c,SP)

def strip(M,a,b,n,w,col,paint=(-.55,.18),both=False):
    """a thin member as one flat strip on a wall facing n"""
    a,b,n=V(*a),V(*b),V(*n); s=norm(np.cross(b-a,n))*w*.5
    face(M,[a-s,b-s,b+s,a+s],n,col,paint,both=both)

def amber_window(M,rng,c,w,h,normal=NF,shutters=True,sill=True,arch=True):
    """a round-headed window of amber glass in a pale stone frame, teal shutters"""
    c=V(*c); n=V(*normal); t=np.cross(V(0,1,0),n)
    at=lambda a,y,d: c+t*a+V(0,y,0)+n*d
    rise=w*.75 if arch else 0.
    if FAR==2: arch=False; rise=0.
    k=4 if not FAR else 2
    head=[(np.cos(a)*w,h-rise+np.sin(a)*rise) for a in np.linspace(0,np.pi,k+1)] if arch else [(w,h),(-w,h)]
    pts=[(-w,-h),(w,-h)]+head
    lo,hi=AMBER
    face(M,[at(a,y,.045) for a,y in pts],n,[mix(lo,hi,smooth(-h,h,y)) for a,y in pts],glow=.3)
    front=not FAR or n[2]<-.5 or (FAR==1 and n[2]<.5)
    if FAR<2 and (not FAR or n[2]<.5) or FAR==2 and front:   # one pale piece behind the glass: the frame, far off with the sill in it
        foot=-h-(.2 if FAR and sill else 0)
        if FAR==1: foot=-h-(.18 if sill else .06)
        face(M,[at(-w-.11,foot,.03),at(w+.11,foot,.03)]+[at(a*(w+.11)/w,(y+.11 if y>h-rise-.01 else y),.03) for a,y in head],n,TRIM*.97,SP)
    if not FAR:
        strip(M,at(0,-h,.075),at(0,h,.075),n,.05,DARKW); strip(M,at(-w,-h*.05,.08),at(w,-h*.05,.08),n,.05,DARKW)
    if sill and not FAR:
        a,b=at(-w-.16,-h-.11,.14),at(w+.16,-h-.11,.14); up=V(0,.12,0)
        face(M,[a,b,b+up,a+up],n,TRIM*.92,SP); face(M,[a+up,b+up,b+up-n*.12,a+up-n*.12],V(0,1,0),TRIM*1.05,SP)
    if shutters and front:
        for s in (-1,1):
            x0,x1=s*(w+.12),s*(w+.12+w*.9); top=h-rise
            face(M,[at(x0,-h,.09),at(x1,-h,.2),at(x1,top,.2),at(x0,top+rise*.5,.09)],n,QTEAL*(1+.12*rng.random()),(-.45,.2))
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
        for a in ang[1:-1:2]: strip(M,at(0,sh,.11),at(np.cos(a)*w,sh+np.sin(a)*w,.11),n,.045,DARKW)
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
    k=max(3,int(w*2/.42)) if not FAR else 3 if FAR==1 else 2
    for i in range(k):
        a,b=-w+2*w*i/k,-w+2*w*(i+1)/k; col=QTEAL if i%2==0 else X("#5aa8a2")
        mid=lambda x: at(x,-drop*.35,d*.6)
        if FAR==2: face(M,[at(a,0,.02),at(b,0,.02),at(b,-drop,d),at(a,-drop,d)],norm(V(0,1,0)+n*.7),col,both=False); continue
        face(M,[at(a,0,.02),at(b,0,.02),mid(b),mid(a)],norm(V(0,1,0)+n*.5),col*1.05,both=not FAR)
        face(M,[mid(a),mid(b),at(b,-drop,d),at(a,-drop,d)],norm(V(0,1,0)+n),col*.95,both=not FAR)
        if not FAR: face(M,[at(a,-drop,d),at(b,-drop,d),at((a+b)/2,-drop-.17,d+.02)],n,col*.82,both=True)
    if not FAR:
        for s in (-1,1): beam(M,[at(s*(w-.05),-drop-.35,.02),at(s*(w-.05),-drop,d-.04)],.035,PITCHQ,rng)
PITCHQ=IRONQ

def tile_slope(M,rng,pt,width,rows=5,lip=True):
    """barrel tiles: rounded ribs running from ridge to eave, every tile its own fired tone. pt(u,v)"""
    cnt=max(3 if FAR<2 else 2,int(round(width/(.53 if not FAR else 1.15 if FAR==1 else 3.4))))
    rows=rows if not FAR else (2 if FAR==1 else 1)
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

def wave_ridge(M,rng,line,h=.3,n=9,knobs=True):
    """the Amberquay ridge: a row of curling waves along the top. line(t) -> point"""
    pts=[line(t) for t in np.linspace(0,1,(5,3,3)[FAR])]
    for a,b in zip(pts,pts[1:]):   # the ridge course: its two sides
        for k in (-1,1):
            o=norm(np.cross(b-a,V(0,1,0)))*k*.1
            face(M,[a+o-V(0,.1,0),b+o-V(0,.1,0),b+o*.5+V(0,.11,0),a+o*.5+V(0,.11,0)],norm(o+V(0,.05,0)),TILE[0]*.9,TP)
    d=norm(line(1)-line(0)); side=norm(np.cross(d,V(0,1,0)))
    if FAR==2:   # one broad tooth for every two waves
        n=max(3,n//2+1)
        for i in range(n):
            o=line((i+.5)/n)+V(0,.05,0); w=np.linalg.norm(line(1)-line(0))/n*.6
            face(M,[o-d*w,o+d*w*.45+V(0,h*1.15,0),o+d*w],side,TILE[1],TP,both=True)
        n=0
    for i in range(n):
        o=line((i+.5)/n)+V(0,.07,0); w=np.linalg.norm(line(1)-line(0))/n*.62
        curl=[(-1,0),(-.5,.36),(.1,.9),(.62,1.04),(.97,.72),(.66,.56)] if not FAR else [(-1,0),(.2,1.),(.75,.8)]
        outer=[o+d*(a*w)+V(0,b*h,0) for a,b in curl]
        base=o+d*w*.3+V(0,h*.12,0)
        for p,q in zip(outer,outer[1:]):
            for s in (-1,1): face(M,[base+side*s*.05,p+side*s*.05,q+side*s*.05],side*s,[TILE[0],TILE[1]*1.05,TILE[1]*1.05],TP)
    if knobs and FAR<2:
        for t,s in ((0,-1),(1,1)):
            p=line(t)+d*s*.08
            octa(M,p+V(0,.22,0),.17,lambda q,dd: TRIM*(1+.12*dd[1]),rng,.04,1.)

def edge(M,rng,pts,w,col,paint,out,under=False):
    """the trim along a roof edge: its outer face and the side that shows (top, or underside)"""
    out=V(*out); o=out*w*.5; u=V(0,w*.5,0)
    if FAR: pts=pts[::len(pts)-1] if FAR==2 else [pts[0],pts[len(pts)//2],pts[-1]]
    for a,b in zip(pts,pts[1:]):
        face(M,[a+o-u,b+o-u,b+o+u,a+o+u],norm(out+V(0,.2,0)),col,paint)
        if FAR: continue
        d=-u if under else u
        face(M,[a+o+d,b+o+d,b-o+d,a-o+d],V(0,-1 if under else 1,0),col*(.8 if under else 1.08),paint)

def tile_roof(M,rng,hx,hz,eave,ridge,rows=3,flare=.14,gable=True,wall=None,wx=None,wz=None,knobs=True,col=None):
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
                face(M,[pt(a,0,side)-V(0,.1,0),pt(b,0,side)-V(0,.1,0),pt(b,1,side)-V(0,.08,0),pt(a,1,side)-V(0,.08,0)],V(0,-1,0),EAVE*.8,TP)
        for x in (-hx,hx): edge(M,rng,[pt(x*1.01,t,side)+V(0,.06,0) for t in np.linspace(0,1.03,4)],.17,TRIM,SP,(np.sign(x),0,0))
        edge(M,rng,[pt(x,1.02,side)-V(0,.06,0) for x in np.linspace(-hx,hx,3)],.12,EAVE,TP,(0,0,side),True)
    wave_ridge(M,rng,lambda t: pt(-hx+2*hx*t,0,1)+V(0,.08,0),.44,max(3,int(hx*2/1.2)),knobs)
    if gable:
        wx=hx-.35 if wx is None else wx; wz=hz-.35 if wz is None else wz
        y0=eave if wall is None else wall
        for s in (-1,1):
            apex=ridge-.12
            if FAR:
                ye=max(y0+.02,pt(0,wz/hz,1)[1]-.12)
                face(M,[(s*wx,y0,-wz),(s*wx,y0,wz),(s*wx,ye,wz),(s*wx,apex,0),(s*wx,ye,-wz)],V(s,0,0),PLASTER*.95 if col is None else col,(-.32,1.)); continue
            wall_panel(M,(s*wx,y0,-wz),(0,0,2*wz),(0,apex-y0,0),(s,0,0),8,1 if y0<apex else 1,PLASTER*.98 if col is None else col,rng,.0,top=lambda t: max(.02,min(1,(pt(0,abs(2*t-1)*wz/hz,1)[1]-.12-y0)/(apex-y0))))
    return pt

def plinth_q(M,rng,hx,hz):
    """a spreading foot of darker stone"""
    for (ax,az),(bx,bz),n in WALLS(-hx,hx,-hz,hz).values():
        a,b,n=V(ax,0,az),V(bx,0,bz),V(*n); u=norm(b-a)
        k=max(1,int(np.linalg.norm(b-a)/(1.8 if not FAR else 9)))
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
            for t in (-1,1): strip(M,(x+s*.24,y1,z+t*.24),(x+s*.26,y1+.25,z+t*.26),(s,0,0),.09,TRIM,SP,both=True)

def amber_lamp(M,p,s=1.):
    """a small amber globe on a bracket"""
    p=V(*p); n=5 if not FAR else 4
    ring=lambda y,r: [p+V(np.cos(k*2*np.pi/n)*r*s,y*s,np.sin(k*2*np.pi/n)*r*s) for k in range(n)]
    prof=[ring(-.16,.05),ring(-.07,.14),ring(.05,.14),ring(.14,.06)]
    for a,b in zip(prof,prof[1:]):
        for k in range(n):
            j=(k+1)%n; face(M,[a[k],a[j],b[j],b[k]],norm((a[k]+a[j]+b[j]+b[k])/4-p),X("#f08c18") if k%2 else X("#ffb838"),glow=.6)
    if not FAR: rod(M,p+V(0,.13*s,0),p+V(0,.2*s,0),.08*s,.03*s,PITCHQ,6); lump(M,p+V(0,-.18*s,0),.035*s,lambda q,d: PITCHQ,np.random.default_rng(1),0,0)

def bloom_q(M,rng,p,r,col,jit=.2):
    octa(M,p,r,lambda q,d: col*(1+.2*d[1]),rng,jit,.85)

def pot_tree(M,rng,x,z,s=1.,y=0.):
    """a clipped little bush in a glazed pot"""
    rod(M,(x,y,z),(x,y+.36*s,z),.16*s,.23*s,TILE[1],8 if not FAR else 4)
    if not FAR:
        for i,(dy,r) in enumerate(((.55,.27),(.82,.2),(1.02,.12))):
            lump(M,(x,y+dy*s,z),r*s,lambda p,d: mix(X("#44703a"),X("#8cb04e"),.5+.5*d[1]),rng,0,.16)

# ---------------- shared stonework
def turned_window(M,rng,x,y,z,w=.34,h=.66,n=(0,0,-1),sh=True,sill=True):
    amber_window(M,rng,(x,y,z),w,h,n,shutters=sh,sill=sill)

def balcony(M,rng,c,w,d,normal=NF):
    """a stone slab on two carved corbels with an iron rail"""
    c=V(*c); n=V(*normal); t=np.cross(V(0,1,0),n)
    at=lambda a,y,dd: c+t*a+V(0,y,0)+n*dd
    obox(M,at(0,-.07,d/2),np.abs(t)*w+V(0,.07,0)+np.abs(n)*d/2,TRIM,paint=SP)
    for s in (-1,1):
        x=s*(w-.25)
        face(M,[at(x,-.12,0),at(x,-.12,d*.85),at(x,-.6,0)],t,mix(*ASHLAR,.5),SP,both=True)
        if not FAR: beam(M,[at(x,-.62,.04),at(x,-.36,d*.3),at(x,-.16,d*.8)],.14,mix(*ASHLAR,.75),rng,paint=SP)
    rail=[at(-w+.06,.72,.02),at(-w+.06,.72,d-.05),at(w-.06,.72,d-.05),at(w-.06,.72,.02)]
    for a,b in zip(rail,rail[1:]):
        face(M,[a,b,b+V(0,.07,0),a+V(0,.07,0)],n,IRONQ,(-.45,.2),both=True)
        if FAR: continue
        k=max(1,int(np.linalg.norm(b-a)/.3))
        for i in range(k+1):
            p=mix(a,b,i/k); o=norm(np.cross(b-a,V(0,1,0))); strip(M,p,p-V(0,.72,0),o if np.dot(o,p-c)>0 else -o,.035,IRONQ,both=True)

def arch_y(x,hw,spring,rise):
    R=(hw*hw+rise*rise)/(2*rise); return spring+rise-R+np.sqrt(max(0,R*R-x*x))

def arch_wall(M,rng,c,hw,spring,rise,top,side,normal=NF,thick=.4,ring=.3,piers=True,ends=(None,None)):
    """one bay of wall with an arched opening: c = foot of the middle, side = width of each pier"""
    c=V(*c); n=V(*normal); t=np.cross(V(0,1,0),n)
    at=lambda a,y,d=0.: c+t*a+V(0,y,0)+n*d
    k=8 if not FAR else (4 if side>.3 and abs(n[2])>.5 else 2) if FAR==1 else 2
    xs=[-hw*np.cos(np.pi*i/k) for i in range(k+1)]
    col=lambda: mix(*ASHLAR,.25+.75*rng.random())
    for a,b in zip(xs,xs[1:]):   # spandrels
        ya,yb=arch_y(a,hw,spring,rise),arch_y(b,hw,spring,rise)
        face(M,[at(a,ya),at(b,yb),at(b,top),at(a,top)],n,col(),SP)
        cc=col()*1.06
        if FAR<2: face(M,[at(a,ya,.07),at(b,yb,.07),at(b*(1+ring/hw),yb+ring,.07),at(a*(1+ring/hw),ya+ring,.07)],n,cc,SP)
        if FAR<2: face(M,[at(a,ya,.07),at(b,yb,.07),at(b,yb,-thick),at(a,ya,-thick)],V(0,-1,0),cc*.8,SP)
    for s in (-1,1):
        if FAR<2: face(M,[at(s*hw,0,0),at(s*hw,spring,0),at(s*hw,spring,-thick),at(s*hw,0,-thick)],-t*s,mix(*ASHLAR,.4),SP,both=True)
        if not piers or side<=0: continue
        rows=max(1,int(round(top/(.42 if not FAR else 1.6)))); h=top/rows
        face(M,[at(s*hw,0),at(s*(hw+side),0),at(s*(hw+side),top),at(s*hw,top)],n,ASHLAR[0]*.8 if not FAR else mix(*ASHLAR,.55),SP)   # mortar behind
        if FAR: continue
        for r in range(rows):
            y0,y1=r*h,(r+1)*h; g=.012 if not FAR else 0
            cut=[hw,hw+side*(.45 if r%2 else .7),hw+side] if side>.8 and not FAR else [hw,hw+side]
            for a,b in zip(cut,cut[1:]):
                face(M,[at(s*a,y0+g,.015),at(s*b,y0+g,.015),at(s*b,y1-g,.015),at(s*a,y1-g,.015)],n,col(),SP)
        if not FAR:
            ledge(M,at(s*(hw+.06)-.14,spring),at(s*(hw+.06)+.14,spring),n,.2,TRIM,SP)

def pyramid(M,rng,c,half,eave,apex,rows=4,flare=.2,finial=True,verge=TRIM):
    """a tented tile roof on four sides, the eaves swept out"""
    cx,cz=c; top=V(cx,apex,cz)
    for k,(dx,dz) in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
        n=V(dx,0,dz); t=np.cross(V(0,1,0),n)
        def pt(u,v,n=n,t=t):
            e=V(cx,0,cz)+n*half+t*(2*u-1)*half; y=apex+(eave-apex)*v-flare*2.2*np.sin(np.pi*v)+.25*(2*u-1)**6*v
            return V(cx+(e[0]-cx)*v,y,cz+(e[2]-cz)*v)
        tile_slope(M,rng,pt,2*half,rows,lip=True)
        if FAR<2:
            face(M,[pt(0,1)-V(0,.12,0),pt(1,1)-V(0,.12,0),V(cx,eave-.05,cz)],V(0,-1,0),EAVE*.7,TP,both=True)
            beam(M,[pt(0,v)+V(0,.08,0) for v in np.linspace(0,1,4)],.17,verge,rng,paint=SP)
    if finial:
        rod(M,(cx,apex-.2,cz),(cx,apex+.75,cz),.09,.02,IRONQ,6)
        lump(M,(cx,apex+.22,cz),.19,lambda q,d: GOLD[1]*(1+.25*d[1]),rng,0,.02)

def lamp_bracket(M,rng,x,y,z,s=.9,n=(0,0,-1)):
    n=V(*n); p=V(x,y,z)
    beam(M,[p+V(0,.2,0),p+V(0,.26,0)+n*.36],.05,IRONQ,rng)
    amber_lamp(M,p+n*.36,s)

def flowers_q(M,rng,x0,x1,y,z,n=8):
    if FAR: return
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n+rng.uniform(-.05,.05)
        bloom_q(M,rng,(x,y,z),.15,X("#62903e"))
        bloom_q(M,rng,(x+.05,y+.12,z-.05),.08,[X("#e8705a"),X("#ffd060"),X("#fff2e0")][i%3],.1)

def stone_house(M,rng,hx,hz,ym,y1,sides="fblr"):
    ashlar(M,rng,-hx,hx,-hz,hz,0,ym,sides); plinth_q(M,rng,hx,hz)
    plaster(M,rng,-hx-.05,hx+.05,-hz-.05,hz+.05,ym,y1)

# ---------------- houses
def quay_house_a(M,rng):
    """two floors and a loft: a stone shop front with an awning, plaster and a stone balcony above"""
    hx,hz,ym,y1=2.7,2.3,2.95,5.6
    stone_house(M,rng,hx,hz,ym,y1)
    tile_roof(M,rng,hx+.42,hz+.55,y1-.08,y1+2.4,wall=y1,wx=hx+.05,wz=hz+.05)
    z=-hz-.05
    teal_door(M,rng,(-1.4,0,-hz),.62,2.45)
    amber_window(M,rng,(1.0,1.45,-hz-.04),.85,.72,shutters=False)
    awning(M,rng,(1.0,2.6,-hz-.1),1.25,1.0,.42)
    balcony(M,rng,(0,3.35,z),1.05,.6)
    turned_window(M,rng,0,4.3,z,.42,.86,sh=True,sill=False)
    for x in (-1.75,1.75): turned_window(M,rng,x,4.35,z,.34,.66)
    flowers_q(M,rng,-2.1,-1.4,3.62,z-.2,3); flowers_q(M,rng,1.4,2.1,3.62,z-.2,3)
    for x in (-1.2,1.2):
        turned_window(M,rng,x,4.3,hz+.05,n=(0,0,1),sh=False); turned_window(M,rng,x,1.5,hz,.36,.6,(0,0,1),False)
    for s in (-1,1):
        for q in (-1.0,1.0): turned_window(M,rng,s*(hx+.05),4.3,q,.3,.6,(s,0,0))
        turned_window(M,rng,s*hx,1.55,.3,.34,.6,(s,0,0),False)
        turned_window(M,rng,s*(hx+.05),6.3,0,.28,.4,(s,0,0),False)
    lamp_bracket(M,rng,-.55,2.25,-hz)
    chimney_q(M,rng,1.55,.75,6.0,8.1)
    pot_tree(M,rng,-2.35,-hz-.35); pot_tree(M,rng,-.45,-hz-.35,.8)

def quay_house_b(M,rng):
    """three floors over a stone arcade"""
    hx,hz,ym,y1=3.3,2.6,3.2,8.3
    back=-hz+1.25
    ashlar(M,rng,-hx,hx,back,hz,0,ym,"fblr")
    for x in (-2.2,0,2.2): arch_wall(M,rng,(x,0,-hz),.85,1.95,.8,ym,.25,thick=.45,ring=.24)
    for s in (-1,1): arch_wall(M,rng,(s*hx,0,-hz+.66),.44,2.1,.44,ym,.22,(s,0,0),thick=.4,ring=.18)
    face(M,[V(-hx,ym-.02,-hz),V(hx,ym-.02,-hz),V(hx,ym-.02,back),V(-hx,ym-.02,back)],V(0,-1,0),PLASTER*.75,(-.32,1.))
    face(M,[V(-hx,.06,-hz),V(hx,.06,-hz),V(hx,.06,back),V(-hx,.06,back)],V(0,1,0),ASHLAR[0],SP)
    beam(M,[V(-hx-.1,ym,-hz-.08),V(hx+.1,ym,-hz-.08)],.2,TRIM,rng,paint=SP)
    plaster(M,rng,-hx-.05,hx+.05,-hz-.05,hz+.05,ym,5.8)
    plaster(M,rng,-hx-.05,hx+.05,-hz-.05,hz+.05,5.8,y1,quoins=True)
    tile_roof(M,rng,hx+.42,hz+.55,y1-.08,y1+2.55,wall=y1,wx=hx+.05,wz=hz+.05)
    z=-hz-.05
    teal_door(M,rng,(0,0,back),.6,2.3,step=False)
    for x in (-2.2,2.2): turned_window(M,rng,x,1.4,back-.03,.5,.6,sh=False)
    for i,x in enumerate((-2.2,-.75,.75,2.2)):
        turned_window(M,rng,x,4.5,z,.33,.68,sh=i in (0,3))
        turned_window(M,rng,x,6.95,z,.3,.56)
    balcony(M,rng,(0,3.68,z),1.45,.55)
    awning(M,rng,(-2.2,5.55,z-.05),.62,.5,.26); awning(M,rng,(2.2,5.55,z-.05),.62,.5,.26)
    for x in (-1.9,1.9):
        for y in (4.5,6.95): turned_window(M,rng,x,y,hz+.05,.32,.6,(0,0,1),False)
    for s in (-1,1):
        for q in (-1.15,1.15):
            turned_window(M,rng,s*(hx+.05),4.5,q,.3,.62,(s,0,0)); turned_window(M,rng,s*(hx+.05),6.95,q,.28,.54,(s,0,0))
        turned_window(M,rng,s*(hx+.05),9.15,0,.3,.42,(s,0,0),False)
    lamp_bracket(M,rng,-1.1,2.35,-hz-.05); lamp_bracket(M,rng,1.1,2.35,-hz-.05)
    chimney_q(M,rng,-1.9,.9,8.8,10.9)

def quay_house_c(M,rng):
    """one floor with a roof terrace: a balustrade, a little roof room and a striped shade"""
    hx,hz,y1=3.0,2.4,3.35
    stone_house(M,rng,hx,hz,1.15,y1)
    face(M,[V(-hx,y1,-hz),V(hx,y1,-hz),V(hx,y1,hz),V(-hx,y1,hz)],V(0,1,0),mix(*ASHLAR,.6),SP)
    for (ax,az),(bx,bz),nn in WALLS(-hx+.02,hx-.02,-hz+.02,hz-.02).values():
        a,b=V(ax,y1,az),V(bx,y1,bz); k=max(2,int(np.linalg.norm(b-a)/(.42 if not FAR else 1.6)))
        beam(M,[a+V(0,.78,0),b+V(0,.78,0)],.18,TRIM,rng,paint=SP)
        for i in range(k+1):
            p=mix(a,b,i/k)
            if i in (0,k): obox(M,p+V(0,.45,0),(.16,.47,.16),TRIM,paint=SP); lump(M,p+V(0,1.05,0),.14,lambda q,d: TRIM*(1+.1*d[1]),rng,0,.02)
            elif not FAR:
                o=V(*nn); t=np.cross(V(0,1,0),o)
                face(M,[p+t*.05,p+t*.115+V(0,.34,0),p+t*.05+V(0,.72,0),p-t*.05+V(0,.72,0),p-t*.115+V(0,.34,0),p-t*.05],o,[mix(*ASHLAR,v) for v in (.7,.9,1.,1.,.9,.7)],SP,both=True)
    # the roof room
    with turned(M,0,(1.3,y1,.85)):
        plaster(M,rng,-1.5,1.5,-1.25,1.45,0,2.15,quoins=False)
        tile_roof(M,rng,1.8,1.75,2.05,3.35,rows=4,wall=2.15,wx=1.5,wz=1.35)
        teal_door(M,rng,(-.55,0,-1.25),.45,1.8,step=False)
        turned_window(M,rng,.65,1.15,-1.25,.3,.42,sh=False)
        turned_window(M,rng,1.5,1.15,.1,.3,.44,(1,0,0))
    awning(M,rng,(-1.55,y1+2.0,-.05),1.15,1.5,.3)
    for x in (-2.65,-.45): beam(M,[V(x,y1,-1.5),V(x,y1+1.68,-1.53)],.06,IRONQ,rng)
    teal_door(M,rng,(.2,0,-hz-.02),.6,2.5)
    for x in (-1.7,2.0): turned_window(M,rng,x,1.95,-hz-.05,.36,.68)
    for x in (-1.3,1.3): turned_window(M,rng,x,1.95,hz+.05,.34,.6,(0,0,1),False)
    for s in (-1,1): turned_window(M,rng,s*(hx+.05),1.95,0,.36,.66,(s,0,0))
    flowers_q(M,rng,-2.2,-1.2,1.18,-hz-.25,4); flowers_q(M,rng,1.5,2.5,1.18,-hz-.25,4)
    lamp_bracket(M,rng,1.15,2.3,-hz-.05)
    pot_tree(M,rng,-2.45,-1.85,1.1,y1); pot_tree(M,rng,-.6,-1.9,.8,y1); pot_tree(M,rng,2.55,-1.85,.9,y1)

def quay_house_d(M,rng):
    """narrow and tall, its gable to the street, with a balcony high up"""
    hx,hz,ym,y1=1.75,2.3,3.0,8.4
    stone_house(M,rng,hx,hz,ym,y1)
    with turned(M,np.pi/2): tile_roof(M,rng,hz+.4,hx+.5,y1-.08,y1+2.6,wall=y1,wx=hz+.05,wz=hx+.05)
    z=-hz-.05
    teal_door(M,rng,(-.55,0,-hz),.55,2.4)
    turned_window(M,rng,.95,1.5,-hz-.04,.36,.66,sh=False)
    awning(M,rng,(.95,2.5,-hz-.08),.6,.6,.3)
    for x in (-.75,.75): turned_window(M,rng,x,4.3,z,.28,.66)
    balcony(M,rng,(0,5.65,z),1.45,.65)
    turned_window(M,rng,0,6.75,z,.45,.96,sill=False)
    turned_window(M,rng,0,9.35,z,.34,.5,sh=False)
    for s in (-1,1):
        for y,q in ((4.3,-.8),(4.3,1.0),(6.9,-.8),(6.9,1.0)): turned_window(M,rng,s*(hx+.05),y,q,.28,.6,(s,0,0),q>0)
        turned_window(M,rng,s*hx,1.55,.5,.3,.55,(s,0,0),False)
    for y in (4.3,6.9): turned_window(M,rng,0,y,hz+.05,.34,.6,(0,0,1))
    flowers_q(M,rng,-1.2,-.3,3.7,z-.2,3)
    lamp_bracket(M,rng,.35,2.3,-hz)
    chimney_q(M,rng,-.9,1.2,8.9,11.2)
    pot_tree(M,rng,-1.45,-hz-.35,.8)

def quay_corner(M,rng):
    """two wings in an L and a taller corner bay with a tented roof; the streets run along -Z and -X"""
    y1=5.5
    # front wing (ridge along x) and side wing (ridge along z)
    for (x0,x1,z0,z1,sd) in ((-1.4,4.0,-3.5,.4,"fbr"),(-3.5,.4,-1.4,4.0,"fbr")):
        ashlar(M,rng,x0,x1,z0,z1,0,2.9,"fr" if x0>-2 else "bl")
        plaster(M,rng,x0,x1,z0,z1,2.9,y1,sides="fbr" if x0>-2 else "blr",quoins=False)
    with turned(M,0,(1.45,0,-1.55)): tile_roof(M,rng,2.95,2.45,y1-.08,y1+2.2,wall=y1,wx=2.55,wz=1.95)
    with turned(M,np.pi/2,(-1.55,0,1.45)): tile_roof(M,rng,2.95,2.45,y1-.08,y1+2.2,wall=y1,wx=2.55,wz=1.95)
    # corner bay
    ashlar(M,rng,-3.7,-.9,-3.7,-.9,0,3.1,"fl")
    plaster(M,rng,-3.7,-.9,-3.7,-.9,3.1,7.5)
    pyramid(M,rng,(-2.3,-2.3),1.95,7.45,10.0,rows=3)
    teal_door(M,rng,(-2.3,0,-3.72),.66,2.6)
    awning(M,rng,(-2.3,2.95,-3.8),1.1,.7,.3)
    for y in (4.45,6.45):
        turned_window(M,rng,-2.3,y,-3.7,.36,.6,sh=y<5)
        turned_window(M,rng,-3.7,y,-2.3,.36,.6,(-1,0,0),y<5)
    turned_window(M,rng,-3.7,1.6,-2.3,.4,.66,(-1,0,0),False)
    for x in (.45,2.7):
        turned_window(M,rng,x,4.25,-3.5,.34,.66)
    turned_window(M,rng,.45,1.5,-3.53,.55,.68,sh=False); teal_door(M,rng,(2.7,0,-3.5),.52,2.3)
    for z in (.45,2.7):
        turned_window(M,rng,-3.5,4.25,z,.34,.66,(-1,0,0))
    turned_window(M,rng,-3.53,1.5,.45,.55,.68,(-1,0,0),False); teal_door(M,rng,(-3.5,0,2.7),.52,2.3,(-1,0,0))
    for y in (1.6,4.25):
        turned_window(M,rng,4.0,y,-1.55,.34,.6,(1,0,0),y>2); turned_window(M,rng,-1.55,y,4.0,.34,.6,(0,0,1),y>2)
    turned_window(M,rng,4.0,6.2,-1.55,.28,.4,(1,0,0),False); turned_window(M,rng,-1.55,6.2,4.0,.28,.4,(0,0,1),False)
    lamp_bracket(M,rng,-1.3,2.4,-3.7); lamp_bracket(M,rng,-3.7,2.4,-1.3,n=(-1,0,0))
    chimney_q(M,rng,2.6,-.8,6.2,8.4)

def sign_q(M,rng,x,y,z):
    """the inn's sign: a golden shell hung from an iron arm, facing along the street"""
    beam(M,[V(x,y+.55,z),V(x,y+.62,z-.95)],.07,IRONQ,rng); beam(M,[V(x,y+.1,z),V(x,y+.55,z-.6)],.05,IRONQ,rng)
    c=V(x,y,z-.62)
    for s in (-1,1):
        n=V(s,0,0)
        face(M,[c+n*.04+V(0,a,b) for b,a in ((-.45,-.4),(.45,-.4),(.45,.42),(-.45,.42))],n,QTEAL,(-.45,.2))
        hub=c+n*.07+V(0,-.27,0)
        for i in range(7):
            a,b=np.pi*(.08+i*.12),np.pi*(.08+(i+1)*.12)
            face(M,[hub,hub+V(0,np.sin(a)*.55,np.cos(a)*.37),hub+V(0,np.sin(b)*.55,np.cos(b)*.37)],n,GOLD[1]*(1.1 if i%2 else .82))

def quay_inn(M,rng):
    """long and welcoming: a cross gable over the door, a gold shell for a sign, tables outside"""
    hx,hz,ym,y1=4.2,2.6,3.1,5.9
    stone_house(M,rng,hx,hz,ym,y1)
    tile_roof(M,rng,hx+.45,hz+.55,y1-.08,y1+2.5,wall=y1,wx=hx+.05,wz=hz+.05)
    z=-hz-.45
    plaster(M,rng,-1.65,1.65,z,-hz,ym,7.0,sides="flr",quoins=True,cornice=False)
    beam(M,[V(-1.75,ym,z-.08),V(1.75,ym,z-.08)],.22,TRIM,rng,paint=SP)
    for x in (-1.45,1.45): beam(M,[V(x,ym-.7,-hz-.02),V(x,ym-.35,-hz-.14),V(x,ym-.08,z-.05)],.2,mix(*ASHLAR,.7),rng,paint=SP)
    with turned(M,np.pi/2,(0,0,-hz+.45)): tile_roof(M,rng,1.35,2.05,6.9,8.9,rows=3,flare=.1,gable=False)
    face(M,[V(-1.65,7.0,z),V(1.65,7.0,z),V(0,8.65,z)],NF,PLASTER*.98,(-.32,1.))
    teal_door(M,rng,(0,0,-hz),.78,2.65)
    for x in (-2.7,2.7):
        turned_window(M,rng,x,1.55,-hz-.04,.62,.72,sh=False); awning(M,rng,(x,2.65,-hz-.08),.95,.8,.36)
        turned_window(M,rng,x,4.5,-hz-.05,.36,.7)
        flowers_q(M,rng,x-.5,x+.5,3.72,-hz-.28,3)
    for x in (-.72,.72): turned_window(M,rng,x,4.5,z,.34,.72,sh=False)
    turned_window(M,rng,0,6.3,z,.42,.56)
    for x in (-2.4,0,2.4):
        turned_window(M,rng,x,4.5,hz+.05,.34,.66,(0,0,1),False); turned_window(M,rng,x,1.55,hz,.36,.6,(0,0,1),False)
    for s in (-1,1):
        for q in (-1.1,1.1): turned_window(M,rng,s*(hx+.05),4.5,q,.32,.64,(s,0,0))
        turned_window(M,rng,s*hx,1.55,0,.4,.66,(s,0,0),False)
        turned_window(M,rng,s*(hx+.05),6.55,0,.3,.42,(s,0,0),False)
    sign_q(M,rng,-3.85,3.3,-hz-.05)
    lamp_bracket(M,rng,-1.3,2.35,-hz); lamp_bracket(M,rng,1.3,2.35,-hz)
    chimney_q(M,rng,-2.8,.8,6.4,8.9); chimney_q(M,rng,2.9,.8,6.4,8.7)
    for x in (-2.7,2.7):
        rod(M,(x,0,-hz-1.0),(x,.74,-hz-1.0),.07,.07,DARKW,4,cap=False); rod(M,(x,.74,-hz-1.0),(x,.82,-hz-1.0),.52,.52,X("#9a6a40"),8 if not FAR else 5)
        if not FAR:
            for s in (-1,1): rod(M,(x+s*.78,0,-hz-1.0),(x+s*.78,.46,-hz-1.0),.2,.22,X("#8a5a34"),5,cap=True)

# ---------------- landmarks
def quay_hall(M,rng):
    """the exchange: broad steps, six columns and a tall clock gable"""
    H0=.9
    ashlar(M,rng,-7,7,-4.4,4.5,0,H0,"fblr",bh=.45)
    face(M,[V(-7,H0,-4.4),V(7,H0,-4.4),V(7,H0,4.5),V(-7,H0,4.5)],V(0,1,0),mix(*ASHLAR,.65),SP)
    for i in range(5):   # steps
        y=H0-(i+1)*.18+.18; z=-4.4-i*.3
        obox(M,(0,y/2,z-.15),(4.6+i*.22,y/2,.15),mix(*ASHLAR,.55+.1*(i%2)) if i else TRIM,paint=SP,skip=((1,-1),(2,1)))
    for x in (-6.2,-3.9,-1.35,1.35,3.9,6.2):   # columns
        obox(M,(x,H0+.12,-3.9),(.42,.12,.42),TRIM,paint=SP)
        rod(M,(x,H0+.2,-3.9),(x,4.95,-3.9),.31,.25,CREAM,8 if not FAR else 5,paint=SP,cap=False)
        obox(M,(x,5.05,-3.9),(.42,.13,.42),TRIM,paint=SP)
    obox(M,(0,5.45,-3.55),(6.75,.28,.75),mix(*ASHLAR,.8),paint=SP)
    beam(M,[V(-6.85,5.8,-4.3),V(0,5.82,-4.3),V(6.85,5.8,-4.3)],.2,TRIM,rng,paint=SP)
    face(M,[V(-6.9,5.75,-4.35),V(6.9,5.75,-4.35),V(6.9,6.35,-2.8),V(-6.9,6.35,-2.8)],norm(V(0,1.5,-.6)),TILE[0],TP)
    tile_slope(M,rng,lambda u,v: V(-6.9+13.8*u,6.45-.62*v,-2.8-1.65*v),13.8,2)
    ashlar(M,rng,-6.6,6.6,-2.8,4.3,H0,3.9,"fblr",bh=.6,bevel=False)
    plaster(M,rng,-6.65,6.65,-2.85,4.35,3.9,7.3)
    with turned(M,0,(0,0,.75)): tile_roof(M,rng,7.15,4.15,7.22,10.0,rows=3,wall=7.3,wx=6.65,wz=3.6)
    # doors and windows
    for x in (-2.6,0,2.6): teal_door(M,rng,(x,H0,-2.8),.8,2.8 if x else 3.2,step=False)
    for x in (-5.1,5.1): turned_window(M,rng,x,2.45,-2.82,.55,.95,sh=False)
    for x in (-5.4,-3.9,3.9,5.4): turned_window(M,rng,x,6.55,-2.86,.4,.55,sh=False,sill=False)
    for x in (-4.6,-1.6,1.6,4.6):
        turned_window(M,rng,x,2.4,4.32,.45,.85,(0,0,1),False); turned_window(M,rng,x,5.6,4.36,.45,.85,(0,0,1),False)
    for s in (-1,1):
        for q in (-.9,2.2):
            turned_window(M,rng,s*6.62,2.4,q,.45,.85,(s,0,0),False); turned_window(M,rng,s*6.67,5.6,q,.45,.85,(s,0,0))
        turned_window(M,rng,s*6.67,8.1,.75,.4,.55,(s,0,0),False)
        x=s*6.3   # pinnacles
        obox(M,(x,6.35,-3.9),(.4,.42,.4),TRIM,paint=SP); rod(M,(x,6.7,-3.9),(x,8.3,-3.9),.3,.04,mix(*ASHLAR,.85),4,paint=SP)
        lump(M,(x,8.4,-3.9),.2,lambda q,d: GOLD[1]*(1+.2*d[1]),rng,0,.02)
        lamp_bracket(M,rng,s*1.35,3.6,-4.2,1.3)
    # clock gable
    zf,zb=-3.55,-2.4
    half=((-2.6,5.7),(-2.6,8.6),(-2.95,8.75),(-2.3,9.1),(-1.85,9.9),(-1.8,10.9),(-2.0,11.05),(-1.25,11.35),(-.75,12.2),(0,12.65))
    edge=list(half)+[(-x,y) for x,y in half[-2::-1]]
    for (a,y),(b,z) in zip(edge,edge[1:]):
        for zz,n in ((zf,NF),(zb,V(0,0,1))):
            face(M,[V(a,y,zz),V(b,z,zz),V(b,5.7,zz),V(a,5.7,zz)],n,[PLASTER,PLASTER,PLASTER*.9,PLASTER*.9],(-.32,1.))
        o=norm(V(y-z,b-a,0))
        face(M,[V(a,y,zf-.14),V(b,z,zf-.14),V(b,z,zb+.1),V(a,y,zb+.1)],o,TILE[1]*.95,TP,both=True)
        beam(M,[V(a,y-.05,zf-.12),V(b,z-.05,zf-.12)],.28,TRIM,rng,paint=SP)
    for x in (-2.55,2.55): beam(M,[V(x,5.8,zf-.06),V(x,8.6,zf-.06)],.34,mix(*ASHLAR,.7),rng,paint=SP)
    c=V(0,9.0,zf-.08); k=20 if not FAR else 8
    ring=lambda r,d: [c+V(np.cos(i*2*np.pi/k)*r,np.sin(i*2*np.pi/k)*r,-d) for i in range(k)]
    face(M,ring(1.45,0),NF,TRIM,SP); face(M,ring(1.22,.05),NF,EAVE,TP); face(M,ring(1.06,.09),NF,X("#fff2cc"),glow=.35)
    for i in range(12):
        a=i*np.pi/6; strip(M,c+V(np.cos(a)*.8,np.sin(a)*.8,-.12),c+V(np.cos(a)*1.0,np.sin(a)*1.0,-.12),NF,.1,DARKW)
    strip(M,c+V(0,0,-.14),c+V(-.42,.4,-.14),NF,.3 if FAR==2 else .14,IRONQ); strip(M,c+V(0,0,-.15),c+V(.3,.82,-.15),NF,.25 if FAR==2 else .09,IRONQ)
    turned_window(M,rng,0,6.85,zf,.62,.72,sh=False)
    rod(M,(0,12.6,-3.0),(0,14.2,-3.0),.12,.03,IRONQ,6); lump(M,(0,13.2,-3.0),.28,lambda q,d: GOLD[1]*(1+.25*d[1]),rng,0,.02)
    with turned(M,np.pi/2,(0,0,-1.0)): tile_roof(M,rng,1.6,2.7,7.6,10.6,rows=4,gable=False,knobs=False)

def quay_tower(M,rng):
    """the square harbour tower with the great amber lamp"""
    def taper(y0,y1,h0,h1,col,paint,block):
        rows=max(1,int(round((y1-y0)/(block if not FAR else 2.2))))
        for r in range(rows):
            a,b=y0+(y1-y0)*r/rows,y0+(y1-y0)*(r+1)/rows; s0,s1=mix(h0,h1,r/rows),mix(h0,h1,(r+1)/rows)
            for dx,dz in ((0,-1),(1,0),(0,1),(-1,0)):
                n=V(dx,0,dz); t=np.cross(V(0,1,0),n)
                k=(3 if block<.6 else 1) if not FAR else 1
                cuts=[-1]+[-1+2*(i+(.5 if r%2 else 0))/k for i in range(k+1) if 0<(i+(.5 if r%2 else 0))<k]+[1]
                for u,v in zip(cuts,cuts[1:]):
                    c=col() ; g=.008 if k>1 else 0
                    face(M,[n*s0+t*u*s0+V(0,a+g,0),n*s0+t*(v-g)*s0+V(0,a+g,0),n*s1+t*(v-g)*s1+V(0,b-g,0),n*s1+t*u*s1+V(0,b-g,0)],n,[c*.93,c*.93,c*1.04,c*1.04],paint)
    taper(0,4.4,2.3,2.05,lambda: mix(*ASHLAR,rng.random()),SP,.46)
    taper(4.4,10.4,2.0,1.72,lambda: PLASTER*(.96+.06*rng.random()),(-.32,1.),1.5)
    plinth_q(M,rng,2.33,2.33)
    for y,h in ((4.4,2.22),(7.6,2.0)):
        for (ax,az),(bx,bz),n in WALLS(-h,h,-h,h).values(): beam(M,[V(ax,y,az),V(bx,y,bz)],.26,TRIM,rng,paint=SP)
    for sx in (-1,1):
        for sz in (-1,1): beam(M,[V(sx*2.03,4.5,sz*2.03),V(sx*1.75,10.35,sz*1.75)],.3,mix(*ASHLAR,.6),rng,paint=SP)
    teal_door(M,rng,(0,0,-2.3),.72,2.6)
    for y,h in ((3.2,2.13),(6.0,1.95),(9.0,1.82)):
        for dx,dz in ((0,-1),(1,0),(0,1),(-1,0)): turned_window(M,rng,dx*h,y,dz*h,.3,.55,(dx,0,dz),y==6.0)
    # gallery
    obox(M,(0,10.55,0),(2.45,.17,2.45),TRIM,paint=SP)
    for dx,dz in ((0,-1),(1,0),(0,1),(-1,0)):
        n=V(dx,0,dz); t=np.cross(V(0,1,0),n)
        for u in (-1.35,-.45,.45,1.35):
            face(M,[n*1.72+t*u+V(0,9.7,0),n*2.35+t*u+V(0,10.4,0),n*1.72+t*u+V(0,10.4,0)],t,mix(*ASHLAR,.5),SP,both=True)
        obox(M,n*2.3+V(0,11.0,0),np.abs(t)*2.4+V(0,.3,0)+np.abs(n)*.12,mix(*ASHLAR,.75),paint=SP)
        beam(M,[n*2.3-t*2.42+V(0,11.34,0),n*2.3+t*2.42+V(0,11.34,0)],.14,TRIM,rng,paint=SP)
    # lamp room
    for sx in (-1,1):
        for sz in (-1,1): obox(M,(sx*1.2,11.85,sz*1.2),(.21 if FAR else .17,1.15,.21 if FAR else .17),TRIM,paint=SP)
    k=8
    prof=((11.2,.55),(11.6,1.1),(12.3,1.1),(12.85,.55))
    for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
        for i in range(k):
            a,b=(i+.5)*2*np.pi/k,(i+1.5)*2*np.pi/k
            face(M,[V(np.cos(a)*r0,y0,np.sin(a)*r0),V(np.cos(b)*r0,y0,np.sin(b)*r0),V(np.cos(b)*r1,y1,np.sin(b)*r1),V(np.cos(a)*r1,y1,np.sin(a)*r1)],norm(V(np.cos((a+b)/2),0,np.sin((a+b)/2))),X("#f0860c") if i%2 else X("#ffb028"),glow=.7)
    obox(M,(0,11.0,0),(.5,.32,.5),mix(*ASHLAR,.4),paint=SP)
    for dx,dz in ((0,-1),(1,0),(0,1),(-1,0)):
        n=V(dx,0,dz); t=np.cross(V(0,1,0),n)
        obox(M,n*1.3+V(0,13.0,0),np.abs(t)*1.45+V(0,.14,0)+np.abs(n)*.1,TRIM,paint=SP)
    pyramid(M,rng,(0,0),2.1,13.1,15.0,rows=4,flare=.16)

def quay_arch(M,rng):
    """the land gate: 6 m wide, 5 m clear, a tiled cap and a lamp on each face of the keystone"""
    top=6.0
    for s,n in ((-1,NF),(1,V(0,0,1))):
        arch_wall(M,rng,(0,0,s*.8),3.0,3.6,1.4,top,1.6,n,thick=.8,ring=.42)
    for s in (-1,1):
        ashlar_end=[((s*4.6,0,-.8*s),(0,0,1.6*s))]
        for o,u in ashlar_end:
            face(M,[V(*o)+V(-.015*s,0,0),V(*o)+V(*u)+V(-.015*s,0,0),V(*o)+V(*u)+V(-.015*s,top,0),V(*o)+V(-.015*s,top,0)],V(s,0,0),ASHLAR[0]*.8,SP)
            for r in range(14 if not FAR else 4):
                h=top/(14 if not FAR else 4); c=mix(*ASHLAR,rng.random())
                face(M,[V(*o)+V(0,r*h+.01,0),V(*o)+V(*u)+V(0,r*h+.01,0),V(*o)+V(*u)+V(0,(r+1)*h-.01,0),V(*o)+V(0,(r+1)*h-.01,0)],V(s,0,0),c,SP)
        for zz in (-.95,.95):   # buttress foot
            obox(M,(s*3.85,.28,zz),(.72,.28,.18),mix(*ASHLAR,.25),paint=SP,skip=((1,-1),(2,-np.sign(zz))))
    for zz,n in ((-.87,NF),(.87,V(0,0,1))):
        beam(M,[V(-4.7,top,zz),V(4.7,top,zz)],.3,TRIM,rng,paint=SP)
        obox(M,(0,5.22,zz),(.26,.34,.09),TRIM,paint=SP)
        lamp_bracket(M,rng,0,5.3,zz,1.9,tuple(n))
    tile_roof(M,rng,4.9,1.25,top+.05,top+1.15,rows=3,gable=True,wall=top,wx=4.6,wz=.82,col=ASHLAR[1])

# ---------------- walls: 4 m pieces that join; the stone pattern repeats every 4 m
def courses(M,a,b,n,s0,y0,y1,bh,seed=5,wet=None):
    """coursed stone from a to b (level points); s0 = where a lies in the 4 m pattern"""
    a,b,n=V(*a),V(*b),V(*n); L=np.linalg.norm(b-a); t=(b-a)/L
    rows=max(1,int(round((y1-y0)/bh))); h=(y1-y0)/rows
    face(M,[a+V(0,y0,0),b+V(0,y0,0),b+V(0,y1,0),a+V(0,y1,0)],n,ASHLAR[0]*.66,SP)
    for r in range(rows):
        g=np.random.default_rng(seed*100+r); w=g.uniform(.6,1.1,8); k=0
        cuts=[g.uniform(0,.6)]
        while cuts[-1]+w[k]<cuts[0]+3.6: cuts.append(cuts[-1]+w[k]); k+=1
        tone=g.random(len(cuts))
        ya,yb=y0+r*h,y0+(r+1)*h
        for base in (-4,0,4,8):
            for i,c0 in enumerate(cuts):
                c1=cuts[i+1] if i+1<len(cuts) else cuts[0]+4
                p,q=c0+base-s0,c1+base-s0
                e0,e1=max(p,0),min(q,L)
                if e1-e0<.01: continue
                c=mix(*ASHLAR,tone[i]); c2=c
                if wet is not None:
                    wk=smooth(wet+.25,wet-.25,(ya+yb)/2); c=mix(c,X("#56644a"),wk*.75)*(1-.18*wk)
                e0+=.012 if p>=0 else 0; e1-=.012 if q<=L else 0
                face(M,[a+t*e0+V(0,ya+.012,0)+n*.03,a+t*e1+V(0,ya+.012,0)+n*.03,a+t*e1+V(0,yb-.012,0)+n*.03,a+t*e0+V(0,yb-.012,0)+n*.03],n,[c*.93,c*.93,c*1.06,c*1.06],SP)

def coping(M,a,b,n,y=0.,w=.34,over=.14,n4=4):
    """the edge stones along the top of a wall face, their top at y"""
    a,b,n=V(*a),V(*b),V(*n); L=np.linalg.norm(b-a); t=(b-a)/L
    k=max(1,int(round(L)))
    o,inn,lo=n*(over-.015),-n*(w-over),V(0,y-.025,0)
    face(M,[a+o+lo,b+o+lo,b+inn+lo,a+inn+lo],V(0,1,0),ASHLAR[0]*.8,SP)   # mortar under the joints
    face(M,[a+o+V(0,y-.19,0),b+o+V(0,y-.19,0),b+o+lo,a+o+lo],n,ASHLAR[0]*.8,SP)
    for i in range(k):
        c=mix(TRIM,ASHLAR[1],.25+.4*(i%2)); p,q=a+t*(L*i/k+.01),a+t*(L*(i+1)/k-.01)
        o,inn=n*over,-n*(w-over)
        face(M,[p+o+V(0,y,0),q+o+V(0,y,0),q+inn+V(0,y,0),p+inn+V(0,y,0)],V(0,1,0),c,SP)
        face(M,[p+o+V(0,y-.2,0),q+o+V(0,y-.2,0),q+o+V(0,y,0),p+o+V(0,y,0)],n,c*.9,SP)
        face(M,[p+V(0,y-.2,0),q+V(0,y-.2,0),q+o+V(0,y-.2,0),p+o+V(0,y-.2,0)],V(0,-1,0),c*.6,SP,both=True)

def paving(M,x0,x1,z0,z1,y=-.004,seed=9):
    face(M,[V(x0,y-.02,z0),V(x1,y-.02,z0),V(x1,y-.02,z1),V(x0,y-.02,z1)],V(0,1,0),ASHLAR[0]*.8,SP)
    for r,(a,b) in enumerate(((z0,(z0+z1)/2),((z0+z1)/2,z1))):
        g=np.random.default_rng(seed+r); tone=g.random(4)
        for i in range(-3,4):
            p,q=max(x0,i+.5*r),min(x1,i+1+.5*r)
            if q-p<.02: continue
            c=mix(*ASHLAR,.35+.6*tone[i%4])
            face(M,[V(p+.008,y,a+.008),V(q-.008,y,a+.008),V(q-.008,y,b-.008),V(p+.008,y,b-.008)],V(0,1,0),c,SP)

def ring_iron(M,rng,x,y,z,r=.2):
    rod(M,(x,y+r,z),(x,y+r,z-.14),.07,.06,IRONQ,6)
    pts=[V(x+np.cos(a)*r,y+np.sin(a)*r,z-.14) for a in np.linspace(0,2*np.pi,11)]
    for a,b in zip(pts,pts[1:]): rod(M,a,b,.034,.034,IRONQ*1.2,4,cap=False)

def weed(M,rng,x,z,n=(0,0,-1),y=-1.3):
    n=V(*n); t=np.cross(V(0,1,0),n)
    for i in range(6):
        o=V(x,y+rng.uniform(-.12,.06),z)+t*rng.uniform(-.28,.28)+n*.05; w=rng.uniform(.05,.09); L=rng.uniform(.28,.6)
        c=mix(X("#3c5a34"),X("#77903c"),rng.random())
        face(M,[o-t*w,o+t*w,o+t*w*.2+n*.04-V(0,L,0)],n,c,(-.45,.2),both=True)

def wall_body(M,rng,rings=True):
    courses(M,(-2,0,-.6),(2,0,-.6),(0,0,-1),0,-3.0,-.2,.4,wet=-1.45)
    courses(M,(2,0,.6),(-2,0,.6),(0,0,1),0,-3.0,-.02,.6,seed=7)
    coping(M,(-2,0,-.6),(2,0,-.6),(0,0,-1))
    paving(M,-2,2,-.4,.6)
    for x in (-1.3,.2,1.45): weed(M,rng,x,-.66)
    if rings:
        for x in (-.95,1.05): ring_iron(M,rng,x,-.78,-.62)

def quay_wall(M,rng):
    wall_body(M,rng)

def quay_stairs(M,rng):
    """the same wall, with a flight down its face to the water: the head at -X, the foot at +X"""
    wall_body(M,rng,False)
    ring_iron(M,rng,1.7,-.45,-.62,.16)
    z0,z1=-.66,-1.75
    obox(M,(-1.65,-.1,(z0+z1)/2),(.34,.1,(z0-z1)/2),TRIM,paint=SP)
    courses(M,(-1.99,0,z1),(-1.31,0,z1),(0,0,-1),0,-3.0,-.2,.4,seed=11,wet=-1.45)
    courses(M,(-1.99,0,z0),(-1.99,0,z1),(-1,0,0),0,-3.0,-.2,.4,seed=13,wet=-1.45)
    n=11; dx=3.2/n
    for i in range(n):
        x=-1.31+i*dx; y=-.19*(i+1); c=mix(*ASHLAR,.45+.5*rng.random())
        if y<-1.45: c=mix(c,X("#56644a"),.7)*.82
        face(M,[V(x,y,z0),V(x+dx,y,z0),V(x+dx,y,z1),V(x,y,z1)],V(0,1,0),c,SP)
        face(M,[V(x,y,z0),V(x,y,z1),V(x,y+.19,z1),V(x,y+.19,z0)],V(1,0,0),c*.8,SP)
        yy=-3.
        while yy<y-.02:
            t=min(y,yy+.4)
            if y-t<.12: t=y
            wk=smooth(-1.2,-1.7,(yy+t)/2); cc=mix(*ASHLAR,rng.random()); cc=mix(cc,X("#56644a"),wk*.75)*(1-.18*wk)
            face(M,[V(x+.008,yy+.012,z1),V(x+dx-.008,yy+.012,z1),V(x+dx-.008,t-.012,z1),V(x+.008,t-.012,z1)],NF,cc,SP); yy=t
        face(M,[V(x,-3,z1+.02),V(x+dx,-3,z1+.02),V(x+dx,y,z1+.02),V(x,y,z1+.02)],NF,ASHLAR[0]*.6,SP)
    y=-.19*n
    face(M,[V(1.89,-3,z0),V(1.89,-3,z1),V(1.89,y,z1),V(1.89,y,z0)],V(1,0,0),mix(*ASHLAR,.2)*.7,SP)
    for x in (-.4,.9): weed(M,rng,x,z1-.03)

def quay_wall_corner(M,rng):
    """the outer corner: faces -Z and +X, joins a wall at x=-2 and one (turned a quarter) at z=+2"""
    courses(M,(-2,0,-.6),(.6,0,-.6),(0,0,-1),0,-3.0,-.2,.4,wet=-1.45)
    courses(M,(.6,0,-.6),(.6,0,2),(1,0,0),1.4,-3.0,-.2,.4,wet=-1.45)
    courses(M,(-.6,0,.6),(-2,0,.6),(0,0,1),0,-3.0,-.02,.6,seed=7)
    courses(M,(-.6,0,2),(-.6,0,.6),(-1,0,0),0,-3.0,-.02,.6,seed=7)
    coping(M,(-2,0,-.6),(.4,0,-.6),(0,0,-1))
    coping(M,(.6,0,-.4),(.6,0,2),(1,0,0))
    obox(M,(.57,-.1,-.57),(.17,.1,.17),TRIM,paint=SP)
    paving(M,-2,.4,-.4,.6)
    with turned(M,-np.pi/2): paving(M,.6,2,-.4,.6)
    for y in np.linspace(-2.8,-.45,6): obox(M,(.6,y,-.6),(.09,.21,.09),mix(*ASHLAR,.9 if y>-1.45 else .2),paint=SP)
    weed(M,rng,-1.0,-.66); weed(M,rng,.66,.9,(1,0,0))
    ring_iron(M,rng,-.8,-.78,-.62)

def quay_wall_town(M,rng):
    """4 m of town wall, 3 m high under a tiled cap"""
    for s in (-1,1):
        a,b=(2*s,0,.45*s),(-2*s,0,.45*s)
        courses(M,a,b,(0,0,s),0,-.4,2.75,.45,seed=21+s)
        for x0 in (-2,0): obox(M,(x0+1,.2,s*.52),(.995,.2,.09),mix(*ASHLAR,.2),paint=SP,skip=((1,-1),(0,1),(0,-1),(2,-s)))
        tile_slope(M,rng,lambda u,v,s=s: V(-2+4*u,3.3-.52*v,s*.72*v),4.0,2)
        face(M,[V(-2,2.74,s*.45),V(2,2.74,s*.45),V(2,2.76,s*.72),V(-2,2.76,s*.72)],V(0,-1,0),EAVE*.7,TP,both=True)
    wave_ridge(M,rng,lambda t: V(-2+4*t,3.3,0),.3,6,knobs=False)

# ---------------- the harbour
def quay_crane(M,rng):
    """a treadwheel crane on a stone foot, its jib out over -Z"""
    wd=X("#8a5c38"); wl=X("#b07c4a")
    ashlar(M,rng,-1.5,1.5,-1.4,1.6,0,.45,"fblr",bh=.45)
    face(M,[V(-1.5,.45,-1.4),V(1.5,.45,-1.4),V(1.5,.45,1.6),V(-1.5,.45,1.6)],V(0,1,0),mix(*ASHLAR,.55),SP)
    beam(M,[V(0,.45,.2),V(0,4.9,.2)],.36,wd,rng)
    for x,z in ((-1.1,-.6),(1.1,-.6),(0,1.45)): beam(M,[V(x,.45,z),V(0,3.0,.2)],.2,wd*.9,rng)
    beam(M,[V(0,3.5,1.35),V(0,4.3,.2),V(0,5.9,-1.8),V(0,6.35,-3.0)],.26,wl,rng)
    beam(M,[V(0,2.7,0),V(0,5.45,-1.25)],.18,wd,rng)
    beam(M,[V(0,4.9,.2),V(0,6.3,-2.95)],.06,X("#c2a772"),rng)
    beam(M,[V(0,4.9,.2),V(0,3.5,1.35)],.06,X("#c2a772"),rng)
    for x in (-.62,.62):   # treadwheel
        k=14 if not FAR else 7
        pts=[V(x,2.0+np.sin(a)*1.25,.75+np.cos(a)*1.25) for a in np.linspace(0,2*np.pi,k+1)]
        for a,b in zip(pts,pts[1:]): beam(M,[a,b],.17,wl,rng)
        for i in range(0,k,2): beam(M,[V(x,2.0,.75),pts[i]],.09,wd,rng)
    if not FAR:
        for i in range(14):
            a=i*2*np.pi/14; y,z=2.0+np.sin(a)*1.25,.75+np.cos(a)*1.25
            beam(M,[V(-.62,y,z),V(.62,y,z)],.07,wd,rng)
    rod(M,(-.85,2.0,.75),(.85,2.0,.75),.1,.1,IRONQ,8)
    for x in (-.72,.72): beam(M,[V(x,.45,1.5),V(x,2.05,.75),V(x,.45,0)],.16,wd*.85,rng)
    rod(M,(-.16,6.35,-3.0),(.16,6.35,-3.0),.2,.2,IRONQ,8)
    beam(M,[V(0,6.3,-3.18),V(0,3.0,-3.18)],.055,X("#c2a772"),rng)
    for dx in (-.42,.42):
        for dz in (-.42,.42): beam(M,[V(0,3.0,-3.18),V(dx,2.25,-3.18+dz)],.04,X("#c2a772"),rng)
    obox(M,(0,1.82,-3.18),(.47,.43,.47),X("#a87844"),paint=(-.55,.18))
    for y in (1.5,2.14): obox(M,(0,y,-3.18),(.5,.06,.5),wd,paint=(-.55,.18))
    obox(M,(0,3.55,1.45),(.42,.36,.36),mix(*ASHLAR,.3),paint=SP)
    with turned(M,0,(0,0,.2)): pyramid(M,rng,(0,0),.55,4.95,5.55,rows=2,flare=.05,finial=False,verge=EAVE)
    lamp_bracket(M,rng,0,3.1,.0,.9)

def quay_ship(M,rng):
    """a two-masted trader at her berth, sails furled; y=0 is the waterline, the bow towards +X"""
    L,B=11.0,3.4
    n=14 if not FAR else 8 if FAR==1 else 5
    wd=X("#7a4a2c"); dk=X("#4e3020")
    def sec(u):
        w=B/2*np.sin(np.pi*(u*.86+.09))**.6*(1-.12*(u<.08))
        deck=1.25+.75*max(0,(.3-u)/.3)**.7+.7*max(0,(u-.72)/.28)**1.6
        keel=-.75+.75*max(0,(u-.82)/.18)**2+.3*max(0,(.14-u)/.14)
        return [(w*.12,keel),(w*.78,keel+.28),(w*.97,.12),(w,.55),(w*.96,deck),(w*.95,deck+.42)]
    xs=[-L/2+L*i/n for i in range(n+1)]; S=[sec(i/n) for i in range(n+1)]
    cols=(dk*.7,dk,wd*.95,wd*1.18,X("#a8472c"))
    for i in range(n):
        for side in (-1,1):
            for k in range(5):
                q=[V(xs[i],S[i][k][1],side*S[i][k][0]),V(xs[i+1],S[i+1][k][1],side*S[i+1][k][0]),V(xs[i+1],S[i+1][k+1][1],side*S[i+1][k+1][0]),V(xs[i],S[i][k+1][1],side*S[i][k+1][0])]
                nn=norm(np.cross(q[2]-q[0],q[3]-q[1])); nn=nn if nn[2]*side>0 else -nn
                face(M,q,nn,cols[k]*(.93+.14*rng.random()),BOARD)
            face(M,[V(xs[i],S[i][4][1],side*(S[i][4][0]-.06)),V(xs[i+1],S[i+1][4][1],side*(S[i+1][4][0]-.06)),V(xs[i+1],S[i+1][5][1],side*(S[i+1][5][0]-.06)),V(xs[i],S[i][5][1],side*(S[i][5][0]-.06))],V(0,0,-side),wd*.8,BOARD,both=True)
            for k,w_,c in ((5,.13,X("#e8cf9a")),(3,.1,X("#f0b040"))):
                beam(M,[V(xs[i],S[i][k][1],side*S[i][k][0]),V(xs[i+1],S[i+1][k][1],side*S[i+1][k][0])],w_,c,rng)
        face(M,[V(xs[i],S[i][4][1],S[i][4][0]),V(xs[i+1],S[i+1][4][1],S[i+1][4][0]),V(xs[i+1],S[i+1][4][1],-S[i+1][4][0]),V(xs[i],S[i][4][1],-S[i][4][0])],V(0,1,0),X("#b08a5c")*(.92+.12*(i%2)),BOARD)
    for i,s in ((0,-1),(n,1)):
        w=S[i]; face(M,[V(xs[i],y,z) for z,y in w]+[V(xs[i],y,-z) for z,y in w[::-1]],V(s,0,0),wd*.85,BOARD,both=True)
    beam(M,[V(L/2,-.1,0),V(L/2+.32,1.6,0),V(L/2+.3,2.9,0)],.2,dk,rng)
    beam(M,[V(L/2,2.3,0),V(L/2+1.9,3.3,0)],.17,wd,rng)   # bowsprit
    # stern cabin with amber windows
    top=S[0][4][1]
    obox(M,(-4.15,top+.5,0),(1.05,.5,1.0),wd*1.05,paint=(-.55,.18))
    obox(M,(-4.15,top+1.07,0),(1.18,.07,1.13),X("#e8cf9a"),paint=(-.55,.18))
    for z in (-.45,.45): amber_window(M,rng,(-5.22,top+.52,z),.24,.32,(-1,0,0),shutters=False,sill=False)
    for s in (-1,1): amber_window(M,rng,(-4.3,top+.52,s*1.01),.22,.3,(0,0,s),shutters=False,sill=False)
    teal_door(M,rng,(-3.09,top,0),.28,.95,(1,0,0),step=False)
    amber_lamp(M,(-5.2,top+1.55,0),1.3)
    cloth=X("#f0e2c0")
    for x,h in ((-1.5,8.2),(2.0,7.2)):
        rod(M,(x,.9,0),(x,h,0),.16,.08,wd*1.1,8 if not FAR else 4)
        for y,half in ((h*.55,2.0),(h*.82,1.45)):
            rod(M,(x+.15,y,-half),(x+.15,y,half),.06,.06,wd,6 if not FAR else 3)
            k=5 if not FAR else 2
            pts=[V(x+.2,y-.14-.05*(i%2),-half*.92+2*half*.92*i/k) for i in range(k+1)]
            for a,b in zip(pts,pts[1:]):
                rod(M,a,(a+b)/2-V(0,.09,0),.14,.2,cloth*(.95+.08*rng.random()),7 if not FAR else 4,paint=(-.45,.2),cap=False)
                rod(M,(a+b)/2-V(0,.09,0),b,.2,.14,cloth*(.95+.08*rng.random()),7 if not FAR else 4,paint=(-.45,.2),cap=False)
            if not FAR:
                for p in pts[1:-1]: rod(M,p+V(0,0,-.02),p+V(0,0,.02),.17,.17,wd*.7,7,cap=False)
        face(M,[V(x,h,0),V(x-.9,h-.18,0),V(x,h-.42,0)],V(0,0,1),X("#d8542c"),(-.45,.2),both=True)
        if not FAR:
            for side in (-1,1):
                for dx in (-.55,.25): beam(M,[V(x,h*.84,0),V(x+dx,1.7,side*1.55)],.035,dk,rng)
    if not FAR:
        beam(M,[V(2.0,7.1,0),V(L/2+1.85,3.3,0)],.035,dk,rng); beam(M,[V(-1.5,8.1,0),V(2.0,4.2,0)],.035,dk,rng)
        beam(M,[V(-1.5,8.1,0),V(-5.0,top+1.1,0)],.035,dk,rng)
        for c,r in (((.2,1.55,.6),.3),((.5,1.55,-.5),.26)): barrel_(M,rng,(c[0],1.25,c[2]),.7)
        obox(M,(-.1,1.48,-.35),(.3,.23,.3),X("#a87844"),yaw=.3,paint=(-.55,.18))
        for s in (-1,1): lump(M,(4.2,1.35,s*1.3),.16,lambda p,d: IRONQ*(1+.3*d[1]),rng,0,.04)

def quay_awning(M,rng):
    """a market stall under striped teal cloth"""
    wd=X("#8a5c38")
    for x in (-1.45,1.45):
        beam(M,[V(x,0,-.75),V(x,2.15,-.75)],.11,wd,rng); beam(M,[V(x,0,.75),V(x,2.65,.75)],.11,wd,rng)
    k=7
    for i in range(k):
        a,b=-1.65+3.3*i/k,-1.65+3.3*(i+1)/k; c=QTEAL2 if i%2==0 else CREAM
        P=lambda x,v: V(x,2.75-.62*v-.12*np.sin(np.pi*v),.85-1.95*v)
        for v0,v1 in ((0,.5),(.5,1)): face(M,[P(a,v0),P(b,v0),P(b,v1),P(a,v1)],norm(V(0,1,-.35)),c*(1-.08*v0),(-.45,.2),both=True)
        face(M,[P(a,1),P(b,1),P((a+b)/2,1)-V(0,.24,0)],NF,c*.85,(-.45,.2),both=True)
    obox(M,(0,.82,-.45),(1.35,.05,.42),X("#a87448"),paint=(-.55,.18))
    obox(M,(0,.4,-.82),(1.3,.37,.03),QTEAL,paint=(-.45,.2))
    for x in (-1.25,1.25): obox(M,(x,.39,-.1),(.06,.39,.06),wd,paint=(-.55,.18))
    for i,x in enumerate((-.95,-.15,.7)):
        obox(M,(x,.95,-.45),(.34,.08,.28),wd*1.1,paint=(-.55,.18))
        col=(X("#e87830"),X("#c8d058"),X("#c8485c"))[i]
        for j in range(9): bloom_q(M,rng,(x-.22+(j%3)*.22+rng.uniform(-.03,.03),1.08+.03*(j==4),-.62+(j//3)*.17),.1,col,.08)
    for i,c in enumerate((X("#d8a040"),X("#b8503c"),X("#f0e2c0"))):
        rod(M,(.35,.96,-.28+i*.18),(1.2,.96,-.3+i*.18),.085,.085,c,8,paint=(-.45,.2))
    barrel_(M,rng,(-1.75,0,.35),.8)
    amber_lamp(M,(1.45,1.75,-.92),.75)

def quay_fountain(M,rng):
    """a round basin; in it an Archelisk, rearing with its garden on its back, spouting"""
    k=16
    def ring(r,y): return [V(np.cos(i*2*np.pi/k)*r,y,np.sin(i*2*np.pi/k)*r) for i in range(k)]
    prof=((2.15,0),(2.15,.12),(1.98,.16),(1.98,.55),(2.12,.62),(2.12,.76),(1.72,.76),(1.72,.3))
    for j,((r0,y0),(r1,y1)) in enumerate(zip(prof,prof[1:])):
        a,b=ring(r0,y0),ring(r1,y1); tone=[rng.random() for _ in range(k)]
        for i in range(k):
            m=(i+1)%k; q=[a[i],a[m],b[m],b[i]]; rad=norm((a[i]+a[m])*V(1,0,1))
            nn=norm(rad*(y1-y0)+V(0,r0-r1,0)) if abs(y1-y0)+abs(r0-r1)>0 else rad
            face(M,q,nn,(TRIM if j in (4,5) else mix(*ASHLAR,tone[i]))*(.8 if j==6 else 1),SP)
    face(M,ring(1.73,.62),V(0,1,0),X("#3f9aa6"),(0,0),glow=.06)
    # the beast: stone painted in its own colours
    hide=X("#8a5a68"); belly=X("#e9d8aa")
    skin=lambda p,d: mix(hide,belly,smooth(.05,.6,-d[2]))*(1+.14*d[1])
    spine=[V(.85,.45,.75),V(.5,.75,.55),V(0,.85,.3),V(-.05,1.15,0),V(0,1.65,-.18),V(0,2.2,-.22),V(0,2.55,-.34)]
    limb(M,spine,[.14,.36,.66,.6,.42,.3,.27],skin,12)
    lump(M,(0,2.66,-.46),.4,skin,rng,1,.02,0,.9)
    lump(M,(0,2.52,-.78),.22,lambda p,d: mix(hide*.9,belly,.8 if d[1]<.3 else .3),rng,1,.02,0,.8)
    lump(M,(0,2.63,-.98),.08,lambda p,d: X("#3a2830"),rng,0,.02)
    for s in (-1,1):
        lump(M,(s*.22,2.83,-.73),.07,lambda p,d: X("#241820"),rng,0,.02)
        lump(M,(s*.34,2.93,-.34),.1,skin,rng,0,.05)
        rod(M,(s*.12,2.43,-.9),(s*.15,2.12,-.93),.055,.012,X("#fff4dc"),6)
        for dy,sp in ((.04,.34),(-.04,.26),(-.1,.14)):
            rod(M,(s*.14,2.5+dy*.5,-.95),(s*.14+s*.42,2.5+dy*.5-sp*.5,-.9),.014,.006,X("#f4ecd8"),3,cap=False)
        limb(M,[V(s*.45,1.3,-.2),V(s*.85,.95,-.5),V(s*1.05,.72,-.82)],[.24,.17,.07],skin,7)
        limb(M,[V(.85,.45,.75),V(1.05+s*.3,.62,.9+s*.05),V(1.2+s*.5,.86,.95+s*.3)],[.15,.11,.03],skin,6)
    green=X("#62c48a")*.82
    for i in range(24):
        y=rng.uniform(1.0,2.0); a=rng.uniform(-1.1,1.1); r=np.interp(y,[1.0,1.6,2.0],[.64,.42,.32])
        o=V(np.sin(a)*r,y,np.interp(y,[1.0,1.6,2.2],[.1,-.18,-.22])+np.cos(a)*r)
        out=norm(V(np.sin(a),.4,np.cos(a))); side=norm(np.cross(out,V(0,1,0))); tip=o+out*.3+V(0,.22,0)
        face(M,[o,o+out*.14+side*.13+V(0,.1,0),tip,o+out*.14-side*.13+V(0,.1,0)],out,green*rng.uniform(.8,1.2),(-.45,.2),both=True)
        if i%3==0: bloom_q(M,rng,o+out*.14,.11,[X("#ffd060"),X("#f08a9a"),X("#fff2e0")][(i//3)%3],.1)
    for i in range(9):   # a wreath round its neck
        a=np.pi+(i-4)*.34; o=V(np.sin(a)*.33,2.12-.2*np.cos((i-4)*.36),-.2+np.cos(a)*.33); out=norm(V(np.sin(a),.2,np.cos(a))); side=norm(np.cross(out,V(0,1,0)))
        face(M,[o+side*.15,o+V(0,.13,0)+out*.08,o-side*.15,o-V(0,.17,0)+out*.1],out,green*rng.uniform(.85,1.25),(-.45,.2),both=True)
        if i%2==0: bloom_q(M,rng,o+out*.12,.11,[X("#ffd060"),X("#f08a9a"),X("#fff2e0")][(i//2)%3],.1)
    jet=[V(0,2.5,-1.0),V(0,2.55,-1.2),V(0,2.3,-1.38),V(0,1.75,-1.5),V(0,.66,-1.57)]
    for a,b,w0,w1 in zip(jet,jet[1:],(.04,.05,.06,.08),(.05,.06,.08,.13)):
        rod(M,a,b,w0,w1,X("#c8f4f0"),5,paint=(0,0),cap=False,glow=.15)
    for i in range(7): bloom_q(M,rng,(np.cos(i*.9)*.18,.66,-1.57+np.sin(i*.9)*.18),.06,X("#e0fcf8"),.2)
    for i in range(10):
        a=i*.63+.2; lump(M,(np.cos(a)*rng.uniform(.7,1.1),.58,.25+np.sin(a)*rng.uniform(.6,1.0)),rng.uniform(.12,.22),lambda p,d: mix(*ASHLAR,.2)*(1+.2*d[1]),rng,0,.2,0,.7)

def quay_lamp(M,rng):
    """an iron post with an amber globe"""
    rod(M,(0,0,0),(0,.16,0),.24,.2,mix(*ASHLAR,.4),8,paint=SP)
    rod(M,(0,.14,0),(0,.5,0),.12,.07,IRONQ,8)
    rod(M,(0,.45,0),(0,2.72,0),.058,.045,IRONQ,7)
    for y in (.9,2.45): rod(M,(0,y,0),(0,y+.06,0),.095,.095,GOLD[0],7)
    for s in (-1,1):
        pts=[V(0,2.45,0),V(s*.24,2.56,0),V(s*.3,2.74,0),V(s*.2,2.82,0)]
        for a,b in zip(pts,pts[1:]): rod(M,a,b,.02,.02,IRONQ,4,cap=False)
    rod(M,(0,2.7,0),(0,2.8,0),.09,.15,IRONQ,8)
    amber_lamp(M,(0,2.98,0),1.45)
    rod(M,(0,3.18,0),(0,3.3,0),.04,.008,GOLD[1],5)

def quay_planter(M,rng):
    """a stone trough with a clipped bush and flowers"""
    for y0,y1,hx,hz,c in ((0,.1,.66,.34,.3),(.1,.5,.72,.4,.7),(.5,.6,.8,.48,1.)):
        obox(M,(0,(y0+y1)/2,0),(hx,(y1-y0)/2,hz),mix(*ASHLAR,c),paint=SP)
    for x in (-.45,0,.45): obox(M,(x,.3,-.41),(.15,.13,.015),TRIM,paint=SP)
    face(M,[V(-.68,.61,-.37),V(.68,.61,-.37),V(.68,.61,.37),V(-.68,.61,.37)],V(0,1,0),X("#5a4030"),(0,0))
    for x,y,r in ((-.28,.86,.3),(.3,.82,.26),(0,1.12,.22)):
        lump(M,(x,y,0),r,lambda p,d: mix(X("#44703a"),X("#8cb04e"),.5+.5*d[1]),rng,0,.14)
    flowers_q(M,rng,-.72,.72,.7,-.34,6)

def amphora(M,rng,c,s=1.,tilt=0.):
    """a two-handled jar of fired clay"""
    with turned(M,0,c):
        col=mix(*TILE,.5+.5*rng.random())
        prof=((0,.09),(.14,.17),(.42,.23),(.62,.17),(.74,.08),(.9,.08),(.95,.12))
        for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
            rod(M,(y0*tilt*s,y0*s,0),(y1*tilt*s,y1*s,0),r0*s,r1*s,col*(.75 if y0==.42 else 1),8,paint=TP,cap=y0>.8)
        for k in (-1,1):
            pts=[V(k*.08*s,.86*s,0),V(k*.21*s,.8*s,0),V(k*.19*s,.6*s,0)]
            for a,b in zip(pts,pts[1:]): rod(M,a+V(.8*tilt*s,0,0),b+V(.7*tilt*s,0,0),.025*s,.025*s,col*.9,4,paint=TP,cap=False)

def quay_goods(M,rng):
    """crates, amphorae and rolled cloth waiting on the quay"""
    wd=X("#a87844")
    for c,h,yaw in (((-.55,0,.15),.36,.15),((.2,0,.3),.3,-.2),((-.45,.72,.18),.26,.45)):
        obox(M,V(*c)+V(0,h,0),(h,h,h),wd*(.9+.2*rng.random()),yaw=yaw,paint=(-.55,.18))
        for y in (.07,2*h-.07): obox(M,V(*c)+V(0,y,0),(h+.025,.055,h+.025),wd*.68,yaw=yaw,paint=(-.55,.18))
    amphora(M,rng,(.85,0,-.05)); amphora(M,rng,(.62,0,-.45),.82); amphora(M,rng,(1.12,0,.4),.9)
    for i,(y,z,c) in enumerate(((.11,-.45,"#d8a040"),(.11,-.66,"#b8503c"),(.3,-.555,"#f0e2c0"))):
        rod(M,(-.95+i*.04,y,z),(.15+i*.03,y,z),.11,.11,X(c),9,paint=(-.45,.2))
        for x in (-.7,-.1): rod(M,(x,y,z),(x+.05,y,z),.116,.116,X("#8a6a3a"),9,cap=False)

def _pruned(fn):
    def build(M,rng): fn(M,rng); prune(M)
    build.__doc__=fn.__doc__; return build
for _n in ("quay_house_a","quay_house_b","quay_house_c","quay_house_d","quay_corner","quay_hall","quay_inn"): globals()[_n]=_pruned(globals()[_n])

NAMES=("quay_house_a","quay_house_b","quay_house_c","quay_house_d","quay_corner","quay_hall","quay_tower","quay_inn","quay_arch",
    "quay_wall","quay_wall_corner","quay_stairs","quay_wall_town","quay_crane","quay_ship","quay_awning","quay_fountain","quay_lamp","quay_planter","quay_goods")
STAND=("quay_house_a","quay_house_b","quay_house_c","quay_house_d","quay_corner","quay_hall","quay_tower","quay_inn","quay_arch","quay_ship")
