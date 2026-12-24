#!/usr/bin/env python3
"""Isolated +6/+10 comparison; preserves frozen v0.2 simulator and source data."""
import argparse, copy, hashlib, json, os, sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import combat_simulator_v02 as sim
import calibrate_balance_v02 as cal
from audit_v03 import plan
ENGINE_HASH='6c27227965dbad602681ea512a78540c36c271f139764715b5df2600f6883956'
OriginalUnit=sim.Unit
RATE=6
DATA=None
PRESETS={}
ALL_BUILDS=('preset','offense','guard','precision','agile','balanced')
EXTREMES=('attack','evade','accuracy','hp','external_def','internal_def')
def budget(l,r): return 100+r*(l-1)
def make_presets(data,r):
    result={}
    for b,p in data['presets_map'].items():
        w=p['weights']; a=list(w); rows=[]
        assert sum(w)==100 and w[0]>0
        for l in range(1,151):
            while sum(a)<budget(l,r):
                n=sum(a)+1
                j=max(range(7),key=lambda j:(w[j]*n-100*a[j],-j))
                a[j]+=1
            rows.append(tuple(a))
        if r==6:
            assert rows==[tuple(row) for row in p['levels_1_to_150']], b
        result[b]=rows
    return result
def points(data,b,l,k,r,presets):
    if k=='preset':return presets[b][l-1]
    B=budget(l,r);a=1 if data['basic_map'][b]['damage_type']=='external' else 2
    if k=='balanced':
        p=[0]*7;p[0]=round(.30*B);p[a]=round(.34*B);p[3]=p[4]=round(.10*B);p[5]=round(.06*B);p[6]=B-sum(p);return tuple(p)
    if k=='attack':
        p=[0]*7;p[0]=max(1,B//5);p[a]=B-p[0];return tuple(p)
    if k in ('evade','accuracy','external_def','internal_def','hp'):
        p=[0]*7;p[0]=1;p[{'evade':5,'accuracy':6,'external_def':3,'internal_def':4,'hp':0}[k]]+=B-1;return tuple(p)
    w={'offense':[24,46,8,8,4,10],'guard':[38,22,15,15,4,6],'agile':[27,28,8,8,17,12],'precision':[28,30,8,8,5,21]}[k]
    x=[B*v//100 for v in w]
    for i in sorted(range(6),key=lambda i:(-(B*w[i]%100),i))[:B-sum(x)]:x[i]+=1
    p=[x[0],0,0,x[2],x[3],x[4],x[5]];p[a]=x[1];return tuple(p)
class Potential10Unit(OriginalUnit):
    # Exact frozen initializer except budget rate. Source hash checked before use.
    def __post_init__(self):
        assert len(self.points)==7 and all(isinstance(v,int) and v>=0 for v in self.points) and 0<self.points[0] and sum(self.points)<=budget(self.level,10)
        self.maxhp=self.hp=self.points[0]*10
        self.scale=(self.level+499)/500
        self.atk=self.points[1 if self.basic['damage_type']=='external' else 2]
        self.events=sim.tier(self.active,self.level)['events']
        self.cluster=max((e.get('hop_radius_u',e.get('radius_u',0)) for e in self.events if e['mode'] in ('area','new_ring','chain','fan')),default=0)
def initworker(data,r,presets):
    global DATA,RATE,PRESETS
    DATA,RATE,PRESETS=data,r,presets
    sim.Unit=OriginalUnit if r==6 else Potential10Unit
def task(item):
    t,_=item
    l,x,y,ka,kb,seed,e,q,mirror,sc=t
    def roster(ids,k):return [(b,l,points(DATA,b,l,k,RATE,PRESETS)) for b in ids]
    aa,bb=roster(x,ka),roster(y,kb)
    r=sim.Battle(DATA,aa,bb,seed,q,e).run()
    m=sim.Battle(DATA,aa,bb,seed,q,e,mirror=True).run()
    equal=(r['winner'],r['reason'],r['ms'],r['units'])==(m['winner'],m['reason'],m['ms'],m['units'])
    return r['winner'],r['ms'],r['reason'],equal
def verify(data):
    count=0
    for rate in (6,10):
        p=make_presets(data,rate)
        for b in cal.IDS:
            last=None
            for l in range(1,151):
                for k in ALL_BUILDS+EXTREMES:
                    a=points(data,b,l,k,rate,p)
                    assert len(a)==7 and all(isinstance(v,int) and v>=0 for v in a)
                    assert a[0]>0 and sum(a)==budget(l,rate)
                    if rate==6:assert a==cal.build2(data,b,l,k),(b,l,k)
                    count+=1
                a=p[b][l-1]
                assert last is None or all(x>=y for x,y in zip(a,last))
                last=a
    assert budget(150,6)==994 and budget(150,10)==1590
    assert sim.direct_raw(31,100,1,1,31)[1]==0
    assert sim.clamp(100+20-120,0,100)==0
    assert sim.clamp(100+20-20,0,100)==100
    return count
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--rate',type=int,choices=(6,10),required=True)
    ap.add_argument('--quick',action='store_true')
    ap.add_argument('--workers',type=int,default=4)
    args=ap.parse_args()
    if hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()!=ENGINE_HASH:raise ValueError('frozen simulator changed; adapt research wrapper before running')
    base=sim.load_data(ROOT/'data/combat')
    cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text())
    if cfg['base_source_sha256']!=base['source_sha256']:raise ValueError('source mismatch')
    d=cal.apply(base,cfg)
    checks=verify(d); preset=make_presets(d,args.rate)
    jobs=list(plan())
    if len(jobs)!=27540:raise ValueError('coverage')
    if args.quick:
        pairs=set(zip(cal.IDS[::2],cal.IDS[1::2]))
        jobs=[(t,s) for t,s in jobs if t[5]==3101 and t[6] and t[3]=='preset' and (s<0 or (s in (0,4) and (t[1][s],t[2][s]) in pairs))]
    expected=Counter()
    for t,s in jobs:
        l,x,y,k,_,seed,e,*_=t
        for h in (x[max(0,s)],y[max(0,s)]):expected[f'{l}:{h}:{s+1}:{int(e)}:{k}']+=1
    if not args.quick:assert len(expected)==1020 and set(expected.values())=={54}
    stats=defaultdict(lambda:[0,0,0,0]); short=Counter(); denom=Counter(); by_level=defaultdict(lambda:[0,0,0,0]); fails=0
    with Pool(args.workers,initializer=initworker,initargs=(d,args.rate,preset)) as pool:
        for start in range(0,len(jobs),900):
            block=jobs[start:start+900]
            results=pool.map(task,block,chunksize=6)
            if len(results)!=len(block):raise ValueError('missing rows')
            for (winner,ms,reason,mirror),(t,s) in zip(results,block):
                l,x,y,k,_,seed,e,*_=t
                fails+=int(not mirror)
                if s<0 and e and k=='preset':
                    denom[l]+=1;short[l]+=int(ms<=5000)
                category='duel' if s<0 else 'team'
                ag=by_level[f'{l}:{category}'];ag[0]+=1;ag[1]+=int(winner is None);ag[2]+=ms;ag[3]+=int(ms<=5000)
                for j,h in enumerate((x[max(0,s)],y[max(0,s)])):
                    v=stats[f'{l}:{h}:{s+1}:{int(e)}:{k}'];v[0]+=1;v[1]+=.5 if winner is None else int(winner==j);v[2]+=int(ms<=5000);v[3]+=int(winner is None)
            print(f'PROGRESS rate={args.rate} {min(start+900,len(jobs))}/{len(jobs)}',flush=True)
    if set(stats)!=set(expected) or any(v[0]!=expected[k] for k,v in stats.items()):raise ValueError('coverage mismatch')
    flags=[]
    for l in sorted(denom):
        if short[l]/denom[l]>.05:flags.append(['burst',l,short[l],denom[l]])
    for key,(n,p,s,draws) in sorted(stats.items()):
        if not 0<=p<=n or not 0<=s<=n or not 0<=draws<=n:raise ValueError('cell range')
        lo=35 if key.split(':')[2]=='0' else 30
        if not lo<=100*p/n<=100-lo:flags.append(['score',key,round(100*p/n,4)])
    meta={'rate':args.rate,'quick':args.quick,'approved':False,'profile':'v0.2-frozen','source_sha256':base['source_sha256'],'engine_sha256':ENGINE_HASH,'arithmetic_checks':checks,'jobs':len(jobs),'simulations_including_mirrors':2*len(jobs),'cells':len(stats),'mirror_errors':fails,'preset_short':{l:[short[l],denom[l]] for l in sorted(denom)},'by_level':dict(by_level),'by_level_fields':['jobs','draws','total_ms','short'],'flags':len(flags)}
    print('REPORT_META '+json.dumps(meta,separators=(',',':')))
    for k,v in sorted(stats.items()):print('REPORT_CELL '+json.dumps([args.rate,k,v],separators=(',',':')))
    for f in flags:print('REPORT_FLAG '+json.dumps([args.rate,*f],separators=(',',':')))
    if os.getenv('GITHUB_STEP_SUMMARY'):
        out=[f'# Potential +{args.rate}: research only',f'Cases: {len(jobs)}; cells: {len(stats)}; mirror errors: {fails}; flags: {len(flags)}','Release approval: BLOCKED.','|Level|Preset <=5s|','|---:|---:|']
        out += [f'|{l}|{short[l]}/{denom[l]} ({100*short[l]/denom[l]:.2f}%)|' for l in sorted(denom)]
        out += ['Full cell-level results are in REPORT_META / REPORT_CELL / REPORT_FLAG in the job log. No artifact upload.']
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:print(*out,sep='\n',file=f)
    if fails:raise SystemExit('mirror mismatch')
if __name__=='__main__':main()
