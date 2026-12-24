"""Trial: townsfolk from short recipes on the public-domain base body. Writes folk.glb with everybody in a row."""
import numpy as np,gzip,json,struct,sys,os
R=os.environ['HUMAN']+'/data/'      # the unpacked body package, see docs/PEOPLE_AND_MOVEMENT.md
V=[];G={};g=None
for l in open(R+'3dobjs/base.obj'):
    if l[0:2]=='v ': V.append([float(x) for x in l.split()[1:4]])
    elif l[0:2]=='g ': g=l.split()[1]; G.setdefault(g,[])
    elif l[0:2]=='f ':
        q=[int(x.split('/')[0])-1 for x in l.split()[1:]]; G[g].append(q)
V=np.array(V); tri=lambda F: np.array([t for q in F for t in ([q[:3]] if len(q)==3 else [[q[0],q[1],q[2]],[q[0],q[2],q[3]]])])
GF={k:tri(f) for k,f in G.items() if f}; used={k:np.unique(f) for k,f in GF.items()}
C={}
def T(n):
    if n not in C:
        D=np.zeros_like(V)
        for l in gzip.open(R+'targets/'+n+'.target.gz','rt'):
            w=l.split()
            if len(w)==4 and w[0]!='#': D[int(w[0])]=[float(x) for x in w[1:]]
        C[n]=D
    return C[n]
def build(o):
    p=V.copy(); ge={'male':o['male'],'female':1-o['male']}; a=o['age']      # age 0 child, 1 young, 2 old
    ages={'child':max(0,1-a),'young':1-abs(a-1),'old':max(0,a-1)}; mu=o.get('muscle',0); we=o.get('weight',0)
    ms={'minmuscle':max(0,-mu),'averagemuscle':1-abs(mu),'maxmuscle':max(0,mu)}; ws={'minweight':max(0,-we),'averageweight':1-abs(we),'maxweight':max(0,we)}
    for gn,gw in ge.items():
        for an,aw in ages.items():
            if gw*aw<=0: continue
            for rn,rw in o['mix'].items(): p+=T(f'macrodetails/{rn}-{gn}-{an}')*gw*aw*rw
            for mn,mw in ms.items():
                for wn,ww in ws.items():
                    if mw*ww>0: p+=T(f'macrodetails/universal-{gn}-{an}-{mn}-{wn}')*gw*aw*mw*ww
    for n,w in o.get('face',{}).items():
        d,m=n.split('/'); 
        for s in (('l-'+m,'r-'+m) if d in('eyes','cheek','ears') else (m,)): p+=T(d+'/'+s)*w
    for n,w in (('eyes/eye-scale-incr',.9),('eyes/eye-height1-incr',.8),('eyes/eye-height2-incr',1.0),('eyes/eye-height3-incr',.8),('mouth/mouth-angles-up',.55),('mouth/mouth-scale-horiz-decr',.25)):
        d,m=n.split('/')
        for x in (('l-'+m,'r-'+m) if d=='eyes' else (m,)): p+=T(d+'/'+x)*w*(o.get('eye',1.) if d=='eyes' else 1)
    return p
sm=lambda x,a,b: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
EDGE=None
def neigh():
    global EDGE
    if EDGE is None:
        f=GF['body']; e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); EDGE=np.concatenate([e,e[:,::-1]])
    return EDGE
def stylise(p,o):
    """our own look: a larger head, larger eyes, a small soft nose, fewer folds"""
    eye=[p[used[k]].mean(0) for k in('helper-l-eye','helper-r-eye')]; rad=[np.ptp(p[used[k]],0).max()/2 for k in('helper-l-eye','helper-r-eye')]
    top=p[used['body'],1].max(); ey=(eye[0][1]+eye[1][1])/2; ez=(eye[0][2]+eye[1][2])/2; H=(top-ey)*2; chin=ey-H*.5
    B=used['body']; e=neigh(); face=sm(p[:,1],chin-.1*H,chin+.15*H)*sm(p[:,2],ez-.35*H,ez-.05*H)
    keep=np.ones(len(p))
    for c,r in zip(eye,rad): keep*=sm(np.linalg.norm((p-c)*[1,1.25,.7],axis=1),r*1.15,r*1.9)
    mouth=np.array([0,chin+.20*H,ez+.02*H]); keep*=sm(np.linalg.norm((p-mouth)*[.8,1.6,.5],axis=1),.09*H,.17*H)
    for _ in range(o.get('soft',5)):
        s=np.zeros_like(p); n=np.zeros(len(p)); np.add.at(s,e[:,0],p[e[:,1]]); np.add.at(n,e[:,0],1); q=np.where(n[:,None]>0,s/np.maximum(n,1)[:,None],p); p=p+(q-p)*(.55*face*keep)[:,None]
    # a smaller nose
    nz=np.array([0,ey-.20*H,ez+.02*H]); w=np.exp(-(((p-nz)*[1/.12,1/.15,1/.22]/H)**2).sum(1)); k=o.get('nose',.30); p=p-np.c_[(p[:,0])*w*k*.8,np.zeros(len(p)),np.maximum(p[:,2]-nz[2],0)*w*k]
    # larger eyes, taller than wide
    ew=o.get('eye',1.0); out=[]
    for c,r in zip(eye,rad):
        d=p-c; w=np.exp(-((np.linalg.norm(d*[1,1,.6],axis=1)/(r*1.9))**4)); p=p+d*np.array([.34,.72,0])*ew*w[:,None]; out.append((c,r))
    # a chin that narrows, then the whole head a little larger
    w=face*(1-sm(p[:,1],chin,ey)); p[:,0]*=1-.13*w*o.get('chin',1.)
    neck=np.array([0,chin-.02*H,ez-.45*H]); w=sm(p[:,1],chin-.28*H,chin+.02*H); s=1+.17*o.get('big',1.)*w[:,None]; c2=[((c-neck)*(1+.17*o.get('big',1.))+neck,r*(1+.17*o.get('big',1.))) for c,r in out]; p=(p-neck)*s+neck
    ey=(ey-neck[1])*(1+.17*o.get('big',1.))+neck[1]; H*=1+.17*o.get('big',1.); ez=(ez-neck[2])*(1+.17*o.get('big',1.))+neck[2]
    return p,c2,dict(H=H,ey=ey,ez=ez,chin=ey-H*.5,top=ey+H*.5)
hexc=lambda h: (np.array([int(h[i:i+2],16) for i in(1,3,5)])/255)
def normals(p,F):
    n=np.zeros_like(p); f=np.cross(p[F[:,1]]-p[F[:,0]],p[F[:,2]]-p[F[:,0]]); [np.add.at(n,F[:,i],f) for i in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
class M:
    def __init__(s): s.P=[];s.N=[];s.C=[];s.F=[];s.k=0
    def add(s,p,n,c,f): u,i=np.unique(f,return_inverse=True); s.P.append(p[u]);s.N.append(n[u]);s.C.append(c[u]); s.F.append(i.reshape(-1,3)+s.k); s.k+=len(u)
def person(o):
    p,eyes,h=stylise(build(o),o); H=h['H']; m=M(); skin=hexc(o['skin']); hair=hexc(o['hair']); F=GF['body']; n=normals(p,F); c=np.tile(skin,(len(p),1))
    rel=(p-[0,h['ey'],h['ez']])/H; mix=lambda a,b,w: a*(1-w[:,None])+np.asarray(b)*w[:,None]
    for q in(-1,1): c=mix(c,np.clip(skin*[1.06,.70,.66],0,1),.42*np.exp(-(((rel-[q*.22,-.17,.02])/[.10,.07,.3])**2).sum(1)))
    c=mix(c,np.clip(skin*[1.02,.74,.70],0,1),.35*np.exp(-(((rel-[0,-.17,.12])/[.05,.05,.12])**2).sum(1)))
    lip=np.exp(-(((rel-[0,-.305,.06])/[.085,.028,.2])**2).sum(1)); c=mix(c,skin*[.95,.62,.58],np.clip(lip*1.0,0,.55))
    head=p[:,1]>h['chin']-.22*H; bodyF=F[head[F].all(1)]; hand=np.abs(p[:,0])>np.abs(p[used['body'],0]).max()*.80; m.add(p,n,c,bodyF); m.add(p,n,c,F[hand[F].all(1)])
    # clothes: the shells follow the body whatever its shape
    t=GF['helper-tights']; tn=normals(p,t); lo=p[used['body'],1].min(); Y=(p[:,1]-lo)/(h['chin']-lo); hip=.60; cl=np.where((Y>hip)[:,None],hexc(o['top']),hexc(o['leg'])); arm=np.abs(p[:,0])>.62*np.abs(p[used['body'],0]).max(); 
    if o.get('sleeve'): cl[arm&(Y>hip)]=hexc(o['sleeve'])
    if o.get('vest'): v=(np.abs(p[:,0])<.95)&(Y>hip)&((np.abs(p[:,0])>.16+.42*np.clip((Y-.72)/.25,0,1))|(tn[:,2]<0)); cl[v]=hexc(o['vest'])
    cl[(np.abs(Y-hip)<.018)]=hexc('#4a3020'); pt=p+tn*(.10+.05*(Y>hip)[:,None]); m.add(pt,normals(pt,t),cl,t)
    boot=(Y<.27); bf=F[boot[F].all(1)]; bp=p+n*.16; m.add(bp,normals(bp,F),np.tile(hexc(o.get('boot','#5b3a24')),(len(p),1)),bf)
    if o.get('skirt'): s=GF['helper-skirt']; sp=p+normals(p,s)*.12; cc=np.tile(hexc(o['skirt']),(len(p),1)); m.add(sp,normals(sp,s),cc,s)
    # hair: a cap over the scalp, and the long shell for those who wear it long
    ang=np.arctan2(rel[:,0],rel[:,2]+.42); line=o.get('line',.30)-.52*sm(np.abs(ang),.55,1.5)-.25*sm(np.abs(ang),1.6,2.6)+.05*np.sin(ang*9)*(np.abs(ang)<1.2); on=sm(rel[:,1]-line,-.01,.02)
    if o.get('cut','short')!='bald':
        th=o.get('thick',.09)*H*(1+.35*np.sin(ang*7+rel[:,1]*9)+.25*np.sin(ang*13-rel[:,1]*17)); hp=p+n*(on*th)[:,None]+np.c_[np.zeros(len(p)),on*.03*H*(rel[:,1]>.25),np.zeros(len(p))]; hf=F[(on[F]>.0).any(1)&head[F].all(1)&(np.linalg.norm(rel[F].mean(1)-[0,-.1,-.15],axis=1)<1.2)]
        ear=(np.abs(rel[:,0])>.36)&(rel[:,1]<.10)&(rel[:,1]>-.30)&(np.abs(rel[:,2]+.42)<.16); hf=hf[~ear[hf].any(1)]; hc=np.clip(hair*(1+.30*np.sin(ang*21+rel[:,1]*6)[:,None]*.6+.25*rel[:,1:2]),0,1); m.add(hp,normals(hp,hf),hc,hf)
    if o.get('cut')=='long':
        s=GF['helper-hair']; L=o.get('len',-.9); s=s[(rel[s][:,:,1]>L).all(1)&((rel[s][:,:,2]<-.22)|(np.abs(rel[s][:,:,0])>.40)).all(1)]; hp=p.copy(); m.add(hp,normals(hp,s),np.clip(hair*(1+.18*np.sin(ang*19)[:,None]),0,1),s)
    if o.get('beard'):
        L=o['beard']; w=sm(-rel[:,1],.20,.29)*sm(rel[:,2]+.50,.0,.2)*(1-np.clip(lip*3,0,1)); bp=p+n*(w*.07*H)[:,None]+np.c_[np.zeros(len(p)),-w*L*H*sm(-rel[:,1],.32,.5),w*.03*H]; bf=F[(w[F]>.12).all(1)&(rel[F][:,:,1]>-.60).all(1)]; m.add(bp,normals(bp,bf),np.clip(hexc(o.get('beardcol',o['hair']))*(1+.2*np.sin(rel[:,:1]*60)),0,1),bf)
    # eyes: painted balls behind the lids
    for i,(ce,r) in enumerate(eyes):
        a=np.linspace(0,1.45,26); b=np.linspace(0,2*np.pi,44); A,B=np.meshgrid(a,b,indexing='ij'); d=np.stack([np.sin(A)*np.cos(B)*1.26,np.sin(A)*np.sin(B)*1.50,np.cos(A)],-1).reshape(-1,3); P=ce+d*r*np.array([1,1,1.0]); u=d[:,0]/1.26-(-.05 if ce[0]>0 else .05); v=d[:,1]/1.50+.02; q=np.hypot(u,v*.92); col=np.tile(hexc('#f7f3ec'),(len(P),1)); ir=hexc(o['iris'])
        col=mix(col,ir*.55,1-sm(q,.60,.66)); col=mix(col,np.clip(ir*(1.05-.9*v[:,None]),0,1),1-sm(q,.51,.57)); col=mix(col,ir*.18,1-sm(q,.25,.31)); col=mix(col,[1,1,1],1-sm(np.hypot(u+.18,v-.22),.10,.15)); col=mix(col,col*.62,sm(v,.30,.62)[:]*.8)
        I=np.arange(25*43).reshape(25,43); ii=np.array([[x*44+y,(x+1)*44+y,(x+1)*44+y+1,x*44+y+1] for x in range(25) for y in range(43)]); f=np.concatenate([ii[:,[0,1,2]],ii[:,[0,2,3]]]); m.add(P,d/np.linalg.norm(d,axis=1,keepdims=True),col,f)
        # lash line and brow lie on the skin
        front=used['body'][(p[used['body'],2]>ce[2]-.02*H)]; Q=p[front]
        def lay(xs,ys,w0,colr,lift):
            pts=np.array([[x,y,0] for x,y in zip(xs,ys)]); 
            for t in pts: dd=np.hypot(Q[:,0]-t[0],Q[:,1]-t[1]); k=np.argsort(dd)[:5]; ww=1/(dd[k]+1e-3); t[2]=(Q[k,2]*ww).sum()/ww.sum()+lift
            T0=np.gradient(pts,axis=0); T0/=np.linalg.norm(T0,axis=1,keepdims=True); up=np.cross([0,0,1],T0); W=w0*np.sin(np.linspace(.35,2.95,len(pts)))[:,None]; PP=np.concatenate([pts+up*W,pts-up*W]); k=len(pts); f=np.array([[j,j+1,k+j] for j in range(k-1)]+[[j+1,k+j+1,k+j] for j in range(k-1)]); 
            f=np.concatenate([f,f[:,::-1]]); m.add(PP,np.tile([0,0,1.],(len(PP),1)),np.tile(colr,(len(PP),1)),f)
        s=np.sign(ce[0]); t=np.linspace(-1,1,13); bw=o.get('brow',.015)*H; tilt=o.get('tilt',.0); lay(ce[0]+s*(t*.105+.014)*H,ce[1]+(.158+.020*(1-t**2)-.022*t+tilt*t)*H,bw,hexc(o.get('browcol',o['hair']))*.75,.012*H)
    P=np.concatenate(m.P); P[:,1]-=p[used['body'],1].min(); return P*.1*o.get('tall',1.),np.concatenate(m.N),np.clip(np.concatenate(m.C),0,1),np.concatenate(m.F),h
FOLK=[
 dict(male=1,age=1.0,muscle=.1,weight=-.1,mix={'caucasian':.6,'asian':.4},skin='#f0c3a0',hair='#4a3024',iris='#3f7fc4',top='#e9e0cf',vest='#2f5f8f',leg='#4b4038',face={'chin/chin-width-decr':.3}),
 dict(male=0,age=1.72,weight=.65,muscle=-.3,mix={'caucasian':1},skin='#eec0a4',hair='#cfcbc6',iris='#6d8f6a',top='#a8483c',leg='#5a4a86',skirt='#5a4a86',cut='short',thick=.10,line=.26,tall=.93,face={'nose/nose-scale-horiz-incr':.7,'cheek/cheek-volume-incr':.8,'head/head-round':.7},chin=.3,eye=.8,browcol='#8d8a86'),
 dict(male=1,age=1.35,weight=.55,muscle=.9,mix={'caucasian':1},skin='#d99c78',hair='#b5461f',iris='#7a5230',top='#8fa6c4',vest='#7a4a2a',leg='#3c4358',cut='bald',beard=.36,brow=.030,tilt=-.05,face={'nose/nose-scale-horiz-incr':1,'nose/nose-hump-incr':.6,'chin/chin-width-incr':1,'head/head-square':.8},chin=-.4,eye=.55,nose=.05,tall=1.04),
 dict(male=0,age=1.0,muscle=.2,weight=-.35,mix={'african':1},skin='#7a4a33',hair='#241a1c',iris='#8a5a2a',top='#e0a03a',vest='#2d6b52',leg='#3f5548',thick=.16,line=.24,face={'head/head-oval':.6,'mouth/mouth-lowerlip-volume-incr':.5}),
 dict(male=0,age=.92,muscle=0,weight=-.2,mix={'asian':1},skin='#f1c9a6',hair='#1d1b2a',iris='#5a4030',top='#d8d0e8',vest='#8a3f63',leg='#8a3f63',skirt='#8a3f63',cut='long',len=-1.1,line=.22,face={'head/head-round':.5}),
 dict(male=1,age=1.85,weight=-.6,muscle=-.5,mix={'asian':.6,'caucasian':.4},skin='#e3b48e',hair='#e6e3dd',iris='#55606c',top='#6f8a5a',leg='#6a5a48',skirt='#6f8a5a',cut='bald',beard=.55,brow=.026,tilt=-.07,face={'head/head-rectangular':.6,'nose/nose-scale-vert-incr':.8,'cheek/cheek-volume-decr':.8},eye=.6,nose=.1,tall=.95),
 dict(male=.6,age=.22,mix={'african':.5,'caucasian':.5},skin='#a8704c',hair='#3a2420',iris='#4f8f5a',top='#d9603f',leg='#4a5a78',thick=.15,line=.28,face={'head/head-round':.6}),
 dict(male=1,age=1.1,weight=.9,muscle=-.2,mix={'african':.7,'asian':.3},skin='#94603f',hair='#2a1d1a',iris='#6a4326',top='#f0e4c8',vest='#c08a2a',leg='#5b3f58',thick=.05,line=.31,beard=.05,face={'head/head-fat-incr':.6,'cheek/cheek-volume-incr':.7,'nose/nose-scale-horiz-incr':.4},chin=0,eye=.75,nose=.15),
]
if __name__=='__main__':
    P=[];N=[];Co=[];F=[];k=0; I=[]
    for i,o in enumerate(FOLK):
        p,n,c,f,h=person(o); I.append((float(p[:,1].max()),len(f))); P.append(p+[i*1.35,0,0]);N.append(n);Co.append(c);F.append(f+k);k+=len(p)
    P,N,Co,F=(np.concatenate(x) for x in(P,N,Co,F)); print(I)
    A=[P.astype('<f4'),N.astype('<f4'),np.c_[Co,np.ones(len(Co))].astype('<f4'),F.astype('<u4').reshape(-1)]; buf=b'';bv=[];ac=[]
    for a,t,ct in zip(A,('VEC3','VEC3','VEC4','SCALAR'),(5126,5126,5126,5125)):
        bv.append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes)); d=dict(bufferView=len(bv)-1,componentType=ct,count=len(a),type=t); 
        if t=='VEC3': d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        ac.append(d); buf+=a.tobytes()
    js=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],meshes=[dict(primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,COLOR_0=2),indices=3)])],bufferViews=bv,accessors=ac,buffers=[dict(byteLength=len(buf))])).encode(); js+=b' '*(-len(js)%4)
    open('folk.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(buf))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buf),0x004E4942)+buf)
