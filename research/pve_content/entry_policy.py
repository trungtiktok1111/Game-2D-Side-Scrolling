"""Reference authorization for the SAME dungeon in solo or party.
All time, run and wallet data must come from the authoritative server.
No real-money payment integration; price must be configured explicitly.
"""
from dataclasses import dataclass, replace
from datetime import datetime, timezone, timedelta
import content as c
from content import core, require

FREE_LIMIT=3
TICKET_LIMIT=3
GAME_TZ=timezone(timedelta(hours=7))

@dataclass(frozen=True)
class Wallet:
    owner:str
    premium:int=0
    tickets:int=0

@dataclass(frozen=True)
class Usage:
    owner:str
    dungeon_id:str
    day:str
    free:int=0
    paid:int=0

@dataclass(frozen=True)
class Admission:
    run:c.Run
    day:str
    entries:tuple  # (owner, "free" or "ticket")
    confirmations:tuple
    completed_run:c.Run|None=None

@dataclass(frozen=True)
class Purchase:
    id:str
    owner:str
    quantity:int
    unit_price:int

@dataclass(frozen=True)
class State:
    wallets:tuple=()
    usage:tuple=()
    admissions:tuple=()
    purchases:tuple=()

def game_day(now):
    require(isinstance(now,datetime) and now.tzinfo is not None and now.utcoffset() is not None,"server time required")
    return now.astimezone(GAME_TZ).date().isoformat()

def wallet_map(s):
    w={p.owner:p for p in s.wallets}
    require(len(w)==len(s.wallets) and all(isinstance(k,str) and k and type(v.premium) is int and v.premium>=0 and
            type(v.tickets) is int and v.tickets>=0 for k,v in w.items()),"invalid wallets")
    return w

def usage_map(s):
    m={(u.owner,u.dungeon_id,u.day):u for u in s.usage}
    require(len(m)==len(s.usage) and all(core.integer(u.free,0,FREE_LIMIT) and core.integer(u.paid,0,TICKET_LIMIT)
            and (u.paid==0 or u.free==FREE_LIMIT) for u in m.values()),"invalid usage")
    return m

def available(s,owner,dungeon_id,now):
    require(dungeon_id in c.ENCOUNTERS and c.ENCOUNTERS[dungeon_id]['kind']=="dungeon","not a dungeon")
    w=wallet_map(s);require(owner in w,"unknown wallet")
    day=game_day(now)
    u=usage_map(s).get((owner,dungeon_id,day),Usage(owner,dungeon_id,day))
    return FREE_LIMIT-u.free,TICKET_LIMIT-u.paid,w[owner].tickets

def purchase_tickets(s,owner,op_id,quantity,unit_price):
    # Historical v0.2 placeholder; currency/shop is deferred, not used by admission.
    # Only after player confirmation; unit_price from trusted shop config.
    # Real-money credit to the premium wallet must be a verified external receipt.
    require(isinstance(op_id,str) and op_id and core.integer(quantity,1,TICKET_LIMIT)
            and type(unit_price) is int and unit_price>0,"invalid purchase/config")
    p=Purchase(op_id,owner,quantity,unit_price)
    for old in s.purchases:
        if old.id==op_id:
            require(old==p,"conflicting purchase replay")
            return s
    w=wallet_map(s);require(owner in w,"unknown wallet")
    wallet=w[owner];cost=quantity*unit_price
    require(wallet.premium>=cost,"insufficient premium currency")
    w[owner]=replace(wallet,premium=wallet.premium-cost,tickets=wallet.tickets+quantity)
    return replace(s,wallets=tuple(w.values()),purchases=s.purchases+(p,))

def admit(s,run,confirmed_paid,now):
    """Invoke AFTER c.start validates all ready players/roster, BEFORE combat.
    Returns new state only if ALL members qualify. Reserves, never debits.
    One active dungeon per member; server must also lock inventory/roster.
    Persist this entire state + run atomically on server before triggering battle.
    """
    require(run.encounter_id in c.ENCOUNTERS and c.ENCOUNTERS[run.encounter_id]["kind"]=="dungeon","not dungeon")
    require(not run.outcome and not run.grants,"already resolved run")
    owners=tuple(x[0] for x in run.snapshots)
    require(1<=len(owners)<=5 and len(set(owners))==len(owners),"invalid participants")
    confirms=tuple(sorted(confirmed_paid))
    require(len(set(confirms))==len(confirms) and set(confirms)<=set(owners),"invalid paid confirmations")
    for old in s.admissions:
        if old.run.id==run.id:
            require(old.run==run and old.confirmations==confirms,"conflicting admission replay")
            return s,old
    # Reserve access by locking every participant until authoritative settlement.
    locked={owner for a in s.admissions if a.completed_run is None for owner,_ in a.entries}
    require(not locked.intersection(owners),"participant already has an active dungeon")
    day=game_day(now);w=wallet_map(s);u=usage_map(s);entries=[]
    for owner in owners:
        require(owner in w,"unknown wallet")
        key=(owner,run.encounter_id,day)
        count=u.get(key,Usage(*key))
        if count.free<FREE_LIMIT:
            require(owner not in confirms,"unexpected paid confirmation for free entry")
            entries.append((owner,"free"))
        else:
            require(count.paid<TICKET_LIMIT,"daily dungeon limit reached")
            require(owner in confirms,"paid entry not confirmed")
            require(w[owner].tickets>=1,"dungeon ticket required")
            entries.append((owner,"ticket"))
    admission=Admission(run,day,tuple(entries),confirms)
    return replace(s,admissions=s.admissions+(admission,)),admission

def settle_admitted(state,run,players,outcome):
    """A successful clear alone commits the quota and ticket.
    Loss/timeout/abandon releases the reservation without spending anything.
    Return (new_state, finished_run, updated_players). Production must persist
    the complete result along with existing reward/gear ledgers atomically.
    """
    if c.ENCOUNTERS[run.encounter_id]["kind"]!="dungeon":
        finished,updated=c.settle(run,players,outcome)
        return state,finished,updated
    original=replace(run,outcome="",grants=())
    matches=[a for a in state.admissions if a.run.id==original.id]
    require(len(matches)==1 and matches[0].run==original,"dungeon admission required")
    admission=matches[0]
    if admission.completed_run is not None:
        require(not run.outcome or run==admission.completed_run,"conflicting finished run")
        finished,updated=c.settle(admission.completed_run,players,outcome)
        return state,finished,updated
    require(not run.outcome and not run.grants,"unrecorded finished run")
    # Validate authoritative combat outcome and progression before debiting.
    finished,updated=c.settle(admission.run,players,outcome)
    w=wallet_map(state);u=usage_map(state)
    if outcome=="win":
        for owner,kind in admission.entries:
            key=(owner,run.encounter_id,admission.day)
            count=u.get(key,Usage(*key))
            require(owner in w,"unknown wallet")
            if kind=="free":
                require(count.free<FREE_LIMIT,"free reservation unavailable")
                u[key]=replace(count,free=count.free+1)
            else:
                require(kind=="ticket" and count.free==FREE_LIMIT and count.paid<TICKET_LIMIT,
                        "ticket reservation unavailable")
                require(w[owner].tickets>=1,"reserved ticket unavailable")
                w[owner]=replace(w[owner],tickets=w[owner].tickets-1)
                u[key]=replace(count,paid=count.paid+1)
    newad=replace(admission,completed_run=finished)
    return replace(state,wallets=tuple(w.values()),usage=tuple(u.values()),
                   admissions=tuple(newad if a.run.id==run.id else a for a in state.admissions)),finished,updated
