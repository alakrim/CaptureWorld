import numpy as np,sys,json
from PIL import Image,ImageDraw
R='/home/user/CaptureWorld/assets/world/'
h=np.fromfile(R+'height.bin','<u2').reshape(1601,1601)/200.-30
def view(cx,cz,r,out,s=10):
    i0,j0=int((cx-r+1600)/2),int((cz-r+1600)/2); n=int(r); g=h[j0:j0+n,i0:i0+n]
    col=np.zeros(g.shape+(3,)); t=np.clip(g/30,0,1)[...,None]; col=(1-t)*np.array([90,150,80])+t*np.array([235,225,200]); col[g<0]=[60,120,200]; col[g<-1.3]=[30,70,150]
    sl=np.hypot(*np.gradient(g))/2; col=col*(1-np.clip(sl,0,.8))[...,None]
    im=Image.fromarray(col.astype('u1')).resize((n*s,n*s),Image.BICUBIC); d=ImageDraw.Draw(im)
    for k in range(0,int(2*r)+1,20):
        for q in range(0,int(2*r)+1,20):
            a,b=int(k/2),int(q/2)
            if a<n and b<n: d.text((a*s,b*s),"%.0f"%g[b,a],fill=(0,0,0))
        d.line([(k/2*s,0),(k/2*s,8)],fill=(255,0,0)); d.text((k/2*s,10),"%d"%(cx-r+k),fill=(255,0,0)); d.text((2,k/2*s),"%d"%(cz-r+k),fill=(255,0,0))
    im.save(out)
view(*map(float,sys.argv[1:4]),sys.argv[4],int(sys.argv[5]) if len(sys.argv)>5 else 10)
