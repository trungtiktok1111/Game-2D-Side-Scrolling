"""Executable design reference, not a production server or combat balance approval."""
from dataclasses import dataclass, replace
from bisect import bisect_right

MAX_LEVEL = 150
ATTRS = ("sinh_khi", "ngoai_cong", "noi_cong", "ngoai_phong", "noi_phong", "than_phap", "chinh_xac")
GRADE = ("trang", "luc", "lam", "tim", "vang", "cam", "do", "den")
BASE = (60, 72, 85, 100, 120, 145, 175, 210)
GROWTH = (300, 350, 400, 460, 530, 610, 710, 830)
MILESTONES = (1, 30, 60, 90, 120, 150)
CAP = (29, 59, 89, 119, 149, 150)
BREAK_COST = (0, 10, 25, 50, 90, 150)
GRADE_LEVEL = (10, 20, 30, 60, 90, 120, 150)
GRADE_COST = (20, 40, 80, 160, 320, 640, 1280)
DUPLICATE = (1, 2, 4, 8, 16, 32, 64, 128)
XP = [0]
for i in range(1, MAX_LEVEL):
    XP.append(XP[-1] + 100 + 20*(i-1) + 2*(i-1)**2)
XP = tuple(XP)

class RuleError(ValueError):
    pass

def require(ok, message):
    if not ok:
        raise RuleError(message)

def integer(n, low, high):
    return type(n) is int and low <= n <= high

def main_budget(level):
    require(integer(level, 1, MAX_LEVEL), "invalid level")
    return 100 + 10*(level-1)

def card_budget(grade, level):
    require(integer(grade, 0, 7) and integer(level, 1, MAX_LEVEL), "invalid grade/level")
    return BASE[grade] + GROWTH[grade]*(level-1)//100

def allocation(budget, weights):
    require(type(budget) is int and budget >= 0, "invalid budget")
    require(len(weights) == 7 and all(type(w) is int and w >= 0 for w in weights)
            and sum(weights) == 100 and weights[0] > 0, "invalid weights")
    a = [0]*7
    for k in range(1, budget+1):
        i = max((i for i,w in enumerate(weights) if w), key=lambda i: (k*weights[i]-100*a[i], -i))
        a[i] += 1
    return tuple(a)

@dataclass(frozen=True)
class Profile:
    xp: int = 0
    tier: int = 1

@dataclass(frozen=True)
class Card:
    id: str
    original: int
    grade: int
    profile: Profile = Profile()
    busy: bool = False

@dataclass(frozen=True)
class Account:
    owner: str
    level: int = 1
    xp: int = 0
    pills: int = 0
    seals: int = 0
    cards: tuple = ()
    version: int = 0
    # Entries (id, request tuple); durable idempotency in the reference model.
    receipts: tuple = ()

def effective(profile, main_level):
    require(integer(profile.xp, 0, XP[-1]) and integer(profile.tier, 1, 6)
            and integer(main_level, 1, 150), "bad profile")
    return min(bisect_right(XP, profile.xp), CAP[profile.tier-1], main_level)

def skill_tier(profile, main_level):
    return bisect_right(MILESTONES, effective(profile, main_level))

def apply(a, owner, version, op_id, action, *args):
    """Pure atomic transition: rejection leaves original state unchanged.
    Production must persist the returned snapshot + receipt under one DB transaction.
    Replay exact successful request returns unchanged state, even at stale version.
    """
    require(owner == a.owner and isinstance(op_id, str) and op_id, "owner/id")
    request = (action, *args)
    for key, saved in a.receipts:
        if key == op_id:
            require(saved == request, "operation ID reused with different request")
            return a
    require(type(version) is int and version == a.version, "stale version")
    cards = {c.id:c for c in a.cards}
    require(len(cards) == len(a.cards), "duplicate card")
    def get(cid):
        require(cid in cards and not cards[cid].busy, "missing or locked card")
        return cards[cid]
    changes = {}
    if action == "reward":
        # A trusted server must supply authenticated reward ID and amounts.
        require(len(args)==3 and all(type(v) is int and v >= 0 for v in args), "bad reward")
        changes.update(xp=a.xp+args[0], pills=a.pills+args[1], seals=a.seals+args[2])
    elif action == "recruit":
        cid, original = args
        require(isinstance(cid,str) and cid and integer(original,0,7), "bad card")
        if cid in cards:
            require(cards[cid].original == original, "conflicting catalog grade")
            changes["seals"] = a.seals + DUPLICATE[original]
        else:
            cards[cid] = Card(cid,original,original)
    elif action == "train":
        cid, amount = args
        c = get(cid)
        require(type(amount) is int and 0 < amount <= a.xp, "bad XP amount")
        used = min(amount, XP[-1]-c.profile.xp)
        require(used > 0, "XP cap")
        cards[cid] = replace(c, profile=replace(c.profile, xp=c.profile.xp+used))
        changes["xp"] = a.xp-used
    elif action == "break":
        cid, = args
        c = get(cid)
        p = c.profile
        require(p.tier < 6, "tier cap")
        target = MILESTONES[p.tier]
        cost = BREAK_COST[p.tier]
        require(effective(p,a.level)==CAP[p.tier-1] and p.xp>=XP[target-1]
                and a.level>=target and a.pills>=cost, "break requirements")
        cards[cid] = replace(c, profile=replace(p,tier=p.tier+1))
        changes["pills"] = a.pills-cost
    elif action == "promote":
        cid, = args
        c = get(cid)
        require(c.grade < 7, "grade cap")
        cost = GRADE_COST[c.grade]
        require(a.level>=GRADE_LEVEL[c.grade] and a.seals>=cost, "grade requirements")
        cards[cid] = replace(c, grade=c.grade+1)
        changes["seals"] = a.seals-cost
    elif action == "inherit":
        src, dst = args
        require(src!=dst, "same card")
        x,y = get(src),get(dst)
        cards[src] = replace(x,profile=y.profile)
        cards[dst] = replace(y,profile=x.profile)
    else:
        raise RuleError("unknown action")
    return replace(a, cards=tuple(cards.values()), version=a.version+1,
                   receipts=a.receipts+((op_id,request),), **changes)

def formation(accounts, leader, requester, extras, mode):
    """Return mandatory main slots then selected cards. No tactical placement yet.
    extras is {owner: (card IDs, ...)}. Partial roster is candidate policy.
    """
    owners = [a.owner for a in accounts]
    require(1<=len(owners)<=5 and len(set(owners))==len(owners), "party size/duplicate owner")
    require(leader in owners and requester==leader, "leader only")
    require(set(extras)<=set(owners), "foreign owner")
    require(mode in ("solo","party"), "mode")
    require((mode=="solo" and len(owners)==1) or (mode=="party" and len(owners)>=2), "mode size")
    slots=[(owner,"main","") for owner in owners]
    for a in accounts:
        ids=extras.get(a.owner,())
        require(len(ids)<=(4 if mode=="solo" else 2) and len(set(ids))==len(ids),"card limit/duplicate")
        available={c.id for c in a.cards if not c.busy}
        for cid in ids:
            require(cid in available,"unavailable card")
            slots.append((a.owner,"card",cid))
    require(len(slots)<=5,"formation overflow")
    return tuple(slots)
