#!/usr/bin/env python3
"""Validates data/beasts/*.json against docs/BEAST_SCHEMA.md. Exit 1 on any error.
Usage: validate_data.py [biome_id ...]   (no args = everything, including roster-wide targets)"""
import json, sys, re, pathlib, collections
R=pathlib.Path(__file__).parent.parent
doc=(R/"docs/BEAST_SCHEMA.md").read_text()
def ids(label):
    m=re.search(r"\*\*"+re.escape(label)+r"\*\*:\s*(.+?)(?:\n\n|\Z)",doc,re.S); return set(m.group(1).split())
FEATURES,BAIT,TAGS=ids("features"),ids("bait items"),ids("likes/dislikes extra tags")
CAPC,EVC,EVI=ids("capture condition_id"),ids("evolution condition_id"),ids("evolution items")
WORK,MATS=ids("work skills"),ids("materials")
KINDS=ids("ability id")
BODIES=set("canine feline bovine cervine ursine rodent lizard turtle elephant sauropod hedgehog biped ape hopper strider golem treant avian raptor bat moth dragonfly crab beetle spider scorpion mantis centipede serpent worm snail blob frog seal fish ray seahorse octopus jelly wisp cluster eyeling".split())
QUADS="canine feline bovine cervine ursine rodent lizard turtle elephant sauropod hedgehog".split(); SHAPE={"head","neck","legs","length","width","tail"}
BAND=dict(verdant_vale=(1,18),whisperwood=(8,28),mirror_lakes=(6,30),sunscar_dunes=(18,40),gloomfen=(20,42),stormcrest=(25,48),frostveil=(30,52),cinderlands=(35,58),sunken_coast=(15,50),hollow_deep=(40,60))
EL=set(json.loads((R/"data/elements.json").read_text())["names"]); MV=json.loads((R/"data/moves.json").read_text())
BUD={1:dict(common=(230,270),uncommon=(250,290),rare=(270,310),epic=(300,340)),2:dict(common=(320,360),uncommon=(340,380),rare=(360,430),epic=(390,430)),
3:dict(common=(420,460),uncommon=(440,480),rare=(460,510),epic=(490,540)),0:dict(common=(300,360),uncommon=(340,400),rare=(400,460),epic=(460,520),mythic=(580,640))}
CAP=dict(common=(10,35),uncommon=(25,50),rare=(45,70),epic=(65,88),mythic=(92,100))
WEA=set("clear rain storm fog snow sandstorm ashfall aurora".split())
errs=[]; allb={}; only=set(sys.argv[1:])
for b in BAND:
    f=R/f"data/beasts/{b}.json"
    if not f.exists():
        if not only or b in only: errs.append(f"{b}: file missing")
        continue
    try: arr=json.loads(f.read_text())
    except Exception as e: errs.append(f"{b}: invalid JSON {e}"); continue
    for x in arr:
        if x.get("id") in allb: errs.append(f"duplicate id {x['id']}")
        x["_f"]=b; allb[x.get("id")]=x
    n=17 if b=="verdant_vale" else 15      # the two further third stages of the first beasts
    if len(arr)!=n and (not only or b in only): errs.append(f"{b}: {len(arr)} beasts, want {n}")
into={x["evolution"]["to"]:x["id"] for x in allb.values() if x.get("evolution")}
def chk(c,w,m):
    if not c: errs.append(f"{w}: {m}")
hexc=re.compile(r"^#[0-9a-fA-F]{6}$")
for i,x in allb.items():
    if only and x["_f"] not in only: continue
    w=f"{x['_f']}/{i}"
    try:
        chk(re.match(r"^[a-z][a-z0-9_]*$",i),w,"bad id"); el=x["elements"]
        chk(1<=len(el)<=2 and set(el)<=EL and len(set(el))==len(el),w,"elements")
        r=x["rarity"]; chk(r in CAP,w,"rarity"); h=x["habitat"]
        chk(h["biomes"][0]==x["_f"] and set(h["biomes"])<=set(BAND),w,"biomes"); chk(1<=len(h["spots"])<=3,w,"spots")
        chk(h["active"] in("day","night","dawn_dusk","any"),w,"active"); chk(set(h["weather"])<=WEA,w,"weather")
        lo,hi=h["level_range"]; B=BAND[x["_f"]]; chk(B[0]<=lo<hi<=B[1]+(10 if r in("mythic","epic") else 0),w,f"level_range outside band {B}")
        e=x["ecology"]; chk(e["diet"] in("herbivore","carnivore","omnivore","mineral","energy"),w,"diet")
        chk(e["social"] in("solitary","pair","herd","pack","flock","swarm"),w,"social"); chk(e["locomotion"] in("ground","flying","water","burrow","hover"),w,"locomotion")
        chk(e["temperament"] in("docile","skittish","curious","territorial","aggressive","apex"),w,"temperament"); chk(1<=e["group_size"][0]<=e["group_size"][1],w,"group_size")
        chk(not e["prey"] or e["diet"] in("carnivore","omnivore"),w,"prey but not carnivore/omnivore")
        for p in e["prey"]: chk(p in allb and p!=i,w,f"unknown prey {p}")
        chk(2<=len(x["likes"])<=3 and set(x["likes"])<=BAIT|TAGS and set(x["likes"])&BAIT,w,"likes"); chk(2<=len(x["dislikes"])<=3 and set(x["dislikes"])<=BAIT|TAGS,w,"dislikes")
        chk(not set(x["likes"])&set(x["dislikes"]),w,"likes overlap dislikes")
        s=x["stats"]; chk(set(s)=={"hp","atk","def","spd","focus"} and all(20<=v<=180 for v in s.values()),w,"stats")
        inline=x.get("evolution") or i in into; st=x["stage"]; key=st if inline else 0
        if not inline: chk(st==1,w,"single-stage beast must be stage 1")
        bud=BUD[key].get(r); chk(bud,w,f"rarity {r} not allowed at stage {st}")
        if bud: chk(bud[0]<=sum(s.values())<=bud[1],w,f"stat sum {sum(s.values())} not in {bud}")
        m=x["moves"]; chk(5<=len(m)<=7 and len({q['id'] for q in m})==len(m),w,"5-7 unique moves"); chk(sum(q["level"]==1 for q in m)==2,w,"need exactly 2 level-1 moves")
        chk([q["level"] for q in m]==sorted(q["level"] for q in m),w,"moves not sorted by level"); br=0
        for q in m:
            if q["id"] not in MV: errs.append(f"{w}: unknown move {q['id']}"); continue
            me=MV[q["id"]]["element"]
            if me not in el:
                chk(me=="brawn",w,f"move {q['id']} element {me} not own/brawn"); br+=1
        chk(br<=2,w,"more than two off-element brawn moves")
        chk(any(MV.get(q["id"],{}).get("power",0)>0 for q in m if q["level"]==1),w,"no damaging level-1 move")
        ab=x["ability"]; chk(ab["id"] in KINDS and ab["name"] and len(ab["text"])>20,w,"ability"); chk(("at" in ab)==(ab["id"] in("haunt","shelter")),w,"ability at"); chk(ab["id"]!="haunt" or ab["at"] in TAGS,w,"ability at is not a tag"); chk(ab["id"]!="fleet" or x["ride"],w,"fleet needs a ride")
        c=x["capture"]; chk(CAP[r][0]<=c["difficulty"]<=CAP[r][1],w,f"difficulty not in {CAP[r]}"); chk(c["preferred_bait"] in BAIT,w,"preferred_bait"); chk(c["preferred_bait"] in x["likes"],w,"preferred_bait must be in likes"); chk(c["condition_id"] in CAPC,w,"capture condition_id"); chk(c["condition"],w,"condition text")
        ev=x["evolution"]
        if ev:
            t=allb.get(ev["to"]); chk(t,w,f"evolution to unknown {ev['to']}")
            if t: chk(t["stage"]==st+1 and t["_f"]==x["_f"] and t["elements"][0]==el[0],w,"evolution target stage/file/primary element mismatch")
            chk(10<=ev["level"]<=60 and 0<=ev["bond"]<=100,w,"evo level/bond"); chk(ev["item"] is None or ev["item"] in EVI,w,"evo item"); chk(ev["condition_id"] is None or ev["condition_id"] in EVC,w,"evo condition_id")
        if st>1: chk(i in into,w,"stage>1 but nothing evolves into it")
        chk(1<=len(x["work"])<=3 and set(x["work"])<=WORK and all(1<=v<=5 for v in x["work"].values()),w,"work"); chk(1<=len(x["drops"])<=3 and all(d["item"] in MATS and 0<d["chance"]<=1 for d in x["drops"]),w,"drops")
        v=x["visual"]; sh=v.get("shape",{}); chk(set(sh)<=SHAPE and all(.6<=q<=1.6 for q in sh.values()),w,"shape"); chk(v["body"] in BODIES,w,"body"); chk(.3<=v["size"]<=6,w,"size"); chk(.6<=v["bulk"]<=1.6,w,"bulk"); chk(20<=len(v.get("hook",""))<=220,w,"hook")
        chk(set(v["colors"])=={"main","belly","accent"} and all(hexc.match(q) for q in v["colors"].values()),w,"colors"); chk(2<=len(v["features"])<=5 and set(v["features"])<=FEATURES,w,f"features {set(v['features'])-FEATURES}"); chk(0<=v["glow"]<=1,w,"glow")
        chk(x["ride"] in(None,"ground","flying","water") and (not x["ride"] or v["size"]>=1.5),w,"ride"); chk(len(x["lore"])>30 and x["title"] and x["name"],w,"lore/title")
    except (KeyError,TypeError,ValueError) as e: errs.append(f"{w}: {type(e).__name__} {e}")
B=list(allb.values())
def count(f): return collections.Counter(f(x) for x in B if "elements" in x)
if not only:
    chk(sorted(x["num"] for x in B)==list(range(1,153)),"roster","nums not 1..152"); chk(len({x["name"] for x in B})==len(B),"roster","duplicate names"); chk(len({x["ability"]["name"] for x in B if "ability" in x})==len(B),"roster","two beasts share a trait name"); sets=collections.Counter(tuple(sorted(q["id"] for q in x["moves"])) for x in B); chk(max(sets.values())==1,"roster","two beasts share all their moves")
    c=count(lambda x:x["elements"][0]); [chk(c[e]>=9,"roster",f"element {e} primary only {c[e]}x (min 9)") for e in EL]
    c=count(lambda x:x["visual"]["body"]); [chk(2<=c[e]<=7,"roster",f"body {e} {c[e]}x (want 2-7)") for e in BODIES]; q=sum(c[e] for e in QUADS); chk(q<=50,"roster",f"{q} four-legged beasts (max 50)"); q=sum(1 for x in B if sum(abs(k-1)>.05 for k in x["visual"].get("shape",{}).values())>=2); chk(q>=100,"roster",f"only {q} beasts with 2+ shape changes (want 100+)")
    m=collections.Counter(x["_f"] for x in B if x["rarity"]=="mythic"); chk(all(m[b]==1 for b in BAND),"roster",f"mythics per biome {dict(m)}")
    fl=[x for x in B if x["ecology"]["locomotion"] in("flying","hover")]; chk(len(fl)>=24 and len({x["_f"] for x in fl})>=7,"roster",f"fliers {len(fl)}")
    chk(sum(x["ecology"]["locomotion"]=="water" for x in B)>=14,"roster","fewer than 14 water beasts")
    rc=count(lambda x:x["rarity"]); [chk(abs(rc[k]-n)<=6,"roster",f"rarity {k} {rc[k]} (want ~{n})") for k,n in dict(common=50,uncommon=46,rare=32,epic=12).items()]
    ln=sum(1 for x in B if x["stage"]==1 and x["evolution"]); chk(35<=ln<=42,"roster",f"{ln} evolution lines (want 35-42)")
WX=json.loads((R/"data/biomes.json").read_text())
for i,x in allb.items():
    if only: break
    w=f"{x['_f']}/{i}"; water=lambda q:q["ecology"]["locomotion"]=="water"
    for p in x["ecology"]["prey"]:
        q=allb[p]; chk(set(x["habitat"]["biomes"])&set(q["habitat"]["biomes"]),w,f"never meets its prey {p}"); chk(water(x)==water(q) or (water(q) and x["ecology"]["locomotion"] in("flying","hover")),w,f"cannot reach its prey {p}"); chk(q["visual"]["size"]<=x["visual"]["size"]*1.15,w,f"prey {p} is larger than itself")
    for q in x["habitat"]["weather"]: chk(any(q in WX[b]["weather"] for b in x["habitat"]["biomes"]),w,f"weather {q} never comes where it lives")
for b in BAND:
    X=[x for x in B if x["_f"]==b]; 
    if not X or (only and b not in only): continue
    here={x["id"] for x in X}; pr=[x for x in X if set(x["ecology"]["prey"])&here]; chk(2<=len(pr)<=6,b,f"{len(pr)} local predators, want 2-6")
# ---- the other files: what they name has to exist, everything has a use, and the story has to add up
if not only:
    J=lambda n:json.loads((R/f"data/{n}.json").read_text()); I,Q,SS,TR=J("items"),J("quests"),J("structures"),J("trades")
    for k,v in I.items():
        w=f"items/{k}"; chk(all(q in I and n>0 for q,n in v["recipe"].items()),w,"recipe names an unknown thing"); chk(bool(v["recipe"])==bool(v["station"]),w,"recipe and station go together"); chk(k not in v["recipe"],w,"made of itself"); chk(len(v["desc"])>8,w,"desc")
    use=collections.Counter(q for v in I.values() for q in v["recipe"]); use.update(q for v in SS.values() for q in v["cost"]); use.update(q for o in TR["offers"] for q in o["give"]); use.update(x["evolution"]["item"] for x in B if x["evolution"] and x["evolution"]["item"]); use.update(s["target"] for q in Q for s in q["steps"] if s["type"] in("gather","craft","offer"))
    for k,v in I.items(): chk(use[k] or v["kind"] not in("resource","material","evolution"),f"items/{k}","nothing in the game wants it")
    got=set(q["item"] for x in B for q in x["drops"])|{q for v in WX.values() for q in v["forage"]}|{k for k,v in I.items() if v["recipe"]}|{q for o in TR["offers"] for q in o["get"]}|{q for x in Q for q in x["reward"]["items"]}|set("wood stone fibre ore crystal raw_meat cinder_core geode_heart sky_plume storm_shard rime_crystal tide_pearl venom_gland night_ink dream_shell dawn_glass elder_seed".split())
    for k in I: chk(k in got,f"items/{k}","there is no way to come by it")
    for k,v in SS.items(): chk(all(q in I for q in v["cost"]) and (v["work"] is None or v["work"] in WORK),f"structures/{k}","cost or work")
    for o in TR["offers"]: chk(all(q in I for q in list(o["give"])+list(o["get"])) and o["line"],f"trades/{o['id']}","unknown thing or no line")
    for k,v in MV.items(): chk(v["element"] in EL and v["kind"] in("melee","dash","projectile","area","status","buff","heal") and v["cooldown"]>0 and 0<=v["chance"]<=1 and v["windup"]>0,f"moves/{k}","fields"); chk(any(q["id"]==k for x in B for q in x["moves"]),f"moves/{k}","nobody knows it")
    for k,v in WX.items(): chk(set(v["weather"])<=WEA and v["forage"] and all(q in I for q in v["forage"]),f"biomes/{k}","weather or forage")
    seen=set(); level=0
    for x in Q:
        w=f"quests/{x['id']}"; chk(x["after"] is None or x["after"] in seen,w,"follows something that comes later"); seen.add(x["id"]); chk(x["intro"] and x["done"],w,"needs words at both ends"); chk(all(q in I for q in x["reward"]["items"]),w,"reward")
        if x["main"]: chk(x["level"]>level,w,"the story goes up in level"); level=x["level"]
        for s in x["steps"]:
            t=s["target"]; chk(s["count"]>0 and s["text"],w,"step"); 
            if s["type"] in("gather","craft","offer"): chk(t in I,w,f"unknown thing {t}")
            if s["type"]=="build": chk(t in SS,w,f"unknown structure {t}")
            if s["type"] in("reach","echo"): chk(t in WX,w,f"unknown place {t}")
            if t.startswith("biome:"): chk(sum(t[6:] in q["habitat"]["biomes"] and q["rarity"]!="mythic" for q in B)>=5,w,"too few kinds there")
    # Firstborn shards: the story must hand out what the last chapter asks for before it asks
    have=0
    for x in Q:
        if not x["main"]: continue
        for s in x["steps"]:
            if s["type"]=="offer" and s["target"]=="firstborn_shard": chk(have>=s["count"],"quests",f"{x['id']} asks for {s['count']} shards, the story has given {have}")
            if s["type"]=="echo": have+=1
        have+=x["reward"]["items"].get("firstborn_shard",0)
print("\n".join(errs[:80])); print(f"{len(B)} beasts, {len(errs)} errors")
if B: print("elements",dict(count(lambda x:x["elements"][0])),"\nrarity",dict(count(lambda x:x["rarity"])),"\nbody",dict(count(lambda x:x["visual"]["body"])))
sys.exit(bool(errs))
