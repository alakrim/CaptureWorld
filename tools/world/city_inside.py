# city_inside.py [plans_folder] : what stands in a big city only for those inside its walls, into data/cities/<id>.json.
# Goods, planters, furniture, lines and more places for strangers, set by rule along the house walls, the edges of the
# streets and round the squares. Never in a house, a door, a person's place or the middle 3 m of a street.
import json,math,random,pathlib,sys,struct,array
from townkit import local,corners,face
ROOT=pathlib.Path(__file__).resolve().parents[2]
D=json.loads((ROOT/'data/towns.json').read_text()); K=D['kinds']
H=array.array('H'); H.frombytes((ROOT/'assets/world/height.bin').read_bytes())
def ground(x,z): return H[int(round((z+1600)/2))*1601+int(round((x+1600)/2))]/200.-30
# half width and half depth of what is set down, and whether it is in the way
FOOT={"quay_goods":(1.2,.75),"quay_planter":(.8,.5),"quay_awning":(1.9,1.0),"barrels":(.7,.6),"crates":(.7,.5),"basket":(.4,.35),"flowerpot":(.45,.4),
 "bench":(.9,.35),"quay_lamp":(.3,.3),"lake_nets":(1.6,.5),"lake_traps":(.9,.6),"lake_fishrack":(1.4,.5),"laundry":(1.7,.2),"cart":(1.2,.8),"work_table":(1.2,.7),
 "stall":(1.45,1.0),"stall_b":(1.45,1.0),"woodpile":(.9,.5),"haybale":(.9,.7),"planter":(1.5,.9),"flowerpatch":(.8,.8),"bush":(1.0,.9),"fern":(.7,.7),
 "salt_jars":(1.5,.75),"salt_bench":(1.7,1.1),"salt_stall":(2.0,1.35),"salt_lamp":(.3,.3),"lantern_post":(.3,.3),"lamp_line":(3.3,.2)}
# where each kind goes: f before a house, s beside it, b behind, e the edge of a street, q round a square, a across a lane
CITY={
 "amberquay":[("lamp_line",4,"a"),("quay_awning",5,"qe"),("quay_goods",10,"qes"),("stall",2,"q"),("lake_nets",4,"be"),("lake_traps",4,"es"),("lake_fishrack",2,"be"),
   ("laundry",7,"b"),("cart",2,"es"),("work_table",3,"sq"),("bench",8,"fqe"),("barrels",14,"sef"),("crates",12,"seb"),("basket",9,"fsq"),("quay_planter",12,"fqe"),("flowerpot",18,"f")],
 "lanternford":[("lamp_line",5,"a"),("stall",3,"qe"),("stall_b",2,"qe"),("work_table",3,"sq"),("cart",2,"es"),("laundry",6,"b"),("planter",4,"qf"),("bench",7,"fqe"),
   ("barrels",9,"seb"),("crates",8,"seb"),("basket",8,"fsq"),("woodpile",5,"sb"),("haybale",2,"s"),("flowerpot",14,"f"),("flowerpatch",8,"fe"),("bush",6,"bs"),("fern",6,"bs")],
 "saltwell":[("salt_stall",4,"qe"),("salt_bench",5,"qes"),("salt_jars",12,"sbe"),("work_table",2,"sq"),("cart",2,"es"),("laundry",6,"b"),("bench",6,"fqe"),
   ("barrels",10,"seb"),("crates",10,"seb"),("basket",14,"fsq"),("flowerpot",18,"f"),("lantern_post",4,"q")]}
def seg_d(p,a,b):
    ax,az=b[0]-a[0],b[1]-a[1]; k=max(0,min(1,((p[0]-a[0])*ax+(p[1]-a[1])*az)/(ax*ax+az*az or 1))); return math.dist(p,(a[0]+ax*k,a[1]+az*k))
def rect(x,z,yaw,hx,hz): return (x,z,yaw,hx,hz)
def has(r,px,pz,m=0.):
    x,z,yaw,hx,hz=r; a=math.radians(yaw); dx,dz=px-x,pz-z; lx=dx*math.cos(a)-dz*math.sin(a); lz=dx*math.sin(a)+dz*math.cos(a); return abs(lx)<=hx+m and abs(lz)<=hz+m
def pts(r,step=.5):
    x,z,yaw,hx,hz=r; nx,nz=max(2,int(2*hx/step)+1),max(2,int(2*hz/step)+1)
    return [local(x,z,yaw,-hx+2*hx*i/(nx-1),-hz+2*hz*j/(nz-1)) for i in range(nx) for j in range(nz)]
def clash(a,b,m=.15):
    if math.dist(a[:2],b[:2])>math.hypot(*a[3:])+math.hypot(*b[3:])+m: return False
    return any(has(b,*p,m=m) for p in pts(a)) or any(has(a,*p,m=m) for p in pts(b))
def lay(t):
    rng=random.Random(sum(map(ord,t['id']))*7)
    deck=t.get('deck'); taken=[]; houses=[]; doors=[]
    for q in t['parts']:
        n,x,z,yaw=q[:4]; k=K.get(n,{})
        if n in ('lamp_line',): taken+= [rect(*local(x,z,yaw,e,0),0,.35,.35) for e in (-3,3)]; continue
        if n in ('float_lamp','lake_skiff','quay_ship'): continue
        f=k.get('foot') or FOOT.get(n) or (.8,.8)
        if n=='giant': f=(2.2,2.2)
        if n=='campfire': f=(3.2,3.2)      # a fire is for sitting round: nothing stands in front of it
        if n=='bridge_side': f=(3.6,.4)
        if n=='salt_wall' and len(q)>4: f=(f[0]*q[4],f[1]*q[4])
        r=rect(x,z,yaw,f[0],f[1])
        for s in k.get('solids',[]):        # what a thing really bars may reach past its footprint
            sx,sz=local(x,z,yaw,s[0],s[1]); taken.append(rect(sx,sz,0,s[2]*.75,s[2]*.75))
        if not n.startswith('quay_wall') or n=='quay_wall_town': taken.append(r)
        else: taken.append(rect(x,z,yaw,2.0,.8))
        if 'door' in k: doors.append((local(x,z,yaw,*k['door']),local(x,z,yaw,k['door'][0],k['door'][1]-1.3))); houses.append(r)
    places=[(f['day'][0],f['day'][1]) for f in t['folk'].values()]+[(f['eve'][0],f['eve'][1]) for f in t['folk'].values()]+[(s[0],s[1]) for s in t['spots']]
    streets=[(s['p'][i],s['p'][i+1],s['w']) for s in t['streets'] for i in range(len(s['p'])-1)]
    brook=t.get('brook',{}).get('p',[])
    ring=t['ring']
    def inring(p):
        c=False
        for i in range(len(ring)):
            a,b=ring[i],ring[i-1]
            if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: c=not c
        return c
    def fits(n,x,z,yaw):
        hx,hz=FOOT[n]
        if n.startswith('lake_') and z<-8: return False      # nets and racks belong by the water
        parts=[rect(x,z,yaw,hx,hz)] if n!='lamp_line' else [rect(*local(x,z,yaw,e,0),0,.3,.3) for e in (-3,3)]
        for r in parts:
            P=pts(r,.4)
            if not all(inring(p) for p in P): return False
            g=[ground(t['x']+p[0],t['z']+p[1]) for p in P]
            if min(g)<(deck-.15 if deck else .3) or max(g)-min(g)>.45: return False
            if any(clash(r,o) for o in taken): return False
            if any(seg_d(p,a,b)<1.6 for p in P for a,b,w in streets): return False
            if any(seg_d(p,brook[i][:2],brook[i+1][:2])<brook[i][2]+.6 for p in P for i in range(len(brook)-1)): return False
            if any(has(r,*p,m=.9) for p in places): return False
            if any(seg_d((x,z),a,b)<hx+1.0 for a,b in doors) or any(has(r,*a,m=1.1) or has(r,*b,m=.9) for a,b in doors): return False
        return True
    def anchors(how):
        out=[]
        if how=='a':
            for a,b,w in streets:
                if w>5.6: continue
                L=math.dist(a,b)
                for i in range(1,int(L/3)+1):
                    x=a[0]+(b[0]-a[0])*i*3/L; z=a[1]+(b[1]-a[1])*i*3/L
                    if i*3<L: out.append((x,z,face(0,0,b[0]-a[0],b[1]-a[1])))      # it looks along the lane: the line hangs across
        if how in 'fsb':
            for x,z,yaw,hx,hz in houses:
                for i in range(6):
                    if how=='f': lx,lz,turn=rng.choice((-1,1))*rng.uniform(.3,1.0)*hx,-hz-rng.uniform(.45,1.0),0
                    elif how=='b': lx,lz,turn=rng.uniform(-1,1)*hx,hz+rng.uniform(.6,2.6),180
                    else: e=rng.choice((-1,1)); lx,lz,turn=e*(hx+rng.uniform(.5,1.1)),rng.uniform(-.8,.8)*hz,-90*e
                    p=local(x,z,yaw,lx,lz); out.append((p[0],p[1],(yaw+turn)%360))
        if how=='e':
            for a,b,w in streets:
                L=math.dist(a,b)
                if L<1: continue
                ux,uz=(b[0]-a[0])/L,(b[1]-a[1])/L; s=1.0
                while s<L:
                    for e in (-1,1):
                        d=max(2.3,w/2-rng.uniform(.3,1.2)) if w>6 else w/2+rng.uniform(.2,1.4)
                        x,z=a[0]+ux*s-uz*e*d,a[1]+uz*s+ux*e*d; out.append((x,z,face(x,z,a[0]+ux*s,a[1]+uz*s)))
                    s+=2.6
        if how=='q':
            for cx,cz,r in t['squares']:
                for i in range(48):
                    a=rng.uniform(0,math.tau); d=r*rng.uniform(.6,1.15); x,z=cx+d*math.cos(a),cz+d*math.sin(a); out.append((x,z,face(x,z,cx,cz)))
        rng.shuffle(out); return out
    P=[]; count={}; mine={}
    pool={h:anchors(h) for h in 'fsbeqa'}
    for n,want,how in CITY[t['id']]:
        got=0
        cand=[c for h in how for c in pool[h]]; rng.shuffle(cand)
        for x,z,yaw in cand:
            if got>=want: break
            hx,hz=FOOT[n]
            if n in ('crates','barrels','woodpile','cart','haybale','basket'): yaw=yaw+rng.uniform(-25,25)
            elif n!='lamp_line': yaw=yaw+rng.uniform(-6,6)
            if any(math.dist((x,z),m)<(9.0 if n in ('lamp_line','laundry','cart','quay_awning','stall','stall_b','salt_stall') else 3.2) for m in mine.get(n,[])): continue
            if not fits(n,x,z,yaw): continue
            q=[n,round(x,2),round(z,2),round(yaw%360,1)]; P.append(q); got+=1; mine.setdefault(n,[]).append((x,z))
            taken.extend([rect(x,z,yaw,hx,hz)] if n!='lamp_line' else [rect(*local(x,z,yaw,e,0),0,.3,.3) for e in (-3,3)])
        count[n]=got
    # places for the further strangers: at the goods and stalls, on benches' sides, at the edges of the streets
    spots=[]
    def free(x,z):
        if not inring((x,z)) or ground(t['x']+x,t['z']+z)<(deck-.15 if deck else .3): return False
        if any(has(o,x,z,m=.45) for o in taken): return False
        if any(math.dist((x,z),p)<1.6 for p in places+[s[:2] for s in spots]): return False
        return not any(math.dist((x,z),a)<1.3 for a,b in doors)
    at=[q for q in P if q[0] in ('quay_awning','quay_goods','stall','stall_b','salt_stall','salt_bench','work_table','cart','salt_jars','lake_nets','lake_fishrack','quay_planter','planter')]
    rng.shuffle(at)
    for n,x,z,yaw in at:
        if len(spots)>=18: break
        p=local(x,z,yaw,rng.uniform(-.6,.6),-FOOT[n][1]-.75)
        if free(*p): spots.append([round(p[0],1),round(p[1],1),face(p[0],p[1],x,z),"tend" if rng.random()<.6 else ""])
    edge=anchors('e')
    for x,z,yaw in edge:
        if len(spots)>=28: break
        p=(x,z)
        if free(*p) and min(seg_d(p,a,b)-w/2 for a,b,w in streets)<0: spots.append([round(x,1),round(z,1),yaw,["talk","","gaze"][len(spots)%3]])
    return P,spots,count
if __name__=="__main__":
    (ROOT/'data/cities').mkdir(exist_ok=True)
    for t in D['towns']:
        if t['id'] not in CITY: continue
        P,spots,count=lay(t)
        (ROOT/'data/cities'/(t['id']+'.json')).write_text('{"parts":['+',\n'.join(json.dumps(q,separators=(',',':')) for q in P)+'],\n"spots":'+json.dumps(spots,separators=(',',':'))+'}\n')
        print(t['id'],len(P),'parts',len(spots),'spots',{k:v for k,v in count.items() if v<dict((a,b) for a,b,c in CITY[t['id']])[k]})
        if len(sys.argv)>1:
            from townkit import plan,K as KK
            KK.update(K); KK.update({n:{"foot":list(f)} for n,f in FOOT.items() if n not in KK})
            plan(sys.argv[1]+'/in_%s.png'%t['id'],dict(t,parts=t['parts']+P),96,5)
