"""The weakest, group four: a leech with a ruby bead, its grown form under a hem of light,
a boulder with a foghorn, a seal under a lava wave and a skipping stone with fins."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import bake, _one, closed, leaf
from hand import INK, WHITE, cmap, paint_on, part, face, chain, pipe, lump, sheet, finish, cols_of, clump
from hand7 import seal, flipper_spots, whisk
from hand15 import ring
from hand16 import lids
from hand22 import _oval

def _nearest(M,pairs):
    """weights by z along a chain: pairs = (z, bone)"""
    zs=[z for z,_ in pairs]; ids=[M.names.index(b) for _,b in pairs]
    def w(p):
        out=np.zeros(len(M.names))
        for k,i in enumerate(ids): out[i]+=np.interp(p[2],zs,[1. if j==k else 0. for j in range(len(zs))])
        return out
    return w

# ------------------------------------------------------------------ sluve: a little leech that wears what it drinks as one ruby bead
def sluve(b,s,J,M,rng):
    rose,cream,lime=cols_of(b); dk=lids(rose); wine=mix(rose,hexc("#38041c"),.5); ruby=hexc("#e01840"); glass=hexc("#ffc8d4")
    wh=_one(M,"head")
    H=V(0,.82,-.50)
    path=[V(-.05,.10,1.02),V(.06,.13,.70),V(0,.20,.36),V(0,.20,.05),V(0,.30,-.22),V(0,.58,-.38),H]
    radii=(.030,.095,.17,.18,.125,.095,.13); bones=("tail2","tail1","root","root","chest","neck")
    for a,c,r0,r1,bn in zip(path,path[1:],radii,radii[1:],bones): s.cone(a,c,r0,r1,bn,"body",.06)
    s.ell(H,V(.21,.18,.19),"head","body",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,rose)
        c=paint_on(c,smooth(.7,.95,np.sin((z-y)*30)),wine); c=paint_on(c,smooth(.0,-.45,n[:,1]*.7+n[:,2]*.5),cream)
        return paint_on(c,smooth(.93,.99,y)*smooth(-.4,-.6,z),rose)
    m=bake(M,s,1300,.015,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the flask on its back: tall and pear-shaped, a pinched neck and a cork, thin green glass with the drink standing in it
    w=_one(M,"root"); n=22; C=V(0,.30,.20); lean=V(0,1,.16); lean=norm(lean); side=V(1,0,0); fwd=norm(np.cross(side,lean))
    prof=((.00,.14),(.05,.26),(.16,.34),(.30,.345),(.44,.30),(.56,.225),(.68,.155),(.80,.105),(.90,.080),(.98,.078),(1.04,.105),(1.07,.088))
    garnet=hexc("#8c0a3c"); plum_=hexc("#46042e"); glass=hexc("#b8e8c4"); pane=hexc("#e6fff0")
    ys=np.interp(np.linspace(0,1,34),np.linspace(0,1,len(prof)),[p[0] for p in prof]); rs=np.interp(ys,[p[0] for p in prof],[p[1] for p in prof])
    P=[];N=[];Cc=[]
    for i,(y,r) in enumerate(zip(ys,rs)):
        dr=(np.interp(y+.02,ys,rs)-np.interp(y-.02,ys,rs))/.04
        for k in range(n):
            a=2*np.pi*k/n; o=side*np.sin(a)+fwd*np.cos(a); p=C+lean*y+o*r; P.append(p); N.append(norm(o-lean*dr))
            level=.63+.11*np.sin(a)-.04*np.cos(a)      # it stands slanted, as liquid does when the glass leans
            c=mix(plum_,garnet,smooth(.05,.45,y)) if y<level else mix(glass,pane,smooth(.9,1.06,y))
            if y<level and y>level-.035: c=mix(garnet,WHITE,.30)
            if abs(((a-4.0+np.pi)%(2*np.pi))-np.pi)<.20 and .12<y<.88: c=mix(c,WHITE,.6)      # one upright streak of shine
            Cc.append(c)
    F=[]
    for i in range(len(ys)-1):
        for k in range(n): q,r_=i*n+k,i*n+(k+1)%n; F+=[(q,r_,q+n),(r_,r_+n,q+n)]
    closed(M,P,F,N,Cc,w,.24,0.,1.0)
    cork=hexc("#b88450"); top=C+lean*1.07
    pipe(M,[top-lean*.02,top+lean*.07,top+lean*.14],[.062,.078,.082],lambda p:w,(mix(cork,dk,.35),cork),10,line=1.0,rings=5)
    lump(M,top+lean*.14,V(.080,.030,.080),lean,mix(cork,WHITE,.25),w,rng,10,4,.06,.8)
    for q in(-1,1):   # the folds of its own skin that hold the flask
        pipe(M,[V(q*.14,.24,.02),V(q*.34,.46,.18),V(q*.16,.30,.46)],[.040,.026,.030],lambda p:w,(rose,wine),6,line=.9,rings=12)
    # the sucker it sips with, a lime-rimmed round mouth under its nose
    d=norm(V(0,-.35,-1)); O=H+d*.19+V(0,-.02,0)
    ring(M,O,.072,d,.030,wh,lime,7,18); _oval(M,O-d*.012,V(1,0,0),norm(np.cross(d,V(1,0,0))),d,.068,.068,.006,wh,wine,None,0,14)
    for k in range(6):
        a=2*np.pi*k/6; r=V(np.cos(a),0,0)+norm(np.cross(d,V(1,0,0)))*np.sin(a); M.crystal(O+r*.05,norm(d-r*.5),.045,.012,"head",WHITE*.95,WHITE*.95,0.,3)
    for q in(-1,1):
        p=[H+V(q*.09,.14,-.02),H+V(q*.16,.27,-.04),H+V(q*.25,.30,-.11)]
        pipe(M,p,[.022,.013,.010],lambda x:wh,(rose,lime),5,flut=.25,line=.8,rings=8); lump(M,p[-1],V(.040,.040,.040),V(0,1,0),lime,wh,rng,8,5,.0,.8,.5)
    face(M,s,skin,H+V(0,.035,0),.084,mix(lime,hexc("#3c7a10"),.55),"bright",aim=(.55,.25,-.80),lidc=dk)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ sluvereth: the grown lamprey, one dark curtain with a lit hem
def sluvereth(b,s,J,M,rng):
    plum,peach,lime=cols_of(b); dk=mix(plum,hexc("#06020a"),.55); vio=mix(plum,hexc("#9a48d0"),.35); ruby=hexc("#e01840"); hem=mix(lime,WHITE,.15)
    wh=_one(M,"head"); wj=_one(M,"jaw")
    H=V(0,.96,-.46)
    body=[J[f"tail{i}"] for i in(6,5,4,3,2,1)]
    path=[p+V(0,.07,0) for p in body]+[V(0,.26,-.20),V(0,.48,-.40),V(0,.76,-.38),H]
    radii=(.030,.075,.115,.145,.165,.185,.185,.165,.14,.16); bones=("tail6","tail5","tail4","tail3","tail2","tail1","root","chest","neck")
    for a,c,r0,r1,bn in zip(path,path[1:],radii,radii[1:],bones): s.cone(a,c,r0,r1,bn,"body",.07)
    s.ell(H,V(.23,.21,.22),"head","body",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,plum)
        c=paint_on(c,smooth(.5,.9,np.sin(z*14+y*9)),dk); return paint_on(c,smooth(-.3,-.7,n[:,2]*.8+n[:,1]*.4)*smooth(-.2,-.35,z),peach)
    m=bake(M,s,1800,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the curtain: a wide ruffled skirt either side from neck to tail, lit along its whole hem
    spine=np.array([V(0,.88,-.34),V(0,.62,-.34),V(0,.40,-.30)]+[p+V(0,.10,0) for p in [V(0,.20,-.10),J["tail1"],J["tail2"],J["tail3"],J["tail4"],J["tail5"],J["tail6"]]])
    cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(spine,axis=0),axis=1))]; nu=33; T=np.linspace(0,cum[-1],nu)
    S=np.stack([np.interp(T,cum,spine[:,k]) for k in range(3)],1)
    bidx=[M.names.index(x) for x in ("neck","neck","chest","chest","root","tail2","tail3","tail4","tail5","tail6")][:len(cum)]
    def wat(t):
        out=np.zeros(len(M.names))
        for k,i in enumerate(bidx): out[i]+=np.interp(t,cum,np.eye(len(cum))[k])
        return out/out.sum()
    for q in(-1,1):
        g=[];cols=[];W=[];fl=[]
        for i in range(nu):
            f=i/(nu-1); wid=.66*np.sin(np.pi*min(1,f*.86+.09))**.7; wave=np.sin(i*1.35)
            p=S[i]; row=[]
            for u in(0,.45,.86,1.0):
                drop=(p[1]-.06)*.55*u
                row.append(p+V(q*(.10+wid*u),-drop+.13*u*wave*(u>0)+.06*u,.0))
            g.append(row); cols.append([dk,plum,vio,hem if i%4<3 else lime*.8]); W.append([wat(T[i])]*4); fl.append([0,0,.08,.16])
        g=np.array(g)
        sheet(M,g,cols,np.array(W),.022,0.,np.array(fl),1.0,cols)
        for i in range(nu-1):   # the lit hem
            w=wat((T[i]+T[i+1])*.5); a,c=g[i,3],g[i+1,3]
            pipe(M,[a,(a+c)*.5,c],[.032,.032,.032],lambda p,w=w:w,(hem,hem),5,glow=.95,flut=.16,line=0,rings=3)
    for i,(z,r) in enumerate(((-.10,.075),(.20,.080),(.52,.066),(.86,.054),(1.22,.042))):   # what is left of the young one's bead
        k=int(np.argmin(np.abs(S[:,2]-z)+np.where(S[:,1]<.5,0,9))); p=S[k]; w=wat(T[k])
        lump(M,p+V(0,.11,0),V(r,r,r),V(0,1,0),ruby,w,rng,11,8,.0,.9,.45); lump(M,p+V(-r*.4,.11+r*.7,-r*.4),V(r*.25,r*.25,r*.25),V(0,1,0),WHITE,w,rng,6,4,.0,0.,.8)
    # the round mouth with its ring of hooked teeth
    d=norm(V(0,-.20,-1)); O=H+d*.21; up=norm(V(0,1,0)-d*d[1])
    ring(M,O,.135,d,.045,wj,peach,8,26); _oval(M,O-d*.035,V(1,0,0),up,d,.125,.125,.008,wj,hexc("#2a0410"),None,0,18)
    ring(M,O-d*.012,.062,d,.012,wj,ruby,4,14)
    for k in range(12):
        a=2*np.pi*k/12; r=V(np.cos(a),0,0)+up*np.sin(a); M.crystal(O+r*.118,norm(d*.7-r),.082,.018,"jaw",WHITE*.95,WHITE*.95,0.,4)
    for k,(x,h_,L) in enumerate(((0,.20,.34),(-.11,.17,.24),(.11,.17,.24))):
        o=H+V(x,h_-.04,.04); M.crystal(o,norm(V(x*2,1,.55)),L,.050,"head",vio,lime,.55,5)
    face(M,s,skin,H+V(0,.04,0),.078,lime,"fierce",aim=(.66,.36,-.66),lidc=dk)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ bellurk: a mossy boulder of a seal with a foghorn on its brow
def bellurk(b,s,J,M,rng):
    main,belly,acc=cols_of(b); fen=mix(main,hexc("#4f8a44"),.3); cream=belly; rose=acc; dk=mix(fen,hexc("#0c1c0c"),.6); ivory=mix(cream,WHITE,.6); moss=hexc("#a8c238")
    H=V(0,.80,-.42)
    seal(M,s,J,b,rng,(fen,cream,rose,dk),H,1.14,1.0)
    s.ell(H+V(0,-.10,-.19),V(.19,.12,.14),"head","muzzle",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,fen); c=paint_on(c,smooth(-.1,-.5,n[:,2]*.8-n[:,1]*.5)*smooth(.92,.78,y),cream)
        c=paint_on(c,part(m,"flipper")*smooth(.14,.07,y),dk); c=paint_on(c,smooth(.3,.8,n[:,1])*smooth(.05,.2,z),dk)
        c=paint_on(c,part(m,"muzzle"),cream)
        return flipper_spots(c,v,m,(((-.22,.52,.28),.11),((.24,.48,.34),.085),((-.30,.42,-.08),.07),((.32,.50,-.02),.065)),moss,fen)
    m=bake(M,s,1900,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    # the horn: it rises off the brow and flares open to the sky
    path=[H+V(0,.14,-.12),H+V(0,.40,-.18),H+V(0,.58,-.08),H+V(0,.72,.02),H+V(0,.92,-.02),H+V(0,1.02,-.14)]
    pipe(M,path,[.130,.082,.066,.066,.110,.250],lambda p:wh,(fen,rose),14,line=1.0,rings=26)
    end=path[-1]; d=norm(path[-1]-path[-2]); up=norm(np.cross(d,V(1,0,0)))
    ring(M,end,.250,d,.052,wh,mix(rose,WHITE,.25),8,28)
    _oval(M,end-d*.02,V(1,0,0),up,d,.235,.235,.006,wh,mix(rose,hexc("#40041c"),.6),None,0,22)
    _oval(M,end-d*.005,V(1,0,0),up,d,.085,.085,.004,wh,hexc("#1c0208"),None,0,14)
    for k in(2,3): ring(M,path[k],.078,norm(path[k+1]-path[k-1]),.022,wh,moss,4,14)
    for k,(off,r) in enumerate(((V(.05,.20,-.10),.125),(V(-.12,.40,.04),.085),(V(.06,.55,.20),.052))):
        clump(M,end+off,r,wh,hexc("#dcecc8"),k*2.2,.12+.05*k,.4,sats=max(1,3-k))
    for q in(-1,1):
        Mz=H+V(0,-.10,-.19)
        whisk(M,Mz+V(q*.13,0,-.08),q,.34,wh,cream)
        pipe(M,[H+V(q*.10,-.16,-.26),H+V(q*.15,-.34,-.30),H+V(q*.13,-.46,-.22)],[.048,.034,.008],lambda p:wh,(cream,ivory),7,line=1.0,rings=10)
    for x,y,z,r,w_ in((-.15,.66,.14,.20,wc),(.18,.62,.24,.17,wc),(.0,.54,.46,.15,wr),(.09,.41,.66,.09,wr)):
        lump(M,V(x,y,z),V(r,r*.55,r),V(x,1,.1),moss,w_,rng,12,6,.20,.8)
        for k in range(2):
            d_=norm(V(np.cos(k*3.+x*9)*.5,1,np.sin(k*3.+x*9)*.5)); leaf(M,V(x,y+r*.4,z),d_,V(0,0,-1),r*1.1,r*.22,w_,dk,mix(moss,WHITE,.3),dk,flut=.4,droop=.1)
    face(M,s,skin,H,.090,rose,"gentle",aim=(.56,.26,-.78),lidc=dk)
    finish(M,s,low=.35,stroke=.35)

# ------------------------------------------------------------------ porpyre: a black seal that leaps from the lava and keeps a wave of it on its back
def porpyre(b,s,J,M,rng):
    coal,blush,acid=cols_of(b); dk=mix(coal,hexc("#04020a"),.5); crust=mix(coal,hexc("#6a4a58"),.35)
    red=hexc("#d8240c"); orange=hexc("#ff7a10"); gold=hexc("#ffd030"); hot=hexc("#fff2a0")
    H=V(0,.86,-.45)
    seal(M,s,J,b,rng,(coal,blush,acid,dk),H,1.05,.98)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,crust)
        c=paint_on(c,smooth(-.1,-.5,n[:,2]*.8-n[:,1]*.5)*smooth(.96,.82,y),blush)
        crack=np.abs(np.sin(x*13+np.sin(z*9)*2)*np.sin(z*12+np.sin(y*11)*2))
        return paint_on(c,smooth(.09,.03,crack)*smooth(.1,.5,n[:,1]+n[:,2]*.3),orange)
    m=bake(M,s,2200,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    # the wave: it wells up along its spine, rears high and curls over forwards
    base=[V(0,.30,.66),V(0,.50,.46),V(0,.60,.22),V(0,.66,.0),V(0,.68,-.16)]
    crest=[V(0,.46,.90),V(0,.96,.76),V(0,1.40,.48),V(0,1.56,.10),V(0,1.34,-.14)]
    n=17; T=np.linspace(0,1,n); curve=lambda pts,t: np.stack([np.interp(t,np.linspace(0,1,len(pts)),[p[k] for p in pts]) for k in range(3)],-1)
    A=curve(base,T); B=curve(crest,T)
    for q in(-1,1):
        g=[];cols=[];W=[];fl=[]
        for i,t in enumerate(T):
            row=[]; tooth=.10*(i%2)
            for u in(0,.34,.66,1.0):
                p=A[i]*(1-u)+B[i]*u
                if u==1.0: p=p+V(0,-tooth,tooth*.5)
                row.append(p+V(q*(.17*(1-u)**1.3*np.sin(np.pi*min(1,t*.8+.1))+.028*(1-u*.6)),.0,0))
            g.append(row); cols.append([red,orange,orange if i%3 else gold,gold if i%2 else hot])
            W.append([wr if t<.4 else wr*.5+wc*.5 if t<.6 else wc]*4); fl.append([0,0,.03,.14])
        sheet(M,np.array(g),cols,np.array(W),.030,.55,np.array(fl),1.0,cols)
    pipe(M,list(B[::2]),[.035,.050,.060,.062,.058,.052,.044,.028,.008],lambda p: wr if p[2]>.3 else wc,(gold,hot),7,glow=.75,flut=.1,line=.8,rings=34)
    for p,r in((V(0,1.20,-.32),.062),(V(.14,1.00,-.30),.040),(V(-.16,1.52,-.06),.048),(V(.18,1.60,.30),.038),(V(-.14,.84,.90),.050),(V(.17,.66,.98),.034)):
        w=wc if p[2]<.3 else wr; lump(M,p,V(r,r*1.25,r),V(0,1,-.2),gold,w,rng,9,7,.0,.8,.85)
    for x,z,r in((-.34,.30,.075),(.34,.14,.060),(-.30,-.10,.055),(.28,.46,.055),(-.12,.74,.045)):   # it drips
        lump(M,V(x,.44 if z<.5 else .30,z),V(r,r*.55,r),V(x*2,1,0),orange,wr if z>.1 else wc,rng,9,5,.12,.8,.6)
    o=H+V(0,-.07,-.20)
    for q in(-1,1):
        lump(M,o+V(q*.085,0,0),V(.105,.082,.085),V(0,1,0),blush,wh,rng,11,7,.03,.9)
        whisk(M,o+V(q*.13,0,-.05),q,.30,wh,gold)
        M.crystal(o+V(q*.085,-.07,-.04),norm(V(q*.1,-1,-.2)),.14,.032,"head",WHITE*.95,WHITE*.95,0.,5)
    lump(M,o+V(0,.060,-.070),V(.055,.038,.032),V(0,1,0),dk,wh,rng,8,5,.0,.6)
    face(M,s,skin,H+V(0,.035,0),.088,acid,"proud",aim=(.54,.28,-.79),lidc=crust)
    finish(M,s,low=.35,stroke=.35)

# ------------------------------------------------------------------ flickit: a skipping stone with fins, and the rings of its bounces behind it
def flickit(b,s,J,M,rng):
    gold,cream,berry=cols_of(b); dk=lids(gold); deep=mix(gold,hexc("#a86410"),.45); foam=hexc("#e8fbff"); water=hexc("#6fd0ea")
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    s.ell(V(0,.52,-.02),V(.50,.17,.46),"chest","body",.10); s.ell(V(0,.51,-.24),V(.36,.16,.26),"head","body",.09)
    s.cone(V(0,.51,.30),J["tail1"]+V(0,.0,.12),.14,.075,"root","body",.08)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,gold)
        r=np.sqrt(x*x+(z-.02)**2)
        c=paint_on(c,smooth(.6,.9,np.sin(r*34))*smooth(.5,.8,n[:,1]),berry); c=paint_on(c,smooth(-.1,-.45,n[:,1]),cream)
        return paint_on(c,smooth(.6,.85,np.sin(x*31+z*13)*np.sin(z*29-x*17))*smooth(.4,.7,n[:,1])*(1-smooth(.6,.9,np.sin(r*34))),deep)
    m=bake(M,s,1500,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    for q in(-1,1):   # two sail fins that it skims on
        g=[];cols=[]
        for i,t in enumerate(np.linspace(0,1,8)):
            lead=V(q*(.40+.52*np.sin(t*np.pi*.5)),.53+.30*t*t,-.14+.20*t*t)
            back=V(q*(.34+.58*t),.50+.22*t*t,.26+.36*t-(.07 if i%2 else 0))
            g.append([lead*(1-u)+back*u for u in(0,.5,1.0)]); cols.append([berry,mix(berry,gold,.5) if i%2 else cream,berry])
        g=np.array(g); sheet(M,g,cols,np.tile(wc,(8,3,1)),.022,0.,np.array([[0,.04,.2]]*8),1.0,cols)
        pipe(M,list(g[::2,0])+[g[-1,0]],[.034,.026,.018,.012,.004],lambda p:wc,(deep,berry),5,line=.8,rings=12)
    for bn,z0,z1,h0,h1 in(("tail2",.44,.86,.07,.30),):   # tail fork
        w=_one(M,bn)
        for sg in(-1,1):
            leaf(M,V(0,.51,z0),norm(V(sg*.55,.12,1)),V(0,1,0),.40,.10,w,berry,cream,berry,flut=.35,droop=.02)
    g=np.array([[V(0,.66,-.16+.40*t)+V(0,u*(.60*np.sin(np.pi*min(1,t*.85+.08))),u*.20) for u in(0,.6,1.0)] for t in np.linspace(0,1,6)])
    sheet(M,g,[[deep,berry,cream] for i in range(6)],np.tile(wc,(6,3,1)),.022,0.,np.array([[0,.04,.16]]*6),1.0)
    for k,(z,r,y) in enumerate(((.98,.24,.20),(1.34,.17,.34),(1.62,.11,.22))):   # one ring for every bounce
        w=_one(M,"root"); ring(M,V(0,y,z),r,V(0,1,0),.030-.006*k,w,water,5,22,.55,0.,.9)
        ring(M,V(0,y+.01,z),r*.58,V(0,1,0),.012,w,foam,4,16,.6,0.,0.)
        for j in range(3):
            a=j*2.1+k; lump(M,V(np.cos(a)*r,y+.09+.03*j,z+np.sin(a)*r),V(.022,.030,.022),V(0,1,0),foam,w,rng,6,4,.0,0.,.6)
    face(M,s,skin,V(0,.55,-.27),.088,mix(berry,hexc("#50082c"),.45),"bright",aim=(.55,.42,-.72),lidc=dk)
    faces.stroke(M,skin,[s.surf(V(0,.51,-.22),norm(V(x,-.02+.20*x*x,-1))) for x in np.linspace(-.40,.40,9)],V(0,0,-1),.010,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.3)

HAND=dict(sluve=sluve,sluvereth=sluvereth,bellurk=bellurk,porpyre=porpyre,flickit=flickit)
