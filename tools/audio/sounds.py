#!/usr/bin/env python3
"""Everything one hears besides the score: blows of twelve elements, voices of the beasts, steps, tools, weather.   python3 tools/audio/sounds.py"""
from synth import *
def sw(f0,f1,d,shape=1.): t=T(d); f=f0*(f1/f0)**((t/d)**shape); return np.sin(2*np.pi*np.cumsum(f)/SR)
def ex(d,q): return np.exp(-T(d)/q)
def grains(d,rate,mk,vol=(.3,1.),dens=None):
    """many tiny sounds strewn over d seconds"""
    y=np.zeros(int((d+.5)*SR))
    for _ in range(rng.poisson(rate*d)):
        u=rng.random(); u=u if dens is None else u**dens; g=mk(); i=int(u*d*SR); g=g[:len(y)-i]; y[i:i+len(g)]+=g*rng.uniform(*vol)
    return y[:int(d*SR)]
def blip(a,b,q=.012): f=rng.uniform(a,b); return sw(f,f*1.6,.05)*ex(.05,q)
def crack(): return hp(noise(int(.02*SR)),1500)*ex(.02,.003)
def ping(a,b,q=.18): f=rng.uniform(a,b); t=T(q*4); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t))*np.exp(-t/q)
def whoosh(d,a,b,pk=.4,q=1.6):
    n=int(d*SR); t=np.arange(n)/n; x=noise(n); out=np.zeros(n); B=8
    for k in range(B): f=a*(b/a)**(k/(B-1)); w=np.exp(-((t-(k/(B-1))*.9-.05)/.16)**2); out+=bp(x,f/q**.5,f*q**.5,1)*w
    return out*np.where(t<pk,np.sin(t/pk*np.pi/2),np.cos((t-pk)/(1-pk)*np.pi/2))**1.3
def thud(f=70,d=.4,q=.09,n=.5): return sw(f*2.2,f*.8,d,.35)*ex(d,q)+lp(noise(int(d*SR)),900)*ex(d,.02)*n
def mix(*p):
    n=max(len(x)+int(o*SR) for x,o,_ in p); y=np.zeros(n)
    for x,o,g in p: i=int(o*SR); y[i:i+len(x)]+=x*g
    return y
def wet(x,secs=.9,g=.35,bright=3500): x=np.concatenate([x,np.zeros(int(secs*.6*SR))]); r=room(np.stack([x,x]),secs,bright).mean(0); return x+r*g*np.abs(x).max()/(np.abs(r).max()+1e-9)
def fin(name,x,peak=.8,q=3,fade=.03):
    x=hp(np.asarray(x,float),35); k=int(fade*SR); x[-k:]*=np.linspace(1,0,k); x[:32]*=np.linspace(0,1,32); x=np.tanh(x/np.abs(x).max()*1.3); save(name,x/np.abs(x).max()*peak,q)
def hits():
    E=dict(
     ember=mix((whoosh(.55,300,1900,.12),0,1.),(thud(80),.0,.8),(grains(.7,60,crack,dens=1.6),.03,.55),(lp(noise(int(.6*SR)),420)*ex(.6,.16),.02,.9)),
     tide=mix((whoosh(.6,2600,500,.08),0,.9),(thud(110,.3,.05,.2),0,.6),(grains(.5,55,lambda:blip(380,1300),dens=1.4),.05,.35)),
     flora=mix((whoosh(.28,900,4200,.3),0,.9),(grains(.5,130,lambda:hp(noise(int(.018*SR)),3200)*ex(.018,.005),dens=1.5),.04,.4),(thud(130,.2,.03,.3),.06,.5)),
     stone=mix((thud(58,.6,.13,1.),0,1.),(grains(.6,34,lambda:bp(noise(int(.06*SR)),500,2200)*ex(.06,.012),dens=1.7),.05,.7),(bp(noise(int(.2*SR)),250,900)*ex(.2,.05),0,.8)),
     gale=mix((whoosh(.6,700,3600,.35,2.),0,1.),(whoosh(.4,2500,900,.3),.12,.5)),
     volt=mix((np.sign(np.sin(2*np.pi*np.cumsum(90+rng.integers(0,9,int(.4*SR))[np.arange(int(.4*SR))//500*500%int(.4*SR)]*70.)/SR))*ex(.4,.09),0,.35),(hp(noise(int(.35*SR)),2200)*ex(.35,.05),0,.8),(grains(.45,70,crack,dens=1.5),.02,.8),(sw(3200,300,.12)*ex(.12,.05),0,.5)),
     frost=mix((grains(.6,34,lambda:ping(1900,5200,.10),dens=1.8),0,.5),(hp(noise(int(.25*SR)),3500)*ex(.25,.035),0,.7),(ping(1320,1330,.3),0,.4),(thud(120,.2,.03,.2),0,.4)),
     venom=mix((grains(.6,44,lambda:blip(130,560,.02),dens=1.3),0,.6),(bp(noise(int(.4*SR)),350,1500)*ex(.4,.10)*(1+.6*np.sin(2*np.pi*26*T(.4))),0,.7),(thud(90,.3,.05,.2),0,.4)),
     shade=mix((whoosh(.45,1500,220,.75),0,1.),(sw(150,52,.8)*ex(.8,.25),.3,.8),(choir(43,.7,.05,.5),.25,.8)),
     lumen=mix((ping(1046,1047,.5),0,.6),(ping(1568,1569,.45),.05,.5),(ping(2093,2094,.5),.10,.45),(grains(.7,26,lambda:ping(2600,5200,.12)),.05,.18),(whoosh(.3,1800,6000,.3),0,.3)),
     mind=mix((np.sin(2*np.pi*np.cumsum(520+190*np.sin(2*np.pi*7*T(.8))*np.exp(-T(.8)/.3))/SR)*ex(.8,.22),0,.7),(np.sin(2*np.pi*np.cumsum(780-160*np.sin(2*np.pi*7*T(.8)))/SR)*ex(.8,.18),.03,.35),(whoosh(.5,500,2200,.5),0,.35)),
     brawn=mix((thud(74,.4,.08,1.2),0,1.),(bp(noise(int(.12*SR)),700,2600)*ex(.12,.02),0,.8)))
    for k,x in E.items(): fin("hit_"+k,wet(x,.8,.28))
    for k,(a,b) in dict(ember=(400,2200),tide=(1800,700),stone=(200,700),gale=(900,4000),volt=(3000,5000),mind=(500,1500)).items(): fin("cast_"+k,wet(whoosh(.42,a,b,.4),.5,.2),.55)
# ---- voices: a buzzing source, a throat of three resonances, and a contour
def voice(path,d,form,rough=.0,breath=.12,buzz=1.,trill=0,tr=.0,open_=None):
    t=T(d); u=t/d; f=np.interp(u,*zip(*path)); f=f*(1+.012*np.sin(2*np.pi*5.5*t))*(1+tr*np.sin(2*np.pi*max(trill,1)*t)*(trill>0)); f=f*(1+rough*.09*lp(noise(len(t)),70)*3)
    ph=np.cumsum(f)/SR; src=(2*(ph%1)-1)*buzz+np.sin(2*np.pi*ph)*(1-buzz*.6); src=src*(1-rough*.5*(np.sin(2*np.pi*ph*.5)>0))+noise(len(t))*breath
    y=sum(bp(src,c/w,c*w,1)*g for c,w,g in form)+src*.05; env=np.interp(u,[0,.06,.55,1],[0,1,.8,0]) if open_ is None else np.interp(u,*zip(*open_)); return y*env
def voices():
    V=dict(
     small=mix((voice([(0,900),(.3,1500),(1,1100)],.16,[(1400,1.5,1.),(2900,1.4,.6)],buzz=.4),0,1.),(voice([(0,1100),(.4,1750),(1,1250)],.18,[(1700,1.5,1.),(3100,1.4,.6)],buzz=.4),.20,.9)),
     hound=mix((voice([(0,330),(.2,520),(1,240)],.22,[(700,1.5,1.),(1300,1.4,.8),(2600,1.3,.4)],.35,.22),0,1.),(voice([(0,360),(.2,560),(1,230)],.26,[(760,1.5,1.),(1400,1.4,.8),(2700,1.3,.4)],.35,.22),.30,1.)),
     deer=voice([(0,300),(.15,420),(.6,390),(1,280)],.75,[(620,1.4,1.),(1250,1.3,.7),(2500,1.3,.25)],.15,.10,trill=11,tr=.035),
     big=voice([(0,70),(.25,105),(.7,86),(1,58)],1.25,[(280,1.6,1.),(620,1.5,.8),(1500,1.4,.25)],.7,.25),
     bird=mix((voice([(0,1500),(.3,2500),(1,1700)],.20,[(2300,1.6,1.),(3900,1.4,.4)],.0,.06,.25),0,1.),(voice([(0,2100),(.5,1500),(1,2600)],.28,[(2300,1.6,1.),(3900,1.4,.4)],.1,.06,.25,trill=24,tr=.06),.26,.9)),
     raptor=voice([(0,900),(.12,2300),(.7,1900),(1,1000)],.7,[(1900,1.5,1.),(3300,1.4,.7)],.55,.25),
     insect=mix(*[(bp(noise(int(.03*SR)),2400,6000)*ex(.03,.006),k*.055+.02*(k>4),.9) for k in range(10)],(voice([(0,190),(.5,230),(1,180)],.55,[(2600,1.5,1.),(4400,1.3,.6)],.2,.05),.02,.8)),
     frog=mix((voice([(0,150),(.3,210),(1,120)],.26,[(480,1.5,1.),(1100,1.4,.8)],.8,.08,trill=38,tr=.25),0,1.),(voice([(0,165),(.3,240),(1,130)],.30,[(520,1.5,1.),(1200,1.4,.8)],.8,.08,trill=38,tr=.25),.34,1.)),
     whale=voice([(0,210),(.3,330),(.55,300),(.8,470),(1,390)],1.8,[(420,1.6,1.),(900,1.5,.35)],0,.03,.35),
     stone=mix((voice([(0,48),(.4,62),(1,40)],1.2,[(180,1.7,1.),(420,1.5,.7)],.9,.5),0,1.),(grains(1.1,28,lambda:bp(noise(int(.07*SR)),250,1100)*ex(.07,.015)),0,.5)),
     wisp=mix((ping(880,881,.5),0,.5),(ping(1318,1319,.5),.12,.45),(choir(76,.9,.2,.5),0,.8),(ping(1760,1761,.6),.26,.35)),
     worm=mix((voice([(0,120),(.5,190),(1,90)],.7,[(380,1.6,1.),(760,1.5,.6)],.5,.35,trill=19,tr=.12),0,1.),(grains(.6,30,lambda:blip(150,420,.02)),0,.35)))
    for k,x in V.items(): fin("v_"+k,wet(x,.9,.16),.7)
def moves():
    for k,(a,b,q,n) in dict(grass=(900,5200,.035,2),dirt=(180,1400,.028,1),stone=(500,3000,.014,1),sand=(1200,6500,.05,1),snow=(700,3600,.045,3),wood=(260,900,.03,1)).items():
        for i in range(2):
            x=mix(*[(bp(noise(int(.16*SR)),a*rng.uniform(.85,1.15),b)*ex(.16,q)*np.minimum(1,T(.16)/.006),j*.022,.9/(j+1)) for j in range(n)],(thud(95,.1,.018,.0),0,.55 if k!="wood" else 1.1)); fin(f"step_{k}{i}",x,.5)
    for i in range(2): fin(f"step_water{i}",mix((whoosh(.24,700,2600,.25),0,.8),(grains(.22,60,lambda:blip(450,1500)),.02,.5)),.5)
    fin("splash",wet(mix((whoosh(.7,2600,350,.06),0,1.),(thud(90,.3,.06,.3),0,.7),(grains(.8,70,lambda:blip(350,1500),dens=1.3),.08,.45)),.7,.25))
    fin("flap",whoosh(.30,250,900,.35)+0*T(.30),.6); fin("throw",whoosh(.34,600,2600,.5),.55); fin("roll",mix((whoosh(.3,400,1600,.4),0,.6),(bp(noise(int(.25*SR)),500,2800)*ex(.25,.06),.10,.5)),.5)
    fin("chop",wet(mix((thud(165,.2,.03,.9),0,1.),(bp(noise(int(.09*SR)),900,3600)*ex(.09,.014),0,.9),(grains(.2,30,crack),.02,.3)),.5,.2)); fin("mine",wet(mix((ping(2150,2160,.09),0,.6),(ping(3240,3250,.06),0,.4),(bp(noise(int(.1*SR)),1500,6000)*ex(.1,.012),0,.9),(thud(140,.15,.03,.4),0,.6)),.6,.25))
    fin("pick",mix((whoosh(.16,1500,4500,.4),0,.5),(grains(.14,60,lambda:hp(noise(int(.012*SR)),3000)*ex(.012,.004)),0,.6),(bell(79,.4),.06,.35)),.5); fin("eat",mix(*[(bp(noise(int(.09*SR)),500,3500)*ex(.09,.02),k*.17,.9-.2*k) for k in range(3)]),.5)
    fin("place",wet(mix((thud(120,.25,.045,.5),0,1.),(bp(noise(int(.06*SR)),400,2200)*ex(.06,.012),.0,.8),(thud(150,.2,.03,.5),.13,.5)),.5,.2),.7); fin("hammer",wet(mix(*[(mix((ping(1500+60*k,1501+60*k,.07),0,.5),(thud(200,.15,.025,.8),0,.8)),k*.17,1-.12*k) for k in range(3)]),.5,.2),.65)
def ui():
    b=lambda n,d=1.2,k="kalimba":bell(midi(n),d,k); p=lambda n,d=1.6:pluck(midi(n),d,.4)
    fin("click",mix((sw(700,480,.05)*ex(.05,.010),0,1.),(bp(noise(int(.02*SR)),1500,5000)*ex(.02,.003),0,.35)),.4); fin("open",wet(mix((whoosh(.22,500,2200,.5),0,.3),(p("D5",.8),.03,.5),(p("A5",.8),.10,.45)),.8,.3),.45); fin("close",wet(mix((whoosh(.2,1800,500,.4),0,.3),(p("A5",.6),.02,.4),(p("D5",.7),.09,.45)),.8,.3),.4)
    seq=lambda ns,st,mk,**k:mix(*[(mk(n),i*st,1.) for i,n in enumerate(ns)])
    fin("quest",wet(mix((seq(["D5","A5","F#5","D6"],.14,p),0,1.),(strings(midi("D4"),1.4,1600,.15,.9),0,.35)),1.4,.4),.65); fin("level",wet(mix((seq(["D5","F#5","A5","D6","F#6"],.09,b),0,1.),(strings(midi("D4"),1.6,2200,.08,1.),.1,.4),(strings(midi("A4"),1.6,2200,.08,1.),.1,.35),(whoosh(.7,800,5000,.6),0,.25)),1.8,.4),.7)
    fin("evolve",wet(mix((choir(62,3.4,1.2,1.2),0,.9),(choir(69,3.4,1.4,1.2),0,.8),(strings(50,3.4,900,1.2,1.2),0,.6),(seq(["A4","D5","E5","F#5","A5","D6","F#6","A6"],.19,lambda n:b(n,2.,"celesta")),.3,.7),(drum("deep",1.4),2.0,1.1),(drum("wash",2.4),2.0,.8),(seq(["D5","A5","D6"],.0,p),2.0,.6)),2.6,.5),.75)
    fin("heal",wet(mix((seq(["A5","C#6","E6"],.10,lambda n:b(n,1.4,"celesta")),0,.8),(choir(69,1.1,.3,.6),0,.4)),1.4,.4),.5); fin("bonded",wet(mix((seq(["D5","F#5","A5"],.12,p),0,.9),(seq(["E5","A5","D6"],.12,p),.42,.9),(strings(62,2.2,1800,.2,1.2),.4,.45),(strings(69,2.2,1800,.2,1.2),.4,.4),(grains(1.4,14,lambda:ping(2600,5200,.16)),.5,.14)),2.,.45),.75)
    fin("good",wet(mix((b("F#5",.8,"glass"),0,1.),(b("A5",.8,"glass"),.05,.7)),.8,.3),.55); fin("miss",wet(mix((sw(230,120,.3)*ex(.3,.09),0,1.),(pluck(midi("Eb4"),.6,.6),0,.6)),.6,.25),.55); fin("fail",wet(mix((p("F4"),0,.8),(p("D4"),.18,.8),(p("Bb3"),.36,.9)),1.2,.35),.55); fin("pulse",b("D5",.35),.35)
    fin("toast",wet(mix((b("A5",.7),0,.6),(b("D6",.9),.08,.6)),.9,.3),.4); fin("place_name",wet(mix((strings(50,2.6,1200,.7,1.4),0,.6),(strings(57,2.6,1200,.7,1.4),0,.5),(p("D5"),.35,.6),(p("A5"),.55,.5),(p("E5"),.75,.5)),2.4,.5),.6); fin("camp",wet(mix((p("G4"),0,.7),(p("D5"),.12,.6),(p("B4"),.24,.6)),1.2,.35),.5)
    fin("roar",wet(voice([(0,95),(.2,170),(.6,130),(1,70)],1.1,[(360,1.6,1.),(820,1.5,.9),(1900,1.4,.35)],.85,.45),1.2,.3),.85); fin("thunder",wet(mix((lp(noise(int(2.6*SR)),190)*np.interp(T(2.6),[0,.05,.4,.7,2.6],[0,1,.45,.7,0]),0,1.6),(bp(noise(int(.5*SR)),400,2600)*ex(.5,.07),0,.6)),2.4,.6,900),.85)
def ritual():
    """the capture: a heart, a tone that climbs while the ring closes, the tap, and how it ends"""
    rng.bit_generator.state=np.random.default_rng(23).bit_generator.state          # its own dice, so it can be baked alone
    low=lambda f,d,q: sw(f*1.7,f,d,.4)*ex(d,q)*np.minimum(1,T(d)/.008)
    lub=lambda f,g: mix((low(f,.2,.055),0,g),(lp(noise(int(.09*SR)),260)*ex(.09,.02),0,g*.7),(low(f*2,.12,.03),0,g*.35))
    fin("heart",mix((lub(62,1.),0,1.),(lub(54,1.),.16,.7)),.85)
    D=.9; t=T(D); e=np.interp(t,[0,.12,.7,D],[0,.3,1,0])**1.3; f=260*(2.2**np.minimum(1,t/.7)); ph=2*np.pi*np.cumsum(f)/SR
    fin("rise",wet((np.sin(ph)+.35*np.sin(1.5*ph)+.25*np.sin(2.005*ph)+.12*bp(noise(len(t)),900,3000)*(t/D))*e*(1+.22*np.sin(2*np.pi*np.cumsum(7+11*t/D)/SR)),.3,.2),.5,fade=.08)
    fin("snap",wet(mix((hp(noise(int(.03*SR)),2500)*ex(.03,.004),0,1.),(sw(2400,900,.05)*ex(.05,.012),0,.9),(ping(1760,1762,.09),.004,.45),(thud(150,.12,.025,.3),0,.6)),.35,.18),.85)
    fin("dud",mix((lp(thud(82,.28,.05,.8),420),0,1.),(sw(190,95,.22)*ex(.22,.06),.01,.5),(lp(noise(int(.1*SR)),600)*ex(.1,.02),0,.5)),.6)
    p=lambda n,d=1.4: pluck(midi(n),d,.35)
    fin("bond_won",wet(mix((drum("frame",.6),0,.7),(mix((p("D5",.5),0,1.),(p("F#5",.5),.11,1.),(p("A5",.5),.22,1.)),0,.9),(p("D6"),.36,1.),(p("A5"),.36,.6),(strings(midi("D4"),1.5,2400,.05,.9),.36,.5),(strings(midi("F#4"),1.5,2400,.05,.9),.36,.4),(bell(midi("D6"),1.6,"glass"),.36,.4),(drum("wash",1.6),.34,.35),(grains(1.,16,lambda:ping(2600,5200,.14)),.4,.12)),1.6,.4),.8)
    fin("bond_broke",wet(mix((crack(),0,1.),(thud(64,.5,.11,1.),0,1.),(grains(.7,70,lambda:ping(1400,4800,.07),dens=2.2),.02,.4),(sw(620,150,.7,.6)*ex(.7,.2),.02,.55),(p("Eb4",1.2),.22,.6),(p("A3",1.3),.4,.7)),1.3,.35),.8)
def hunt():
    """the chase: a beast out of breath, and a bar of small drums that lies over whatever is playing"""
    rng.bit_generator.state=np.random.default_rng(41).bit_generator.state
    def puff(d,a,b,pk):
        n=int(d*SR); t=np.arange(n)/n; e=np.where(t<pk,np.sin(t/pk*np.pi/2),np.cos((t-pk)/(1-pk)*np.pi/2))**1.6
        return bp(noise(n),a,b)*e+bp(noise(n),a*.45,a,1)*e*.5
    fin("pant",mix((puff(.16,900,3200,.6),0,.45),(puff(.27,420,1900,.22),.19,1.),(voice([(0,170),(1,120)],.2,[(520,1.6,1.),(1100,1.5,.6)],.3,.9,.3),.20,.18)),.6)
    B=.5; y=np.zeros(int(4*B*SR)+SR)                      # one bar at 120; the game matches it to the score
    def put(beat,x,g):
        i=int(beat*B*SR); y[i:i+len(x)]+=x[:len(y)-i]*g
    for beat,g in ((0,1.),(1.5,.55),(2,.8),(3.5,.45)): put(beat,drum("frame",.4),g)
    for beat in (1,3): put(beat,drum("rim",.2),.32)
    for k in range(8): put(k/2,drum("shaker",.2),.34 if k%2 else .2)
    n=int(4*B*SR); y[:SR]+=y[n:n+SR]                       # what rings past the bar comes back at its start
    save("p_chase",y[:n]/np.abs(y[:n]).max()*.7,3)
def loop(x,k=1.2):
    k=int(k*SR); w=np.linspace(0,1,k); x=np.atleast_2d(x); y=x[:,:-k].copy(); y[:,:k]=y[:,:k]*np.sqrt(w)+x[:,-k:]*np.sqrt(1-w); return y
def slow(d,lo,hi,sec): n=int(d*SR); k=max(3,int(d/sec)); return np.interp(np.arange(n)/n*k,np.arange(k+1),rng.uniform(lo,hi,k+1))
def air():
    D=15.2; n=int(D*SR); st=lambda f:np.stack([f(),f()]); amb={}
    amb["wind"]=st(lambda:bp(noise(n),120,700,1)*slow(D,.25,1.,1.6)+bp(noise(n),900,2600,1)*slow(D,.02,.22,1.1))
    def bird():
        f=rng.uniform(2100,4200); k=rng.integers(2,6); return mix(*[(sw(f*rng.uniform(.9,1.1),f*rng.uniform(.8,1.35),.09)*np.sin(np.linspace(0,np.pi,int(.09*SR)))**1.5,i*rng.uniform(.10,.15),1.) for i in range(k)])
    amb["birds"]=st(lambda:bp(noise(n),200,900,1)*slow(D,.10,.35,2.)+bp(noise(n),2500,6000,1)*slow(D,.02,.09,1.)+grains(D,.75,bird,(.05,.30)))
    amb["rain"]=st(lambda:hp(noise(n),1300)*.22+bp(noise(n),300,1200,1)*.25+grains(D,170,lambda:bp(noise(int(.012*SR)),1500,7000)*ex(.012,.003),(.1,.6))+grains(D,14,lambda:blip(700,1900),(.05,.25)))
    def cricket(): f=rng.uniform(3900,4700); return mix(*[(np.sin(2*np.pi*f*T(.022))*np.sin(np.linspace(0,np.pi,int(.022*SR))),i*.034,1.) for i in range(rng.integers(3,6))])
    amb["night"]=st(lambda:bp(noise(n),150,600,1)*slow(D,.10,.30,2.4)+grains(D,2.6,cricket,(.03,.14))+grains(D,.12,lambda:voice([(0,420),(.4,520),(1,400)],.5,[(480,1.4,1.)],0,.02,.1),(.05,.12)))
    amb["sea"]=st(lambda:sum(bp(noise(n),200,2600,1)*np.clip(np.sin(2*np.pi*(np.arange(n)/SR/7.0+p)),0,1)**2.2*g for p,g in((0,.9),(.45,.6)))+lp(noise(n),240)*.5)
    amb["cave"]=st(lambda:lp(noise(n),170)*1.1+grains(D,.8,lambda:wet(sw(900,1500,.06)*ex(.06,.014),1.6,.9),(.1,.4))+choir(38,D-.1,3,3)[:n-3200].repeat(1)[:0].sum()+bp(noise(n),300,420)*slow(D,.0,.25,2.))
    amb["ember"]=st(lambda:lp(noise(n),130)*1.8*slow(D,.6,1.,1.2)+grains(D,16,crack,(.05,.35))+grains(D,2.2,lambda:blip(70,170,.06)[:],(.3,.9)))
    amb["snow"]=st(lambda:bp(noise(n),380,1100,2)*slow(D,.08,1.,1.5)+bp(noise(n),1500,2300,2)*slow(D,.0,.35,1.3))
    amb["marsh"]=st(lambda:bp(noise(n),150,500,1)*slow(D,.10,.28,2.)+grains(D,.9,lambda:voice([(0,150),(.3,205),(1,125)],.25,[(480,1.5,1.),(1100,1.4,.8)],.8,.05,trill=38,tr=.25),(.10,.45))+grains(D,3,lambda:blip(200,600,.02),(.05,.3))+grains(D,1.6,cricket,(.02,.08)))
    for k,x in amb.items(): x=np.stack([hp(c,40) for c in loop(x)]); x*=.09/np.sqrt((x**2).mean()); save("a_"+k,np.tanh(x*1.2)/1.2,2)
def ring():
    """the bronze bell that opens a rank trial"""
    d=3.2; t=T(d); f=392.; x=sum(a*np.sin(2*np.pi*f*k*t+i)*np.exp(-t/q) for i,(k,a,q) in enumerate(((.5,.5,1.5),(1.,.9,1.1),(1.19,.45,.8),(1.5,.3,.65),(2.,.55,.6),(2.52,.22,.4),(3.01,.18,.3),(4.2,.10,.16))))
    x[:int(.02*SR)]+=(hp(noise(int(.02*SR)),1800)*ex(.02,.005))[:int(.02*SR)]*.5; fin("bell",wet(x,1.4,.25),.8)
if __name__=="__main__":
    import sys                                    # a name on the command line bakes only that part
    for f in(hits,voices,moves,ui,air,ritual,hunt,ring):
        if len(sys.argv)<2 or f.__name__ in sys.argv: f(); print(f.__name__,"done",flush=True)
