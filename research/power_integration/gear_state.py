"""Pure equipment transaction reference. Trusted server must authenticate sources,
freeze fighters during combat and persist one atomic transaction with receipt."""
from dataclasses import dataclass, replace
import model as m
import core

@dataclass(frozen=True)
class Ledger:
    owner:str
    inventory:tuple=()
    bindings:tuple=() # (gear UID, fighter ID)
    stones:int=0
    version:int=0
    receipts:tuple=()

def upgrade_cost(g):
    core.require(0<=g.reinforce<m.EQUIP['reinforcement_max'],'enhance cap')
    # Candidate resource units, NOT economic duration or paid price.
    return (g.reinforce+1)*(g.grade+1)*m.bisect_right(core.MILESTONES,g.level)

def apply(a,owner,version,op_id,action,*args,fighters=(),data=None):
    core.require(a.owner==owner and isinstance(op_id,str) and op_id,'owner/id')
    req=(action,*args)
    for key,old in a.receipts:
        if key==op_id:
            core.require(req==old,'conflicting replay')
            return a
    core.require(type(version) is int and version==a.version,'stale version')
    gear={g.uid:g for g in a.inventory};bound=dict(a.bindings)
    core.require(len(gear)==len(a.inventory) and len(bound)==len(a.bindings) and set(bound)<=set(gear),'corrupt ledger')
    ff={f.id:f for f in fighters}
    core.require(len(ff)==len(fighters) and all(f.owner==owner for f in fighters),'fighter authority')
    stones=a.stones
    if action=='grant':
        # Trusted server only. Client must never control grant contents.
        g,=args
        core.require(isinstance(g,m.Gear) and g.owner==owner and g.uid not in gear,'grant identity')
        m.gear_budget(g)
        core.require(g.reinforce==0,'grant initial reinforce')
        core.require((g.slot=='weapon' and data is not None and g.weapon_branch in data['basic_map']) or (g.slot!='weapon' and not g.weapon_branch),'grant weapon branch')
        gear[g.uid]=g
    elif action=='reward_stones':
        n,=args
        core.require(type(n) is int and n>=0,'invalid stones')
        stones+=n
    elif action=='equip':
        uid,target=args
        core.require(uid in gear and target in ff and data is not None,'unknown gear/fighter')
        core.require(uid not in bound or bound[uid]==target,'already equipped by another fighter')
        g=gear[uid];f=ff[target]
        m.gear_points(g,f.branch,data['basic_map'][f.branch]['damage_type'],owner,f.level)
        for old,t in list(bound.items()):
            if t==target and gear[old].slot==g.slot and old!=uid:del bound[old]
        bound[uid]=target
    elif action=='unequip':
        uid,=args
        core.require(uid in bound,'not equipped')
        del bound[uid]
    elif action=='enhance':
        uid,=args
        core.require(uid in gear,'unknown gear')
        g=gear[uid];cost=upgrade_cost(g)
        core.require(stones>=cost,'not enough stones')
        gear[uid]=replace(g,reinforce=g.reinforce+1);stones-=cost
    else:raise core.RuleError('unknown operation')
    return replace(a,inventory=tuple(gear.values()),bindings=tuple(sorted(bound.items())),stones=stones,
                   version=a.version+1,receipts=a.receipts+((op_id,req),))

def loadout(a):
    gear={g.uid:g for g in a.inventory};out={}
    for uid,target in a.bindings:out.setdefault((a.owner,target),[]).append(gear[uid])
    return {k:tuple(v) for k,v in out.items()}
