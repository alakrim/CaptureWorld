# rings.py : the line round each big city (its walls, or the water's edge), as points round its middle: `ring` in data/towns.json.
import json,math,pathlib
def circle(r,n): return [[round(r*math.cos(i*math.tau/n),1),round(r*math.sin(i*math.tau/n),1)] for i in range(n)]
RING={
 # Amberquay: the town wall in the north, behind the outer houses east and west, across the mouth of the basin
 "amberquay":[[-21,-67],[-4,-70],[11,-72],[22,-60],[46,-59],[51,-46],[47,-16],[45,8],[42,34],[37,55],[22,62],[0,64],[-22,62],[-33,61],[-45,44],[-47,20],[-50,2],[-52,-16],[-52,-46],[-44,-59],[-24,-61]],
 # Lanternford: round the outermost houses of the wood
 "lanternford":[[-64,-18],[-52,-40],[-26,-52],[4,-52],[36,-47],[55,-26],[63,0],[66,20],[60,48],[42,62],[8,60],[-28,54],[-52,36],[-62,10]],
 # Saltwell: just outside the salt walls
 "saltwell":circle(65.0,28)}
WOODS={"lanternford"}      # the forest about these is part of them: its far trees stay
if __name__=="__main__":
    p=pathlib.Path(__file__).resolve().parents[2]/'data/towns.json'; d=json.loads(p.read_text())
    for t in d['towns']:
        if t['id'] in RING: t['ring']=RING[t['id']]
        if t['id'] in WOODS: t['woods']=True
    p.write_text('{"kinds":'+json.dumps(d['kinds'],separators=(',',':'))+',\n"towns":[\n'+',\n'.join(json.dumps(q,separators=(',',':')) for q in d['towns'])+'\n]}\n'); print('rings',len(RING))
