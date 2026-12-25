"""One-pass PvE progression/content reference. No combat simulator or runtime.
Dungeon roster validation is not admission: use entry_policy.admit and settle_admitted.
"""
from dataclasses import dataclass, replace
from bisect import bisect_right
from pathlib import Path
import hashlib, json, random, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'research/progression_core'))
import core
from core import require
MON=json.loads((ROOT/'research/pve_catalog/monster_catalog_v0.1.json').read_text())
POWER=json.loads((ROOT/'research/power_integration/catalog.json').read_text())
ENEMIES={x['id']:x for x in MON['enemy_catalog']}
CARDS={x['id']:x for x in POWER['cards']}
BRANCHES={x['branch'] for x in CARDS.values()}
SLOTS=tuple(POWER['equipment']['slots'])
# Conditional weights per 10,000 after obtaining an item; zero = not yet available.
DROP=(
 (7000,2400,600,0,0,0,0,0),
 (5300,2800,1300,500,100,0,0,0),
 (4500,2700,1500,850,350,100,0,0),
 (4000,2600,1650,1000,500,200,50,0),
 (3500,2500,1800,1100,650,300,130,20),
 (3100,2400,1850,1250,750,400,200,50),
)
DUNGEON_LEVELS=(5,15,25,35,45,55,65,75,85,95,105,115,125,135,145,150)
DUNGEON_NAMES=("Thanh Trúc Tiểu Kính","Hắc Phong Sơn Trại","Trấn Cốc Mật Đạo",
 "Hoàng Sa Cổ Lộ","Hàn Uyên Thủy Động","Kim Sa Đao Vực","Hàn Nham U Cốc",
 "Thiên Mộc Linh Đài","Huyền Nham Thạch Điện","Tử Kim Cổ Quan","U Cốc Độc Trận",
 "Huyền Thổ Địa Cung","Thiết Vân Kiếm Các","Cửu Diệp U Lâm","Thiên Hỏa Huyền Điện",
 "U Mộc Thiên Cảnh")
TUTORIAL=(
 dict(id="q01",name="Nhập Môn",event="main_created",requires=None,reward={"card_xp":20}),
 dict(id="q02",name="Khai Mạch",event="valid_potential_allocated",requires="q01",reward={"card_xp":20}),
 dict(id="q03",name="Sơ Nhập Giang Hồ",event="clear:train_001",requires="q02",reward={"card_xp":40,"stones":1}),
 dict(id="q04",name="Hộ Thân Lợi Khí",event="equipment_equipped",requires="q03",reward={"stones":2}),
 dict(id="q05",name="Kết Giao Hiệp Khách",event="choose_owned_or_recruit_starter",requires="q03",
      reward={"starter_choice":["hk_tl_quyen","hk_nd_dao"]}),
 dict(id="q06",name="Đồng Tâm Tu Luyện",event="card_trained",requires="q05",reward={"card_xp":50}),
 dict(id="q07",name="Tiểu Thí Phong Mang",event="clear:dungeon_005",requires="q03",reward={"pills":2,"seals":5,"stones":3}),
 dict(id="q08",name="Hiệp Lực Đồng Hành",event="party_dungeon_clear",requires="q07",optional=True,reward={"seals":5,"stones":3}),
)
def band(level):
    require(core.integer(level,1,150),"invalid level")
    return bisect_right(core.MILESTONES,level)

def xp_cost(level):
    # Keep existing progression curve, at cap use prior step only for card EXP.
    i=min(level,149)
    return core.XP[i]-core.XP[i-1]

def wave(l,roles):
    return tuple((f"pve_{band(l):02d}_{role}",l) for role in roles)

def content():
    out={}
    for l in range(1,151):
        roles=("vanguard","skirmisher") if l<=4 else ("vanguard","skirmisher","ranged")
        if l>=30 and l%5==0: roles=roles+("ranged",)
        uid=f"train_{l:03d}"
        out[uid]=dict(id=uid,kind="training",name=f"Luyện cấp {l}",level=l,min_level=l,
           modes=["solo"],waves=[wave(l,roles)],reward_key="training",
           deadline_ms=MON['encounter_rules']['deadline_ms'])
    for i,(l,name) in enumerate(zip(DUNGEON_LEVELS,DUNGEON_NAMES)):
        uid=f"dungeon_{l:03d}"
        # Three waves; no difference between solo and party.
        waves=[wave(l,("vanguard","skirmisher","ranged")),
               wave(l,("elite","ranged","skirmisher") if i%2 else ("vanguard","elite","ranged")),
               wave(l,("boss","vanguard") if l>=30 else ("boss",))]
        out[uid]=dict(id=uid,kind="dungeon",name=name,level=l,min_level=l,
            modes=["solo","party"],waves=waves,reward_key="dungeon",
            deadline_ms=MON['encounter_rules']['deadline_ms'])
    return out
ENCOUNTERS=content()

def level_from_xp(value):
    require(core.integer(value,0,core.XP[-1]),"main xp out of range")
    return bisect_right(core.XP,value)
def xp_factor(main_level,encounter_level):
    gap=main_level-encounter_level
    require(gap>=0,"underlevel")
    return 100 if gap<=5 else 50 if gap<=15 else 0

@dataclass(frozen=True)
class Player:
    account: core.Account
    branch: str
    main_xp: int = 0
    clears: tuple = ()

@dataclass(frozen=True)
class Run:
    id:str
    encounter_id:str
    mode:str
    snapshots:tuple # fixed player IDs, version, level, first-clear flag, branch
    slots:tuple
    seed:int # supplied by authoritative server, never client
    outcome:str=""
    grants:tuple=()

@dataclass(frozen=True)
class Grant:
    owner:str
    receipt:str
    main_xp:int
    card_xp:int
    pills:int
    seals:int
    stones:int
    equipment:tuple # UID, grade, level, slot, weapon_branch; no item if empty
    first_clear:bool
    clear_id:str

def start(run_id,encounter_id,mode,players,leader,requester,extras,ready,seed):
    require(isinstance(run_id,str) and run_id and type(seed) is int and seed>=0,"invalid run authority")
    require(encounter_id in ENCOUNTERS,"unknown encounter")
    e=ENCOUNTERS[encounter_id]
    require(mode in e["modes"],"not available in mode")
    ids=[p.account.owner for p in players]
    require(set(ready)==set(ids) and len(ready)==len(ids),"all members must ready")
    for p in players:
        require(p.branch in BRANCHES and p.account.level==level_from_xp(p.main_xp),"bad player snapshot")
        require(p.account.level>=e["min_level"],"level requirement")
    slots=core.formation([p.account for p in players],leader,requester,extras,mode)
    snap=tuple((p.account.owner,p.account.version,p.account.level,encounter_id not in p.clears,p.branch) for p in players)
    return Run(run_id,encounter_id,mode,snap,slots,seed)

def make_grant(run,snapshot):
    owner,version,level,first,branch=snapshot
    e=ENCOUNTERS[run.encounter_id];l=e['level'];t=band(l);cost=xp_cost(l)
    dungeon=e['kind']=="dungeon"
    main_xp=(cost*(25 if dungeon else 10)+99)//100
    card_xp=(cost*(40 if dungeon else 16)+99)//100
    pills=(2*t if dungeon else int(l>=20))
    seals=(3*t if dungeon else int(l>=10))
    stones=(4*t if dungeon else t)
    if first and dungeon:
        main_xp+=(cost*20+99)//100
        card_xp+=(cost*20+99)//100
        pills+=5*t;seals+=10*t;stones+=5*t
    main_xp=0 if level==150 else main_xp*xp_factor(level,l)//100
    # One personal independent RNG stream, fixed by server run/owner.
    digest=hashlib.sha256(json.dumps([run.seed,run.id,owner],ensure_ascii=False,separators=(',',':')).encode()).digest()
    rng=random.Random(int.from_bytes(digest,'big'))
    tutorial=e['id']=="train_001" and first
    gear=()
    if tutorial or (dungeon and first) or rng.randrange(10000)<(2500 if dungeon else 800):
        if tutorial:
            grade=0;slot="armor"
        else:
            roll=rng.randrange(10000);c=0
            for grade,w in enumerate(DROP[t-1]):
                c+=w
                if roll<c:break
            slot=rng.choice(SLOTS)
        uid=hashlib.sha256(json.dumps([run.id,owner,'gear'],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
        gear=(uid,grade,l,slot,branch if slot=="weapon" else "")
    receipt=hashlib.sha256(json.dumps([run.id,owner],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    return Grant(owner,receipt,main_xp,card_xp,pills,seals,stones,gear,first,e['id'])

def settle(run,players,outcome):
    """Pure settlement for trusted battle results. Production must persist updated
    accounts, run receipt, fixed grants and gear-stone ledger in one transaction.
    This model mutates only progression; equipment and stones are immutable grant
    intents for existing gear_state, not a parallel inventory."""
    require(outcome in ("win","loss","timeout","abandon"),"bad outcome")
    require(len(players)==len(run.snapshots),"participant count changed")
    by={p.account.owner:p for p in players}
    require(len(by)==len(players) and set(by)=={s[0] for s in run.snapshots},"participant mismatch")
    if run.outcome:
        require(run.outcome==outcome,"conflicting outcome replay")
        return run,tuple(players)
    for owner,version,level,first,branch in run.snapshots:
        p=by[owner]
        require(p.account.version==version and p.account.level==level and p.branch==branch
                and (run.encounter_id not in p.clears)==first,"stale snapshot")
    if outcome!="win":
        return replace(run,outcome=outcome),tuple(players)
    grants=tuple(make_grant(run,s) for s in run.snapshots)
    changes={}
    for g in grants:
        p=by[g.owner]
        require(not any(key==g.receipt for key,_ in p.account.receipts),"run receipt already used")
        a=core.apply(p.account,g.owner,p.account.version,g.receipt,"reward",g.card_xp,g.pills,g.seals)
        main_xp=min(core.XP[-1],p.main_xp+g.main_xp)
        a=replace(a,level=level_from_xp(main_xp))
        # Clear once shared across modes; not paid a second first-clear.
        changes[g.owner]=replace(p,account=a,main_xp=main_xp,
                                 clears=tuple(sorted(set(p.clears)|{g.clear_id})))
    return replace(run,outcome=outcome,grants=grants),tuple(changes[p.account.owner] for p in players)

def catalog():
    return dict(schema_version="0.1",status="reference_not_production",production_approved=False,
      source_catalog="research/pve_catalog/monster_catalog_v0.1.json",
      dungeon_entry_policy={"same_dungeon_id":True,"shared_solo_party_counter":True,"free_entries":3,"additional_ticket_entries":3,"scope":"per_account_per_dungeon_per_day_proposed","reset":"00:00 Asia/Ho_Chi_Minh proposed","consume":"on_authoritative_win_only","consume_on_battle_loss":False,"all_party_members_own_entry":True,"additional_entry_cost":{"item":"dungeon_ticket","quantity":1},"ticket_purchase_currency":"nguyen_bao","ticket_price":None,"explicit_paid_confirmation":True,"real_payment_implemented":False,"reserve":"at_server_admission_without_debit","consume_ticket_on_loss":False,"consume_on_timeout_or_abandon":False,"one_active_dungeon_per_player":True,"win_counts_against":"admission_day_proposed","locked_premium_currency":"nguyen_bao_khoa","locked_currency_ticket_eligibility":"pending_currency_design","currency_system_status":"record_only_deferred"},
      main_xp_curve="existing progression_core.XP; proposed also for main",
      reward_rules={"training":{"main_xp_pct":10,"card_xp_pct":16,"gear_chance_bp":800},
       "dungeon_repeat":{"main_xp_pct":25,"card_xp_pct":40,"gear_chance_bp":2500},
       "dungeon_first_clear_extra":{"main_xp_pct":20,"card_xp_pct":20,"guaranteed_gear":True},
       "conditional_grade_weights_bp":DROP,"main_xp_level_gap":[[0,5,100],[6,15,50],[16,149,0]],
       "cap_main_exp":150,"training_001_first_gear":"white armor",
       "first_clear_key":"account_id + encounter_id shared by solo/party",
       "party_rewards":"personal, no splitting, per-run receipt",
       "money_system":"Nguyên Bảo and Nguyên Bảo khóa recorded; currency design and shop deferred"},
      quests=TUTORIAL,encounters=list(ENCOUNTERS.values()))
if __name__=="__main__":
    (Path(__file__).with_name("content_v0.1.json")).write_text(json.dumps(catalog(),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
