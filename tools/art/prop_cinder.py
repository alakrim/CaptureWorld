"""Cinderlands: basalt columns with fire in their seams, obsidian ember vents."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
from prop_frost import prism, cluster

def hexcol(M,rng,c,r,y0,h,tilt,tone):
    """one six-sided basalt column: flat facets, a paler broken top"""
    top=V(tilt[0],0,tilt[1])*h; a0=.26+rng.uniform(-.06,.06)
    ring=lambda y,s,o: [V(c[0]+np.cos(a0+i*np.pi/3)*r*s,y,c[1]+np.sin(a0+i*np.pi/3)*r*s)+o for i in range(6)]
    foot=ring(y0,1.02,V(0,0,0)); head=ring(y0+h,.97,top); lean=rng.uniform(-.09,.09,2)
    head=[p+V(0,(p[0]-c[0])*lean[0]+(p[2]-c[1])*lean[1],0) for p in head]
    for i in range(6):
        j=(i+1)%6; a=a0+(i+.5)*np.pi/3; n=V(np.cos(a),0,np.sin(a)); P=np.array([foot[i],foot[j],head[j],head[i]]); N=np.tile(n,(4,1))
        base=hexc("#3c3a46")*tone*(1.12 if i%2 else .92); hi=hexc("#6a6674")*tone*(1.12 if i%2 else .92)
        M.add(P,M._orient(P,np.array([(0,1,2),(0,2,3)]),N),N,np.clip([base*.75,base*.75,hi,hi],0,1),(0,0),uv2=(-.55,.25))
    mid=sum(head)/6; P=np.array(head+[mid-V(0,rng.uniform(.01,.07),0)]); N=np.tile(V(0,1,0),(7,1))
    M.add(P,M._orient(P,np.array([(i,(i+1)%6,6) for i in range(6)]),N),N,np.clip([hexc("#9a929a")*tone]*6+[hexc("#7a727c")*tone],0,1),(0,0),uv2=(-.5,1.))

def embers(M,rng,n,R0,R1,size):
    for i in range(n):
        a=rng.uniform(0,6.3); q=rng.uniform(R0,R1); s=size*rng.uniform(.6,1.4); o=V(np.cos(a)*q,.04,np.sin(a)*q)
        P=np.array([o+V(s,0,0),o+V(0,.01,s*.45),o+V(-s,0,0),o+V(0,.01,-s*.45)]); N=np.tile(V(0,1,0),(4,1))
        M.add(P,M._orient(P,np.array([(0,1,2),(0,2,3)]),N),N,[hexc("#ff6a1e"),hexc("#ffc040"),hexc("#ff6a1e"),hexc("#d8300c")],(.9,0))

def seams(M,rng,n,R):
    """fire standing in the gaps between the outer columns"""
    for i in range(n):
        a=i*2*np.pi/n+rng.uniform(-.3,.3); o=V(np.cos(a),0,np.sin(a)); side=V(-o[2],0,o[0]); c=o*R*rng.uniform(.9,1.02); h=rng.uniform(.5,1.3)
        P=np.array([c-side*.09+V(0,-.2,0),c+side*.09+V(0,-.2,0),c+side*rng.uniform(-.08,.08)+V(0,h,0)]); N=np.tile(o,(3,1))
        M.add(P,M._orient(P,np.array([(0,1,2)]),N),N,[hexc("#ff7a1e"),hexc("#ffb838"),hexc("#a81e08")],(.95,0))
def columns(M,rng,R,H,r,rows):
    """a clustered stand of columns, tallest off centre"""
    peak=V(-.28*R,-.12*R,0)
    for i in range(-rows,rows+1):
        for j in range(-rows,rows+1):
            x=(i+.5*(j%2))*r*1.78; z=j*r*1.54; d=np.hypot(x,z)
            if d>R*rng.uniform(.82,1.05): continue
            h=H*max(.12,1-(np.hypot(x-peak[0],z-peak[1])/(R*1.45))**1.3)*rng.uniform(.75,1.12)
            hexcol(M,rng,(x,z),r*rng.uniform(.9,1.02),-.7,h+.7,(x*.012,z*.012),rng.uniform(.88,1.1))
def basalt_b(M,rng):
    columns(M,rng,1.4,2.3,.34,3); embers(M,rng,14,1.25,1.9,.2); seams(M,rng,6,1.3)
def basalt_c(M,rng):
    columns(M,rng,2.7,5.2,.52,4); embers(M,rng,24,2.5,3.4,.3); seams(M,rng,9,2.55)

def ember_vent(M,rng):
    """a throat of black glass with fire in it"""
    for i in range(11):
        a=i*2*np.pi/11+rng.uniform(-.2,.2); o=V(np.cos(a),0,np.sin(a)); q=rng.uniform(.55,.75)
        prism(M,rng,o*q+V(0,-.25,0),V(0,1,0)+o*rng.uniform(.15,.75),rng.uniform(.55,1.25),rng.uniform(.17,.27),["#0c0a12","#15111e","#241e34","#4a4268","#a89ccc"],0.,5)
    n=12; rim=[V(np.cos(i*2*np.pi/n)*.62,.2,np.sin(i*2*np.pi/n)*.62) for i in range(n)]
    P=np.array(rim+[V(0,.34,0)]); N=np.tile(V(0,1,0),(n+1,1))
    M.add(P,M._orient(P,np.array([(i,(i+1)%n,n) for i in range(n)]),N),N,[hexc("#c8260a") if i%2 else hexc("#ff7a1e") for i in range(n)]+[hexc("#ffe070")],(.95,0))
    for i in range(7):
        p=V(rng.uniform(-.4,.4),.5+i*.17,rng.uniform(-.4,.4)); octa(M,p,.016+.008*(i%3),lambda q,d: hexc("#ff8a20"),rng,.3,1.6,sway=.7,glow=1.)
    embers(M,rng,10,.8,1.4,.13)
    for i in range(6):
        a=i*1.1; o=V(np.cos(a),0,np.sin(a))*rng.uniform(.9,1.15)
        lump(M,o,rng.uniform(.18,.3),lambda p,d: mix(hexc("#1c1824"),hexc("#4a445c"),max(0,d[1])),rng,0,.3,squash=.6)

EMBER_CRYSTAL=cluster(["#2a0a10","#7a1a14","#d8481a","#ffaa38","#fff0b0"],.7,("#1c1620","#4a3c48"))
