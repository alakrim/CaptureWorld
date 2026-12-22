"""Small orchestra in numpy: strings that are plucked, bowed and blown, bells, drums, rooms. Everything is synthesised here."""
import numpy as np, subprocess, pathlib
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
SR=32000; OUT=pathlib.Path(__file__).parents[2]/"assets/audio"; rng=np.random.default_rng(11)
NOTE=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def midi(n):
    """'F#4' -> 66"""
    k=NOTE[n[0]]; i=1
    while n[i] in "#b": k+=1 if n[i]=="#" else -1; i+=1
    return k+12*(int(n[i:])+1)
def hz(m): return 440*2**((m-69)/12)
def T(d): return np.arange(int(d*SR))/SR
def lp(x,f,o=2): return sosfilt(butter(o,min(f,SR*.47),fs=SR,output="sos"),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,"high",fs=SR,output="sos"),x)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,min(b,SR*.47)],"band",fs=SR,output="sos"),x)
def noise(n): return rng.standard_normal(n)
def adsr(n,a,r,s=1.):
    e=np.full(n,s); k=min(int(a*SR),n); e[:k]=np.sin(np.linspace(0,np.pi/2,k))**2*s; q=min(int(r*SR),n); e[n-q:]*=np.cos(np.linspace(0,np.pi/2,q))**2; return e
def pluck(m,d,soft=.5,ring=3.2):
    """a string: a burst of noise runs round a loop that loses its brightness"""
    f=hz(m); n=int(d*SR); N=SR/f-soft; P=int(N); fr=N-P; g=10**(-3/(f*ring*(1 if m<60 else max(.45,1-(m-60)/60)))); a=np.zeros(P+4); a[0]=1
    for i,c in enumerate(np.convolve([1-fr,fr],[1-soft,soft])): a[P+i]-=g*c
    x=np.zeros(n); b=lp(noise(P+8),900+5200*(1-soft)+f*2)[:P]; x[:P]=b-b.mean(); pos=int(P*.18); x[pos:pos+P]-=x[:P].copy()*.7
    y=lfilter([1],a,x); y*=np.minimum(1,np.arange(n)/40); y/=np.abs(y).max()+1e-9; return y*adsr(n,.001,min(.25,d*.3))
def bell(m,d,kind="kalimba"):
    f=hz(m); t=T(d); P=dict(kalimba=[(1,1,1.1),(2.0,.12,.5),(5.4,.22,.10),(8.9,.08,.05)],glass=[(1,1,2.4),(2.76,.35,1.3),(5.40,.16,.7),(8.93,.07,.4)],celesta=[(1,1,1.6),(3.0,.18,.5),(4.0,.30,.7),(10.,.05,.12)])[kind]
    y=sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/q*(1+(m-60)/70)) for r,a,q in P if f*r<SR*.45); y[:int(.004*SR)]*=np.linspace(0,1,int(.004*SR)); return y/1.5*adsr(len(t),0,.05)
def flute(m,d,air=.05,vib=.006,reed=0.):
    t=T(d); f=hz(m); v=1+vib*np.sin(2*np.pi*(4.9+.4*rng.random())*t)*np.clip((t-.25)/.5,0,1)+.010*np.exp(-t/.05)*-1; ph=2*np.pi*np.cumsum(f*v)/SR
    y=np.sin(ph)+(.28+.2*reed)*np.sin(2*ph)+(.10+.35*reed)*np.sin(3*ph)+(.03+.25*reed)*np.sin(4*ph)+.18*reed*np.sin(5*ph); br=bp(noise(len(t)),f*.9,f*3.2)*air*6
    e=adsr(len(t),.07 if not reed else .10,min(.16,d*.4))*(1-.12*np.cos(2*np.pi*4.9*t)*np.clip((t-.3)/.5,0,1)); return (y/1.6+br*(.4+.6*np.exp(-t/.09)))*e
def strings(m,d,cut=1500,a=.5,r=.8,voices=5):
    t=T(d); f=hz(m); y=0
    for k in range(voices): ff=f*2**((k-(voices-1)/2)*.055/12)*(1+.0018*np.sin(2*np.pi*(.31+.07*k)*t+k)); ph=np.cumsum(ff)/SR+rng.random(); y=y+2*(ph%1)-1
    y=lp(y/voices,cut+f*.7)*.9; return y*adsr(len(t),min(a,d*.45),min(r,d*.5))
def choir(m,d,a=.9,r=1.2):
    x=strings(m,d,4200,a,r,6); return bp(x,480,760,1)*1.1+bp(x,900,1250,1)*.6+bp(x,2400,2900,1)*.22
def drum(kind,d=.8):
    t=T(d)
    if kind=="deep": f=52+70*np.exp(-t/.03); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.22)+lp(noise(len(t)),500)*np.exp(-t/.02)*.6
    if kind=="frame": f=92+60*np.exp(-t/.02); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.13)*.8+bp(noise(len(t)),300,1500)*np.exp(-t/.035)*.8
    if kind=="rim": return bp(noise(len(t)),900,3200)*np.exp(-t/.018)*.9+np.sin(2*np.pi*410*t)*np.exp(-t/.03)*.4
    if kind=="shaker": return hp(noise(len(t)),4500)*np.exp(-((t-.03)/.022)**2)*.5
    return hp(noise(len(t)),3000)*np.exp(-t/.5)*.4        # cymbal wash
_ir={}
def room(x,secs=2.6,bright=3800,seed=3):
    k=(secs,bright)
    if k not in _ir:
        r=np.random.default_rng(seed); n=int(secs*SR); t=np.arange(n)/SR; ir=np.stack([lp(r.standard_normal(n),bright)*np.exp(-t*6.0/secs) for _ in range(2)]); ir*=np.minimum(1,t/.012); _ir[k]=ir/np.sqrt((ir**2).sum(1,keepdims=True))
    return np.stack([fftconvolve(x[c],_ir[k][c])[:x.shape[1]] for c in range(2)])
class Score:
    """notes go on a stereo sheet; what rings past the end comes back at the beginning, so the piece loops without a seam"""
    def __init__(s,bpm,beats,tail=6.): s.q=60/bpm; s.L=int(beats*s.q*SR); s.n=s.L+int(tail*SR); s.dry=np.zeros((2,s.n)); s.wet=np.zeros((2,s.n))
    def put(s,beat,y,vol=1.,pan=0.,send=.35,loose=.010):
        i=max(0,int((beat*s.q+(rng.random()-.5)*2*loose)*SR)); y=y[:s.n-i]*vol; l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)
        for b,g in((s.dry,1),(s.wet,send)): b[0,i:i+len(y)]+=y*l*g; b[1,i:i+len(y)]+=y*r*g
    def out(s,secs=2.8,bright=3600,wet=1.1,level=.115):
        x=s.dry+room(s.wet,secs,bright)*wet; y=x[:,:s.L].copy(); k=s.n-s.L; y[:,:k]+=x[:,s.L:]; y=np.stack([hp(c,32) for c in np.concatenate([y,y],1)])[:,s.L:]
        y*=level/np.sqrt((y**2).mean()); return np.tanh(y*1.15)/1.15
def save(name,y,q=3):
    OUT.mkdir(parents=True,exist_ok=True); y=np.atleast_2d(y); pk=np.abs(y).max(); y=y*min(1,.93/pk) if pk>0 else y; raw=(y.T*32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","s16le","-ar",str(SR),"-ac",str(y.shape[0]),"-i","-","-c:a","libvorbis","-q:a",str(q),"-map_metadata","-1","-fflags","+bitexact","-flags:a","+bitexact",str(OUT/f"{name}.ogg")],input=raw,check=True)
