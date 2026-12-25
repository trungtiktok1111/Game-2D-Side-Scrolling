"""Independent reproducibility gate; research only, never changes source assets."""
import sys,json,copy,random,itertools,statistics,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from dataclasses import replace
from multiprocessing import Pool
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'research/power_integration'))
import model as m
import core
sys.path.insert(0,str(R/'research/orthogonal_balance'))
import team_tune as tt
C=json.loads(Path(__file__).with_name('candidate.json').read_text())
BASE=m.read_combat()
OLD=m.sim.Battle
IDS=list(m.CARDS); BR=[m.CARDS[x]['branch'] for x in IDS]
D=None;NEW=False
def init(new):
    global D,NEW
    NEW=new;D=copy.deepcopy(BASE);tt.e.PARAM=tt.variants()['mild']
    m.sim.Battle=tt.w.WindupBattle
    m.EQUIP['base_total_budget_pct']=C['gear_base_total_budget_pct'] if new else 20
    if new:
        conf=C['active_coefficient_high_tiers']
        for b in conf['branches']:
            prev=0
            for t in D['active_map'][b]['tiers']:
                n=m.cal.tier_budget(t['events'])
                if t['min_level']>=conf['min_level']:
                    f=max(conf['factor'],prev*conf['min_nominal_tier_growth']/n)
                    for e in t['events']:
                        for k in m.cal.DAMAGE_KEYS:
                            if k in e:e[k]*=f
                prev=m.cal.tier_budget(t['events'])
def main(b,l,o,gear=None):
    w=list(D['presets_map'][b]['weights'])
    if NEW and b in C['optional_preset']['branches']:
        i=1 if D['basic_map'][b]['damage_type']=='external' else 2
        n=C['optional_preset']['shift_attack_to_vitality_pp'];w[0]+=n;w[i]-=n
    return m.resolve(m.main(o,b,l,m.alloc(core.main_budget(l),tuple(w)),gear or ()),D)
def card(i,g,l,o,gear=None):
    cid=IDS[i];z=m.fixture_card(cid,g,l,D,gear or (),o)
    if not NEW:return z
    n=C['grade_base'][g]+C['grade_growth100'][g]*(l-1)//100
    p=m.alloc(n,tuple(m.CARDS[cid]['weights']));v=tuple(a+b for a,b in zip(p,z.equipment))
    return replace(z,potential=p,points=v,structural_power=sum(v))
def g(o,b,l,q,r):return m.full_gear(o,b,l,q,r)
def fight(x,y,seed):
    a=m.battle(D,x,y,seed);b=m.battle(D,x,y,seed,True)
    return a['winner'],a['ms'],a!=b
def task(z):
    l,x,y,seed,seat=z
    return fight([main(b,l,'A'+str(i)) for i,b in enumerate(x)],[main(b,l,'B'+str(i)) for i,b in enumerate(y)],seed)
def match_jobs():
    for l in core.MILESTONES:
        for x,y in itertools.combinations(BR,2):
            for seed in range(41401,41407):yield l,[x],[y],seed,-1
            for seed in (41401,41402):
                team=random.Random(seed+17).sample([b for b in BR if b not in (x,y)],4)
                for seat in range(5):
                    a,b=team.copy(),team.copy();a.insert(seat,x);b.insert(seat,y)
                    yield l,a,b,seed,seat
def evaluate(new,workers):
    work=list(match_jobs());assert len(work)==4320
    cells=defaultdict(lambda:[0,0.]);burst=defaultdict(lambda:[0,0,0,0]);err=0
    with Pool(workers,initializer=init,initargs=(new,)) as p:
        for (l,x,y,seed,seat),(w,ms,e) in zip(work,p.imap(task,work,chunksize=12)):
            err+=e
            if seat<0:
                v=burst[l];v[0]+=1;v[1]+=ms<=5000;v[2]+=ms<=8000;v[3]+=ms<=10000
            for j,b in enumerate((x[max(0,seat)],y[max(0,seat)])):
                v=cells[l,b,seat];v[0]+=1;v[1]+=.5 if w is None else int(j==w)
    assert sum(v[0] for v in cells.values())==2*len(work)
    assert all(v[0]==(54 if k[2]<0 else 18) for k,v in cells.items())
    metrics={}
    for mode,lo in [('duel',.35),('team',.30)]:
        q={k:v[1]/v[0] for k,v in cells.items() if (k[2]<0)==(mode=='duel')}
        metrics[mode]={'cells':len(q),'flags':sum(not lo<=x<=1-lo for x in q.values()),'loss':statistics.mean((x-.5)**2 for x in q.values()),'branches':{b:100*statistics.mean(x for (l,k,i),x in q.items() if b==k) for b in BR}}
        if mode=='team':
            seats={b:[100*statistics.mean(x for (l,k,i),x in q.items() if k==b and i==j) for j in range(5)] for b in BR}
            metrics[mode]['seats']=seats;metrics[mode]['worst_seat']=max(abs(x-50) for v in seats.values() for x in v)
    return {'nominal':len(work),'mirror':len(work),'mirror_errors':err,'burst':dict(burst),'metrics':metrics}
def mixed(new):
    init(new);r=defaultdict(Counter)
    def play(label,a,b,seed):
        w,t,e=fight(a,b,seed);c=r[label];c['n']+=1;c['wins']+=w==0;c['draws']+=w is None;c['short5']+=t<=5000;c['mirror_errors']+=e
    for l in core.MILESTONES:
        for i,b in enumerate(BR):
            for seed in (41501,41502):
                j=(i+1+seed%9)%10
                for q in range(1,8):
                    play('adjacent_'+str(q),[card(i,q,l,'A',g('A',b,l,4,4))],[card(j,q-1,l,'B',g('B',BR[j],l,4,4))],seed)
                play('main_black',[main(b,l,'A',g('A',b,l,4,4))],[card(i,7,l,'B',g('B',b,l,4,4))],seed)
                play('gear',[main(b,l,'A',g('A',b,l,7,10))],[main(BR[j],l,'B',g('B',BR[j],l,2,3))],seed)
                aa=[main(BR[(i+4)%10],l,'A0')];bb=[main(BR[(i+4)%10],l,'B0')]
                for k,d in enumerate((1,2,3),1):
                    aa.append(card((i+d)%10,4,l,'A'+str(k)));bb.append(card((i+d)%10,4,l,'B'+str(k)))
                seat=1+(i+seed)%4;aa.insert(seat,card(i,6,l,'A4'));bb.insert(seat,card(i,4,l,'B4'))
                play('team_red_gold',aa,bb,seed)
    return {k:dict(v,score=100*(v['wins']+.5*v['draws'])/v['n']) for k,v in r.items()}
def mainrun():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=4);p.add_argument('--mixed-only',action='store_true');a=p.parse_args()
    assert hashlib.sha256((R/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==tt.a.ENGINE_HASH
    for new in (False,True):
        if not a.mixed_only:
            z=evaluate(new,a.workers);print('REPORT_POWER_GATE_COMPONENT',json.dumps({'candidate':new,**z}),flush=True)
            if not new:base=z
            else:
                checks={'symmetry':base['mirror_errors']==z['mirror_errors']==0,'burst_per_level':all(v[1]*20<=v[0] for v in z['burst'].values()),'burst8_nonregression':all(z['burst'][l][2]<=base['burst'][l][2] for l in z['burst'])}
                for mode in ('duel','team'):
                    for k in ('loss','flags'):checks[mode+'_'+k+'_nonregression']=z['metrics'][mode][k]<=base['metrics'][mode][k]
                    checks[mode+'_branch_outlier_nonregression']=all(abs(z['metrics'][mode]['branches'][k]-50)<=abs(base['metrics'][mode]['branches'][k]-50)+5 for k in BR)
                checks['worst_seat_nonregression']=z['metrics']['team']['worst_seat']<=base['metrics']['team']['worst_seat']
                print('REPORT_POWER_GATE',json.dumps({'checks':checks,'component_pass':all(checks.values()),'production_approved':False}),flush=True)
                assert checks['symmetry']
        q=mixed(new);print('REPORT_POWER_MIXED',json.dumps({'candidate':new,'results':q,'production_approved':False}),flush=True)
        assert not any(v['mirror_errors'] for v in q.values())
if __name__=='__main__':mainrun()
