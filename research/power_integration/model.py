"""Reference integration. Do not import into production; no combat formula changed."""
from dataclasses import dataclass, replace
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right
import copy, json, sys, hashlib
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'research/progression_core'),str(ROOT/'tools')]
import core
import combat_simulator_v02 as sim
import calibrate_balance_v02 as cal
CAT=json.loads(Path(__file__).with_name('catalog.json').read_text())
CARDS={c['id']:c for c in CAT['cards']}
EQUIP=CAT['equipment']
SLOTS=EQUIP['slots']
POINTS=core.ATTRS

@lru_cache(maxsize=None)
def alloc(budget,weights):
    # Same deterministic incremental allocation as core (gear may have no vitality).
    core.require(type(budget) is int and budget>=0 and len(weights)==7 and
                 all(type(x) is int and x>=0 for x in weights) and sum(weights)==100,'weights/budget')
    a=[0]*7
    for k in range(1,budget+1):
        i=max((i for i,w in enumerate(weights) if w),key=lambda i:(k*weights[i]-100*a[i],-i))
        a[i]+=1
    return tuple(a)

def read_combat():
    data=sim.load_data(ROOT/'data/combat')
    profile=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text())
    core.require(profile['base_source_sha256']==data['source_sha256'],'combat source hash mismatch')
    return cal.apply(data,profile)

def verify_catalog(data):
    core.require(len(CARDS)==len(CAT['cards'])==10,'duplicate catalog card')
    core.require({c['branch'] for c in CARDS.values()}==set(data['basic_map']),'branch coverage')
    names=[]
    for c in CARDS.values():
        w=tuple(c['weights']);p=data['basic_map'][c['branch']]
        atk=1 if p['damage_type']=='external' else 2
        core.require(core.integer(c['grade'],0,7) and w[0]>0 and w[atk]>0 and w[3-atk]==0,'catalog role')
        core.require(all(core.integer(c[k],90,110) for k in ('tempo_pct','active_pct','support_pct')),'skill scales')
        core.require(sum(w)==100 and min(w)>=0,'weights')
        names.extend(c[key] for key in ('basic','active','support'))
    core.require(len(set(names))==30,'duplicate skill name')
    core.require(sum(s['share'] for s in SLOTS.values())==100,'gear shares')
    for s in SLOTS.values():
        alloc(0,tuple(s['weights']))
        for w in s['variants'].values():alloc(0,tuple(w))

@dataclass(frozen=True)
class Gear:
    uid:str
    owner:str
    slot:str
    level:int
    grade:int
    reinforce:int=0
    weapon_branch:str=''
    style:str='standard'

@dataclass(frozen=True)
class Fighter:
    owner:str
    id:str
    branch:str
    level:int
    potential:tuple
    gear:tuple=()
    card_id:str=''
    grade:int=-1

@dataclass(frozen=True)
class Snapshot:
    owner:str
    id:str
    branch:str
    level:int
    potential:tuple
    equipment:tuple
    points:tuple
    gear_ids:tuple
    card_id:str
    structural_power:int

def gear_budget(g):
    core.require(isinstance(g.uid,str) and g.uid and isinstance(g.owner,str) and g.owner
                 and g.slot in SLOTS and core.integer(g.level,1,150) and core.integer(g.grade,0,7)
                 and core.integer(g.reinforce,0,EQUIP['reinforcement_max']),'invalid gear')
    core.require(g.style=='standard' or g.style in SLOTS[g.slot]['variants'],'unknown gear style')
    return (core.main_budget(g.level)*EQUIP['base_total_budget_pct']*SLOTS[g.slot]['share']*
            EQUIP['grade_scale_pct'][g.grade]*(100+EQUIP['reinforcement_step_pct']*g.reinforce))//100**4

def gear_points(g,branch,damage_type,owner,level):
    core.require(g.owner==owner and g.level<=level,'foreign/level gear')
    core.require((g.weapon_branch==branch) if g.slot=='weapon' else not g.weapon_branch,'weapon mismatch')
    budget=gear_budget(g)
    w=list(SLOTS[g.slot]['weights'] if g.style=='standard' else SLOTS[g.slot]['variants'][g.style])
    if damage_type=='internal':w[1],w[2]=w[2],w[1]
    return alloc(budget,tuple(w))

def main(owner,branch,level,points,gear=()):
    return Fighter(owner,'main',branch,level,tuple(points),tuple(gear))

def card(account,cid,gear=()):
    c=next((c for c in account.cards if c.id==cid),None)
    core.require(c is not None and not c.busy and cid in CARDS,'unknown/locked card')
    spec=CARDS[cid]
    core.require(c.original==spec['grade'] and core.integer(c.grade,c.original,7),'catalog grade mismatch')
    l=core.effective(c.profile,account.level)
    return Fighter(account.owner,cid,spec['branch'],l,alloc(core.card_budget(c.grade,l),tuple(spec['weights'])),tuple(gear),cid,c.grade)

def resolve(f,data):
    core.require(isinstance(f.owner,str) and f.owner and f.branch in data['basic_map'] and core.integer(f.level,1,150),'fighter')
    p=f.potential
    core.require(len(p)==7 and all(type(x) is int and x>=0 for x in p) and p[0]>0,'potential')
    if f.card_id:
        c=CARDS.get(f.card_id)
        core.require(c is not None and f.id==f.card_id and c['branch']==f.branch and
                     core.integer(f.grade,c['grade'],7) and p==alloc(core.card_budget(f.grade,f.level),tuple(c['weights'])),'card potential')
    else:
        core.require(f.id=='main' and f.grade==-1 and sum(p)<=core.main_budget(f.level),'main budget')
    core.require(len(f.gear)<=len(SLOTS) and len({g.slot for g in f.gear})==len(f.gear) and
                 len({g.uid for g in f.gear})==len(f.gear),'duplicate gear slot or ID')
    damage=data['basic_map'][f.branch]['damage_type']
    stats=[gear_points(g,f.branch,damage,f.owner,f.level) for g in f.gear]
    q=tuple(sum(g[i] for g in stats) for i in range(7));v=tuple(a+b for a,b in zip(p,q))
    # Display-only structural investment index; not a calibrated win predictor.
    inactive=2 if damage=='external' else 1
    return Snapshot(f.owner,f.id,f.branch,f.level,p,q,v,tuple(g.uid for g in f.gear),f.card_id,sum(v)-v[inactive])

def team(accounts,leader,requester,extras,mode,mains,equipment,data):
    slots=core.formation(accounts,leader,requester,extras,mode)
    by={a.owner:a for a in accounts}
    core.require(set(mains)==set(by),'exact mandatory mains')
    expected={(o,'main' if k=='main' else cid) for o,k,cid in slots}
    core.require(set(equipment)<=expected,'equipment for inactive unit')
    out=[]
    for o,k,cid in slots:
        if k=='main':
            f=mains[o]
            core.require(f.owner==o and f.id=='main' and not f.card_id and f.level==by[o].level,'main authority')
            core.require(not f.gear,'equipment must have one source')
            f=replace(f,gear=tuple(equipment.get((o,'main'),())))
        else:f=card(by[o],cid,equipment.get((o,cid),()))
        out.append(resolve(f,data))
    ids=[i for q in out for i in q.gear_ids]
    core.require(len(set(ids))==len(ids),'same gear equipped by multiple units')
    return tuple(out)

def team_power(snapshots):
    core.require(1<=len(snapshots)<=5 and len(set((s.owner,s.id) for s in snapshots))==len(snapshots),'invalid snapshots')
    return sum(s.structural_power for s in snapshots)

def battle(data,left,right,seed,mirror=False,elemental=True):
    """Adapter to existing sim. Spawn legal dummy points then replace only pre-fight
    effective stats and card skill definitions. No modifications to simulator source."""
    teams=(tuple(left),tuple(right))
    core.require(all(1<=len(t)<=5 for t in teams),'battle size')
    b=sim.Battle(data,*[[(s.branch,s.level,(1,0,0,0,0,0,0)) for s in t] for t in teams],
                 seed=seed,mirror=mirror,elemental=elemental)
    for u in b.u:
        group,slot=map(int,u.id.split(':'));s=teams[group][slot]
        u.points=s.points;u.maxhp=u.hp=10*s.points[0]
        u.atk=s.points[1 if u.basic['damage_type']=='external' else 2]
        if s.card_id:
            spec=CARDS[s.card_id]
            u.basic=copy.deepcopy(u.basic);u.active=copy.deepcopy(u.active);u.st=copy.deepcopy(u.st)
            u.basic['attack_name']=spec['basic'];u.active['skill']=spec['active']
            for k in ('base_interval_s','windup_s','recovery_s'):u.basic[k]*=spec['tempo_pct']/100
            for t in u.active['tiers']:
                for e in t['events']:
                    for k in cal.DAMAGE_KEYS:
                        if k in e:e[k]*=spec['active_pct']/100
            for k in cal.SUP_FIELDS[u.branch]:
                if k in u.st:u.st[k]*=spec['support_pct']/100
            u.events=sim.tier(u.active,u.level)['events']
    return b.run()

def fixture_main(branch,level,data,gear=(),owner='M'):
    weights=tuple(data['presets_map'][branch]['weights'])
    return resolve(main(owner,branch,level,alloc(core.main_budget(level),weights),gear),data)

def fixture_card(cid,grade,level,data,gear=(),owner='C'):
    # Controlled research counterfactual: any catalog profile in any color.
    # Bypasses acquisition only; never used for player inventory.
    c=CARDS[cid]
    p=alloc(core.card_budget(grade,level),tuple(c['weights']))
    g=tuple(gear);damage=data['basic_map'][c['branch']]['damage_type']
    q=tuple(sum(v[i] for v in [gear_points(x,c['branch'],damage,owner,level) for x in g]) for i in range(7))
    v=tuple(a+b for a,b in zip(p,q));inactive=2 if damage=='external' else 1
    return Snapshot(owner,cid,c['branch'],level,p,q,v,tuple(x.uid for x in g),cid,sum(v)-v[inactive])

def full_gear(owner,branch,level,grade=7,reinforce=10):
    return tuple(Gear(f'{owner}:{slot}',owner,slot,level,grade,reinforce,branch if slot=='weapon' else '') for slot in SLOTS)
