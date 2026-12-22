#!/usr/bin/env python3
"""The score of Verdance. One tune, the Warden's theme, returns in every region in other clothes.   python3 tools/audio/music.py [name ...]"""
import sys
from synth import *
CH=dict(maj=(0,4,7),min=(0,3,7),sus=(0,5,7),m7=(0,3,7,10),maj7=(0,4,7,11),add9=(0,4,7,14),m9=(0,3,7,14),six=(0,4,7,9),five=(0,7,12),lyd=(0,4,6,11))
def chord(s):
    """'G:maj7/B' -> (bass, notes near middle C)"""
    s,_,b=s.partition("/"); r,_,k=s.partition(":"); m=midi(r+"3"); return (midi((b or r)+"2"),[m+i for i in CH[k or "maj"]])
def tune(s):
    """'A4 1 D5 1 - 2' -> notes with their beats"""
    q=s.split(); o=[]; t=0.
    for n,d in zip(q[::2],q[1::2]): d=float(d); o+=[(t,midi(n),d)] if n!="-" else []; t+=d
    return o,t
def play(S,line,inst,vol,pan=0,send=.4,up=0,at=0,stretch=1.):
    for t,m,d in tune(line)[0]: S.put(at+t*stretch,inst(m+up,max(.15,d*stretch*S.q*1.04)),vol*(.88+.24*rng.random()),pan,send)
THEME="A4 1 D5 1 E5 .5 F#5 1.5 E5 2 C#5 1 A4 1 B4 1 D5 1 F#5 1 A5 1 G5 2 F#5 1 E5 1 F#5 3 A4 1 B4 1 D5 1 G5 1.5 F#5 .5 E5 1 G5 1 F#5 1 E5 1 D5 1 E5 3 D5 1 F#5 1 B5 2 A5 2 F#5 1 C#5 1 D5 1 B4 1 G5 1.5 F#5 .5 F#5 1 E5 .5 D5 .5 A4 2 G4 1 B4 1 E5 1 G5 1 F#5 1 A5 1 D5 2 B4 1 D5 1 C#5 1 E5 1 D5 4"
THEME_CH="D:add9 A/C# B:min G:maj7 D/F# G:six E:m7 A:sus B:min F#:min G:maj7 D E:m7 D/F# A D:add9".split()
def pads(S,ch,beats=4,cut=1100,vol=.16,a=.9,inst=strings):
    for i,c in enumerate(ch):
        b,N=chord(c)
        for k,m in enumerate(N): S.put(i*beats,inst(m,beats*S.q*1.12,cut,a,1.) if inst is strings else inst(m,beats*S.q*1.12),vol,(-.5,.5,-.2,.3)[k%4],.5)
def arps(S,ch,pat,step,inst,vol,pan=.25,beats=4,up=12,ring=2.2,send=.35,skip=0.):
    for i,c in enumerate(ch):
        b,N=chord(c); W=[*N,N[0]+12,N[1]+12,N[2]+12]
        for k,p in enumerate(pat):
            if p is None or rng.random()<skip: continue
            S.put(i*beats+k*step,inst(W[p]+up,ring),vol*(1.12 if k%4==0 else .82)*(.85+.3*rng.random()),pan*np.sin(k*.9+i),send)
def bass(S,ch,beats=4,vol=.42,inst=None,hits=(0,),ring=3.):
    for i,c in enumerate(ch):
        for h in hits: S.put(i*beats+h,(inst or (lambda m,d:pluck(m,d,.72,4.)))(chord(c)[0],ring),vol,0,.18)
def title():
    S=Score(74,64); ch=THEME_CH; pads(S,ch,cut=1300,vol=.15); arps(S,ch,[0,1,2,3,4,3,2,1],.5,lambda m,d:pluck(m,d,.42),.26); bass(S,ch,hits=(0,2.5))
    play(S,THEME,lambda m,d:flute(m,d),.30,.05,.6); play(S,THEME,lambda m,d:strings(m,d,2000,.16,.3),.10,-.35,.6,-12)
    for b in(0,16,32,48): S.put(b,drum("wash",2.5),.10,.4,.6); S.put(b,drum("deep"),.35,0,.4)
    return S.out(3.2,4200)
def vale():
    ch="G:add9 C:maj7 G/B A:m7 E:min C:six G/D D:sus G:add9 E:m7 C:maj7 D A:m7 G/B C:maj7 D:sus".split(); S=Score(80,64)
    pads(S,ch,cut=850,vol=.10); arps(S,ch,[0,2,3,4,2,3,1,2],.5,lambda m,d:pluck(m,d,.5),.27,skip=.12); bass(S,ch,vol=.34)
    play(S,"- 2 D5 1 E5 1 G5 3 - 1 - 2 B4 1 D5 1 C5 2 A4 2 B4 1 D5 1 E5 2 - 2 G5 1 A5 1 B5 2 G5 2 A5 3 - 1 - 1 G5 1 E5 1 D5 1 E5 3 - 1 - 1 E5 1 G5 1 B5 1 A5 3 - 1 C5 1 E5 1 A5 1 G5 1 D5 2 B4 2 E5 1.5 D5 .5 C5 2 D5 4",lambda m,d:bell(m,1.8),.34,.2,.5)
    play(S,"- 32 G5 2 D5 2 E5 3 - 1 E5 1 G5 1 E5 2 F#5 3 - 1 E5 2 C5 2 D5 3 - 1 G5 2 E5 2 D5 4",lambda m,d:flute(m,d),.17,-.3,.7); return S.out(2.6,3600)
def wood():
    ch="E:m9 C:lyd E:m9 A:sus E:m9 G:add9 C:lyd B:min E:m9 C:lyd A:m7 E:min".split(); S=Score(66,48)
    pads(S,ch,cut=700,vol=.14,a=1.4); pads(S,ch,vol=.09,inst=choir); arps(S,ch,[0,None,2,None,3,None,4,2],.5,lambda m,d:bell(m,2.4,"celesta"),.17,skip=.25,send=.7); bass(S,ch,vol=.36)
    play(S,"- 4 B4 1.5 E5 .5 F#5 2 G5 3 - 1 E5 2 D5 2 - 2 B4 1 D5 1 B4 3 - 1 F#5 1.5 E5 .5 C5 2 D5 4 - 2 B4 1 E5 1 G5 2 F#5 1 E5 1 C5 2 A4 2 B4 4",lambda m,d:flute(m,d,.09),.24,.1,.8); return S.out(3.6,2800)
def dunes():
    ch="D:five D:five D:five D:five D:five C:min G:min D:five D:five D:five Eb:maj D:five".split(); S=Score(84,48)
    for i,c in enumerate(ch): S.put(i*4,strings(chord(c)[0]+12,4*S.q*1.1,500,.8,.9),.26,0,.4)
    arps(S,ch,[0,1,2,1,0,2,1,2],.5,lambda m,d:pluck(m,d,.35,1.6),.20,up=0,ring=1.2,skip=.2)
    for b in range(48):
        k=b%4
        if k in(0,): S.put(b,drum("deep"),.55,0,.3)
        if k in(1.5,2,3): S.put(b+(.5 if k==3 else 0),drum("frame"),.34,.2,.3)
        S.put(b+.5,drum("rim",.2),.10,-.4,.3); S.put(b,drum("shaker",.2),.10,.5,.2); S.put(b+.5,drum("shaker",.2),.07,.5,.2)
    play(S,"- 4 D5 1.5 Eb5 .5 F#5 1 G5 1 F#5 3 Eb5 1 D5 4 - 2 A4 1 C5 1 Eb5 1.5 D5 .5 C5 2 Bb4 1 C5 1 D5 2 - 4 - 1 G5 1 F#5 1 Eb5 1 D5 3 C5 1 Eb5 1 D5 .5 C5 .5 Bb4 1 C5 1 D5 4",lambda m,d:flute(m,d,.05,.012,.8),.20,-.1,.6); return S.out(2.2,3400)
def deep():
    ch="C:m9 Ab:maj7 F:min C:five Ab:lyd Eb:add9 F:m9 G:sus".split(); S=Score(56,32,8.)
    pads(S,ch,cut=520,vol=.17,a=1.8); pads(S,ch,vol=.12,inst=choir); bass(S,ch,vol=.30,inst=lambda m,d:strings(m-0,4*S.q,260,1.2,1.4))
    for i,c in enumerate(ch):
        N=chord(c)[1]
        for k in range(5): S.put(i*4+rng.random()*3.8,bell(N[rng.integers(len(N))]+24+12*(rng.random()<.3),3.2,"glass"),.09+.07*rng.random(),rng.random()*1.6-.8,1.)
    play(S,"- 4 G4 2 C5 2 Eb5 3 D5 1 C5 4 - 2 Eb5 1 G5 1 F5 2 Eb5 2 C5 4 D5 4",lambda m,d:bell(m,3.6,"glass"),.22,0,1.); return S.out(5.,2600,1.4)
def heights():
    ch="A:min F:maj7 C/E G:sus A:min D:min F:maj7 E:sus A:min C:add9 G/B F:maj7".split(); S=Score(68,48)
    pads(S,ch,cut=1500,vol=.12,a=1.2); arps(S,ch,[0,None,None,3,None,4,None,None],.5,lambda m,d:bell(m,2.6,"celesta"),.20,up=12,send=.8); bass(S,ch,vol=.32,inst=lambda m,d:strings(m,4*S.q,420,.9,1.))
    play(S,"- 2 E5 1 A5 1 G5 2 E5 1 F5 1 E5 3 C5 1 D5 4 - 1 C5 1 E5 1 A5 1 F5 2 E5 1 D5 1 C5 2 A4 2 B4 4 - 2 E5 1 C6 1 B5 2 G5 2 G5 1.5 F5 .5 D5 2 E5 4",lambda m,d:flute(m,d,.10),.22,-.15,.8); return S.out(4.,4200,1.25)
def ember():
    ch="D:five D:five Bb:maj C:maj D:five F:maj G:min A:sus".split(); S=Score(76,32)
    for i,c in enumerate(ch): b,N=chord(c); S.put(i*4,strings(b,4*S.q*1.1,380,.5,.8),.34,0,.4); S.put(i*4,strings(b+12,4*S.q*1.1,700,.9,.9),.16,.2,.5)
    pads(S,ch,vol=.10,inst=choir)
    for b in range(32):
        if b%4==0: S.put(b,drum("deep",1.2),.80,0,.5)
        if b%4 in(2,3): S.put(b+(.5 if b%4==3 else 0),drum("deep",.9),.42,-.1,.5)
        if b%2: S.put(b,drum("frame"),.26,.3,.5)
    play(S,"- 2 D4 1 F4 1 G4 1.5 F4 .5 D4 2 F4 2 G4 2 A4 2 G4 1 E4 1 - 1 A4 1 C5 1 A4 1 G4 1 F4 1 A4 2 Bb4 1.5 A4 .5 G4 2 A4 4",lambda m,d:strings(m,d,1700,.12,.25),.24,0,.6); return S.out(3.4,2400,1.2)
def night():
    ch="D:add9 B:min G:maj7 A:sus D/F# E:m7 G:six D:add9".split(); S=Score(58,32,8.)
    pads(S,ch,cut=600,vol=.13,a=1.6); arps(S,ch,[0,None,3,None,2,None,4,None],.5,lambda m,d:pluck(m,d,.62),.20,skip=.2,send=.6); bass(S,ch,vol=.26)
    play(S,"- 1 A4 1 D5 1 E5 1 F#5 3 - 1 - 1 B4 1 D5 1 F#5 1 E5 4 - 1 A4 1 F#5 1 E5 1 D5 2 B4 2 G4 1 B4 1 D5 2 D5 4",lambda m,d:bell(m,2.6,"celesta"),.28,.1,.8); return S.out(4.2,2800,1.3)
def battle():
    ch="D:min D:min Bb:maj C:maj D:min F:maj G:min A:maj D:min D:min Bb:maj C:maj G:min Bb:maj A:sus A:maj".split(); S=Score(132,64,4.)
    for i,c in enumerate(ch):
        b,N=chord(c)
        for k,p in enumerate([0,0,1,0,2,0,1,0]): S.put(i*4+k*.5,strings(([N[0],N[1],N[2]][p]),.5*S.q*.86,2100,.012,.05,4),.26*(1.25 if k%4==0 else .85),-.3,.25,.004)
        for h in(0,1.5,2.5): S.put(i*4+h,strings(b+(0 if h else 0),.6*S.q*1.4,900,.01,.10),.34,.1,.2,.004)
    pads(S,ch,cut=1500,vol=.08,a=.3)
    for b in range(64):
        k=b%4
        if k==0 or k==2: S.put(b,drum("deep"),.85 if k==0 else .5,0,.25,.003)
        if k==1 or k==3: S.put(b,drum("frame"),.55,.15,.3,.003)
        if k==3: S.put(b+.5,drum("frame"),.35,-.2,.3,.003)
        for h in(0,.5): S.put(b+h,drum("shaker",.2),.13,.5,.15,.003)
        if b%16==0: S.put(b,drum("wash",2.),.20,-.3,.5)
    play(S,"D5 1.5 E5 .5 F5 2 E5 1 D5 1 A4 2 Bb4 1.5 D5 .5 F5 2 E5 2 C5 2 D5 1.5 F5 .5 A5 2 G5 1 F5 1 C5 2 Bb4 1.5 D5 .5 G5 2 E5 2 C#5 2 A5 1.5 F5 .5 D5 2 E5 1 F5 1 A5 2 F5 1.5 D5 .5 Bb4 2 E5 2 G5 2 D5 1 G5 1 Bb5 2 A5 1 F5 1 D5 2 E5 4 C#5 4",lambda m,d:strings(m,d,2900,.05,.12,6),.24,.15,.45); return S.out(1.8,4200,.8,.13)
ALL=dict(title=title,vale=vale,wood=wood,dunes=dunes,deep=deep,heights=heights,ember=ember,night=night,battle=battle)
if __name__=="__main__":
    for n in sys.argv[1:] or ALL: y=ALL[n](); save("m_"+n,y,2); print(n,round(y.shape[1]/SR,1),"s  peak",round(float(np.abs(y).max()),2),"seam",round(float(np.abs(y[:,0]-y[:,-1]).max()),3))
