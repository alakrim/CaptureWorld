# reads single files out of a large zip on a server without fetching all of it
import sys,io,zipfile,urllib.request
import subprocess
def get(u,a,b): return subprocess.run(['curl','-sL','--retry','4','-r',f'{a}-{b}',u],capture_output=True,check=True).stdout
class R(io.RawIOBase):
    def __init__(s,u): s.u=u; s.p=0; s.n=int(sys.argv[4])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else (s.p+o if w==1 else s.n+o); return s.p
    def readinto(s,b):
        n=min(len(b),s.n-s.p)
        if n<=0: return 0
        d=get(s.u,s.p,s.p+n-1); b[:len(d)]=d; s.p+=len(d); return len(d)
z=zipfile.ZipFile(io.BufferedReader(R(sys.argv[1]),1<<20)); N=z.namelist()
if sys.argv[2]=='LIST': print(sorted({n.split('/')[1] for n in N if n.count('/')>1 and n.startswith('100STYLE')})); sys.exit()
for n in N:
    if sys.argv[2] in n and not n.endswith('/'): open(sys.argv[3]+'/'+n.split('/')[-1],'wb').write(z.read(n)); print(n,z.getinfo(n).file_size)
