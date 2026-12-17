import json,re,sys
sys.path.insert(0,'.')
from content import *
from devotionals import DEVOTIONALS

# ---- new lessons (days 8-28): src/new/dNN.py define KEY and LESSON={image,en:{...},es:{...}} ----
import glob,importlib.util,os
def _blocks(bl,es=False):
    o=[]
    for t,x in bl:
        o.append({"v":("@"+x) if es else x} if t=="v" else {t:x})
    return o
def _quiz(q): return [{"q":a,"o":list(b),"a":c,"e":d} for a,b,c,d in q]
for _f in sorted(glob.glob('new/d*.py')):
    _sp=importlib.util.spec_from_file_location('nl',_f); _m=importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m)
    _e=_m.LESSON['en']; _s=_m.LESSON['es']
    assert len(_e['quiz'])==len(_s['quiz'])==4 and all(a[2]==b[2] and len(a[1])==len(b[1]) for a,b in zip(_e['quiz'],_s['quiz'])), _f
    assert [t for t,_ in _e['dev']]==[t for t,_ in _s['dev']], _f+' blocks'
    assert [x for t,x in _e['dev'] if t=='v']==[x for t,x in _s['dev'] if t=='v'], _f+' verse refs'
    LESSONS[_m.KEY]={"image":_m.LESSON['image'],"prayer":_e['prayer'],"quiz":_quiz(_e['quiz']),"action":_e['action'],"journal":_e['journal'],"closing":_e['closing']}
    DEVOTIONALS[_m.KEY]=_blocks(_e['dev'])
    json.dump({"prayer":_s['prayer'],"devotional":_blocks(_s['dev'],True),"quiz":_quiz(_s['quiz']),"action":_s['action'],"journal":_s['journal']},open(f'es/{_m.KEY}.es.json','w'),ensure_ascii=False)
for _k,_d in DEVOTIONALS.items(): LESSONS[_k]['devotional']=_d
idx=json.load(open('../bible/index.json')); names=[b[0] for b in idx]
cache={}
def book(n):
    i=names.index('Psalms' if n=='Psalm' else n)
    if i not in cache: cache[i]=json.load(open(f'../bible/{i:02d}.json'))
    return cache[i]
def ref(r):
    m=re.match(r'^(.+?) (\d+):(\d+)(?:-(\d+))?$',r); b,c,v1,v2=m.group(1),int(m.group(2)),int(m.group(3)),m.group(4)
    v2=int(v2) if v2 else v1
    ch=book(b)['chapters'][c-1]
    return " ".join(ch[v-1] for v in range(v1,v2+1)).strip()
out={"modules":MODULES,"lessons":{},"prompts":GENERAL_PROMPTS,"verses":[]}
for k,L in LESSONS.items():
    L=dict(L); dev=[]
    for b in L['devotional']:
        if 'v' in b: dev.append({"v":ref(b['v']),"r":b['v']})
        else: dev.append(b)
    L['devotional']=dev; L['closing']={"t":ref(L['closing']),"r":L['closing']}
    out['lessons'][k]=L
for r in DAILY_VERSES: out['verses'].append({"t":ref(r),"r":r})
open('../content.js','w').write("window.VEREDA_CONTENT="+json.dumps(out,ensure_ascii=False)+";")
for k,L in out['lessons'].items():
    for b in L['devotional']:
        if 'v' in b: print(b['r'],'|',b['v'][:140])
