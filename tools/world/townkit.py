# townkit.py : what the layout scripts share: turning, rectangles that keep apart, and writing data/towns.json
import json,math,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2]; PATH=ROOT/'data/towns.json'
data=json.loads(PATH.read_text()); K=data['kinds']
def kinds(*files):
    for f in files: K.update({k:v for k,v in json.loads((ROOT/'tools/world'/f).read_text()).items() if not k.startswith('_')})
def face(x,z,tx,tz): return round(math.degrees(math.atan2(-(tx-x),-(tz-z))),1)      # the yaw that turns a front (-Z) to a point
def axes(yaw):
    c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); return (c,-s),(s,c)      # the model's x and z in the town
def local(x,z,yaw,a,b):
    u,v=axes(yaw); return (x+u[0]*a+v[0]*b, z+u[1]*a+v[1]*b)
def corners(x,z,yaw,fx,fz): return [local(x,z,yaw,a*fx,b*fz) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
def apart(a,b,gap):
    for poly in (a,b):
        for i in range(4):
            ex,ez=poly[(i+1)%4][0]-poly[i][0],poly[(i+1)%4][1]-poly[i][1]; n=math.hypot(ex,ez); nx,nz=-ez/n,ex/n
            pa=[q[0]*nx+q[1]*nz for q in a]; pb=[q[0]*nx+q[1]*nz for q in b]
            if max(min(pa)-max(pb),min(pb)-max(pa))>=gap: return True
    return False
def inside(c,px,pz):
    s=[(c[(i+1)%4][0]-c[i][0])*(pz-c[i][1])-(c[(i+1)%4][1]-c[i][1])*(px-c[i][0]) for i in range(4)]
    return all(v>=0 for v in s) or all(v<=0 for v in s)
def outline(c,step=.5):
    for i in range(4):
        a,b=c[i],c[(i+1)%4]; k=int(math.dist(a,b)/step)+1
        for j in range(k): yield (a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k)
    yield (sum(q[0] for q in c)/4,sum(q[1] for q in c)/4)
def seg_d(px,pz,a,b):
    ex,ez=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((px-a[0])*ex+(pz-a[1])*ez)/max(ex*ex+ez*ez,1e-9))); return math.hypot(px-a[0]-t*ex,pz-a[1]-t*ez)
def way_d(px,pz,pts): return min(seg_d(px,pz,a,b) for a,b in zip(pts[:-1],pts[1:]))
def length(pts): return sum(math.dist(a,b) for a,b in zip(pts[:-1],pts[1:]))
def along(pts,s):
    for a,b in zip(pts[:-1],pts[1:]):
        l=math.dist(a,b)
        if s<=l: t=s/l; return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),((b[0]-a[0])/l,(b[1]-a[1])/l)
        s-=l
    a,b=pts[-2],pts[-1]; l=math.dist(a,b); return tuple(b),((b[0]-a[0])/l,(b[1]-a[1])/l)
def doors(parts):
    return [local(q[1],q[2],q[3],*K[q[0]]['door']) for q in parts if 'door' in K.get(q[0],{})]
def door_of(parts,q):
    "the number the game gives the door of part q"
    return [p for p in parts if 'door' in K.get(p[0],{})].index(q)
def write(*towns):
    ids=[t['id'] for t in towns]; data['towns']=[q for q in data['towns'] if q['id'] not in ids]+list(towns)
    s='{"kinds":'+json.dumps(K,separators=(',',':'))+',\n"towns":[\n'+',\n'.join(json.dumps(q,separators=(',',':')) for q in data['towns'])+'\n]}\n'
    PATH.write_text(s)
def plan(path,t,size=70,px=9):
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(2*size*px,)*2,(90,120,90)); g=ImageDraw.Draw(im); T=lambda a,b:((a+size)*px,(b+size)*px)
    for q in t.get('pads',[]):
        if len(q)>5: g.ellipse([T(q[0]-q[2],q[1]-q[2]),T(q[0]+q[2],q[1]+q[2])],fill=(150,135,90) if q[3]>0 else (60,90,120))
    for s in t['streets']: g.line([T(*p) for p in s['p']],fill=(180,160,120),width=int(s['w']*px))
    for q in t['parts']:
        k=K.get(q[0],{}); f=k.get('foot',[.6,.6]); c=corners(q[1],q[2],q[3],*f)
        g.polygon([T(*v) for v in c],outline=(0,0,0))
        g.text(T(q[1]-1.4,q[2]-.5),q[0].replace('moor_','').replace('gale_','')[:9],fill=(0,0,0))
        if 'door' in k: a=T(*local(q[1],q[2],q[3],*k['door'])); g.ellipse([a[0]-4,a[1]-4,a[0]+4,a[1]+4],fill=(0,60,255))
    for n,f in t['folk'].items(): a=T(f['day'][0],f['day'][1]); g.ellipse([a[0]-5,a[1]-5,a[0]+5,a[1]+5],fill=(255,0,0)); g.text((a[0]+6,a[1]),n,fill=(255,255,255))
    im.save(path)
