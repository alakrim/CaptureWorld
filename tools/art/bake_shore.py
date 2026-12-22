"""How far each spot lies from open water (sea level), for the strand and what grows at a lake's lip.
Reads assets/world/height.bin, writes assets/world/shore.bin (PNG, 4 m steps, grey = metres * 16). Run by bake_world.py."""
from pathlib import Path
import io, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, label
OUT=Path(__file__).resolve().parents[2]/"assets/world"
def bake():
    a=np.frombuffer((OUT/"height.bin").read_bytes(),"<u2"); n=int(round(np.sqrt(len(a)))); h=a.reshape(n,n)/200.0-30
    wet=h<-.12; lab,_=label(wet); size=np.bincount(lab.ravel()); wet&=size[lab]>=12      # a puddle in a hollow is no lake
    d=distance_transform_edt(~wet)*3200.0/(n-1)
    b=io.BytesIO(); Image.fromarray(np.clip(d[::2,::2]*16,0,255).astype("u1")).save(b,"PNG",compress_level=9); (OUT/"shore.bin").write_bytes(b.getvalue())
if __name__=="__main__": bake()
