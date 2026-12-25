# take_in.py town ... : people, looks, words, shops and quests of these towns out of the writer's files into the game's
import json,sys, os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','data',''); T=sys.argv[1:]
def rd(f): return json.load(open(R+f))
n=rd('next_people.json'); L=rd('next_looks.json'); S=rd('next_shops.json')['shops']; t=rd('town_people.json'); P=rd('people.json'); tr=rd('trades.json')
mine=[i for i,p in n['people'].items() if p['town'] in T]
for i in mine:
    t['people'][i]=n['people'][i]; P['named'][i]=L['named'][i]
    if i in S: tr['shops'][i]=S[i]
for k in ('strangers','chatter','tasks'):
    for q in T:
        if q in n[k]: t[k][q]=n[k][q]
have={q['id'] for q in t['quests']}; places={q['id'] for q in rd('towns.json')['towns']}|{'hearthwall'}; caves={c['id'] for c in rd('caves.json')['caves']}|set(rd('finds.json')['ruins'])
left=[]
for q in n['quests']:
    if q['id'] in have: continue
    ok=(q['giver'] in t['people']) and (not q['after'] or q['after'] in have or not q['after'].startswith('t')) and all(s['type']!='place' or s['target'] in places or s['target'] in caves for s in q['steps'])
    if ok: t['quests'].append(q); have.add(q['id'])
    else: left.append(q['id'])
t['quests'].sort(key=lambda q:q['id'])
def wr(f,d,raw):
    ind=1 if raw.lstrip()[1:3]=='\n ' else None
    open(R+f,'w').write(json.dumps(d,indent=1,ensure_ascii=False)+'\n')
wr('town_people.json',t,open(R+'town_people.json').read()); wr('trades.json',tr,open(R+'trades.json').read())
raw=open(R+'people.json').read()
open(R+'people.json','w').write(json.dumps(P,indent=1,ensure_ascii=False)+'\n' if raw[:3]=='{\n ' else json.dumps(P,ensure_ascii=False)+'\n')
print('people',mine,'quests waiting',left)
