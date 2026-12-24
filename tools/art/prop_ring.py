"""The trial ring outside Amberquay: a low round wall of pale stone with a bench along its outside, two gateways with
lamps, tall pennants and the bell that opens a trial. y=0 is the sand; the gateways lie towards -X and +X."""
from prop_quay import *
import prop_salt as PS

R=13.0; TH=.62; H=.92; GATE=np.radians(8.5)
def P(r,a,y): return V(r*np.cos(a),y,r*np.sin(a))

_face=face
def face(M,q,n,col,paint=SP,**k):
    """turned so that it shows on the side its normal points to, whichever way round its corners are given"""
    if np.dot(np.cross(q[1]-q[0],q[3]-q[0]),V(*n))>0:
        q=q[::-1]; col=col[::-1] if isinstance(col,list) else col
    _face(M,q,n,col,paint,**k)

def trial_ring(M,rng):
    for side in (0,1):
        a0,a1=GATE+side*np.pi,np.pi-GATE+side*np.pi; n=17
        for i in range(n):
            u,v=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; m=(u+v)/2; out=V(np.cos(m),0,np.sin(m)); g=.004
            for r,s,y0 in ((R,-1,-.5),(R+TH,1,.40)):                    # the wall itself: two rows of broad stones, inside and out
                rows=2 if s<0 else 1
                for k in range(rows):
                    ya=y0 if k==0 else .38; yb=.38 if rows==2 and k==0 else H-.12
                    for q in range(2):
                        p0,p1=u+(v-u)*q/2+g,u+(v-u)*(q+1)/2-g
                        if k: p0,p1=(u+g,u+(v-u)*.34-g) if q==0 else (u+(v-u)*.34+g,v-g)
                        c=mix(*ASHLAR,rng.random())*(.86 if k==0 and s<0 else 1.)
                        face(M,[P(r,p0,ya),P(r,p1,ya),P(r,p1,yb),P(r,p0,yb)],out*s,[c*.92,c*.92,c*1.05,c*1.05],SP)
            for r,s_ in ((R+.13,-1),(R+TH-.05,1)): face(M,[P(r,u,-.5),P(r,v,-.5),P(r,v,H-.05),P(r,u,H-.05)],out*s_,ASHLAR[0]*.6,SP)      # mortar
            c=mix(TRIM,ASHLAR[1],.2+.45*(i%2)); a,b=u+.002,v-.002; o=.09   # coping
            face(M,[P(R-o,a,H),P(R-o,b,H),P(R+TH+o,b,H),P(R+TH+o,a,H)],V(0,1,0),c,SP)
            face(M,[P(R-o,a,H-.16),P(R-o,b,H-.16),P(R-o,b,H),P(R-o,a,H)],-out,c*.92,SP)
            face(M,[P(R+TH+o,a,H-.16),P(R+TH+o,b,H-.16),P(R+TH+o,b,H),P(R+TH+o,a,H)],out,c*.92,SP)
            face(M,[P(R-o,a,H-.16),P(R-o,b,H-.16),P(R,b,H-.16),P(R,a,H-.16)],V(0,-1,0),c*.55,SP)
            c=mix(*ASHLAR,.35+.5*rng.random()); q0,q1=R+TH,R+TH+.72              # the watchers' bench, a step below the top
            face(M,[P(q0,a,.42),P(q0,b,.42),P(q1,b,.42),P(q1,a,.42)],V(0,1,0),c*1.05,SP)
            face(M,[P(q1,a,-.5),P(q1,b,-.5),P(q1,b,.42),P(q1,a,.42)],out,[c*.84,c*.84,c,c],SP)
        for e in (a0,a1):                                              # the ends of the wall become gate posts
            p=P(R+TH/2,e,0); c=mix(*ASHLAR,.7)
            obox(M,(p[0],.45,p[2]),(.42,.97,.42),c*.95,paint=SP); obox(M,(p[0],1.50,p[2]),(.5,.09,.5),TRIM,paint=SP)
            rod(M,(p[0],1.58,p[2]),(p[0],1.72,p[2]),.10,.16,IRONQ,7); amber_lamp(M,(p[0],1.9,p[2]),1.15); rod(M,(p[0],2.06,p[2]),(p[0],2.18,p[2]),.16,.02,IRONQ,7)
        for k in range(4):                                             # pennants, teal and terracotta in turn
            t=a0+(a1-a0)*(k+.5)/4; p=P(R+TH+.98,t,0); top=5.4+.5*(k%2); col=(QTEAL2,X("#c8562e"),X("#e8b24a"))[(k+side)%3]
            rod(M,p-V(0,.4,0),p+V(0,top,0),.075,.045,DARKW,6); rod(M,p+V(0,top,0),p+V(0,top+.22,0),.09,.01,AMBER[1],5)
            along=norm(V(-np.sin(t),0,np.cos(t))); y=top-.15
            PS.cloth(M,rng,p+V(0,y,0),p+along*1.75+V(0,y-.42,0),p+along*1.75+V(0,y-.58,0),p+V(0,y-1.15,0),col,.10,(np.cos(t),0,np.sin(t)),5,2,CREAM,sway=.5)
            rod(M,p-V(0,.4,0),p+V(0,.3,0),.24,.2,mix(*ASHLAR,.4),7,paint=SP)
    b=P(R+TH+1.4,np.radians(196),0)                                    # the bell by the city gate
    for s in (-1,1): rod(M,b+V(0,-.3,s*.62),b+V(0,2.35,s*.5),.075,.06,DARKW,6)
    rod(M,b+V(0,2.3,-.75),b+V(0,2.3,.75),.07,.07,DARKW,6)
    for y0,y1,r0,r1 in ((1.42,1.50,.34,.31),(1.50,1.78,.31,.24),(1.78,2.02,.24,.17),(2.02,2.12,.17,.05)): rod(M,b+V(0,y0,0),b+V(0,y1,0),r0,r1,mix(GOLD[0],GOLD[1],(y0-1.4)*1.2),10)
    rod(M,b+V(0,2.1,0),b+V(0,2.3,0),.03,.03,IRONQ,5); rod(M,b+V(0,1.0,0),b+V(0,1.5,0),.012,.012,CREAM,4); lump(M,b+V(0,1.38,0),.07,lambda p,d: IRONQ,rng,0,0.)
NAMES=("trial_ring",)
STAND=()
