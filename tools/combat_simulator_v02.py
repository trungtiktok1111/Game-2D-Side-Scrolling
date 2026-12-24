#!/usr/bin/env python3
"""Chibi headless research simulator v0.2. No equipment, cards, map obstacles or PvE bosses.
Event offsets in ms; movement and moving-line intersections sampled <= quantum ms.
All coefficients read from versioned project data. See balance report for limitations.
"""
from __future__ import annotations
import argparse, hashlib, heapq, json, math, random
from pathlib import Path
from dataclasses import dataclass, field
from collections import defaultdict, Counter
from itertools import combinations
from typing import Any

LEVELS=(1,30,60,90,120,150)
FILES={'master':'Combat_Stats_Master_v1.1.json','basic':'Chibi_Basic_Attacks_v0.2.json','active':'Chibi_Active_Attacks_v0.1.json','support':'Chibi_Support_Skills_v0.1.json','presets':'Chibi_Potential_Presets_v0.1.json','elements':'Chibi_Five_Elements_v0.1.json','ai':'Chibi_Combat_AI_v0.1.json'}
EPS=1e-8
def clamp(v,l,h):return min(h,max(l,v))
def rnd(x):return max(0,math.floor(x+0.5+1e-9))
def ms(x):return int(round(1000*x))
def tier(b,l):return next(t for t in reversed(b['tiers']) if t['min_level']<=l)
def dist(a,b):return abs(a.x-b.x)
def hpfrac(a):return a.hp/a.maxhp
def load_data(path):
    files={k:(Path(path)/v).read_bytes() for k,v in FILES.items()}
    d={k:json.loads(v) for k,v in files.items()}
    d['source_sha256']={FILES[k]:hashlib.sha256(v).hexdigest() for k,v in files.items()}
    for k,field in [('basic','attacks'),('active','branches'),('support','branches'),('presets','profiles')]:
        d[k+'_map']={b['id']:b for b in d[k][field]}
    ids=set(d['basic_map'])
    assert len(ids)==10 and all(set(d[k+'_map'])==ids for k in ('active','support','presets'))
    assert d['master']['chibi_profile']['parameters']['hp_per_vitality']==10
    assert d['ai']['configuration']['pvp_deadline_ms']==90000
    return d

@dataclass
class Unit:
    id:str; side:int; slot:int; branch:str; level:int; points:tuple; basic:dict; active:dict; st:dict; elem:str; x:float
    hp:int=0;maxhp:int=0; basic_work:float=0;wind:float=0;basic_cast:Any=None;basic_busy:bool=False;lock:int=0;cast:Any=None
    active_cd:int=0; support_cd:int=0; held:Any=None; blocked:int=0; walking:bool=False
    status:dict=field(default_factory=dict); resist:dict=field(default_factory=dict); passives:dict=field(default_factory=dict)
    pressure:dict=field(default_factory=dict); shield:Any=None; hot:Any=None; reserves:list=field(default_factory=list)
    poisons:dict=field(default_factory=dict); boostcd:dict=field(default_factory=dict); hits:dict=field(default_factory=dict)
    stat:Counter=field(default_factory=Counter)
    def __post_init__(self):
        assert len(self.points)==7 and all(isinstance(v,int) and v>=0 for v in self.points) and 0<self.points[0] and sum(self.points)<=100+6*(self.level-1)
        self.maxhp=self.hp=self.points[0]*10
        self.scale=(self.level+499)/500
        self.atk=self.points[1 if self.basic['damage_type']=='external' else 2]
        self.events=tier(self.active,self.level)['events']
        self.cluster=max((e.get('hop_radius_u',e.get('radius_u',0)) for e in self.events if e['mode'] in ('area','new_ring','chain','fan')),default=0)
    @property
    def alive(self):return self.hp>0
    def pp(self,k):return self.st.get(k,0)*self.scale

@dataclass
class Cast:
    id:int; s:Unit; p:Unit; origin:float;pivot:float;rear:Any;rear_x:Any;direction:int;kind:str;poisoned:bool=False
    cancelled:bool=False; prior:bool=False; poisoned_ids:set=field(default_factory=set);hit_ids:set=field(default_factory=set);status_ids:set=field(default_factory=set)
    emitted:set=field(default_factory=set); returned:set=field(default_factory=set); done:set=field(default_factory=set)
    reserve_used:bool=False; recipients:list=field(default_factory=list);reserve_exp:int=0;reserve_atk:float=0

def preset(d,b,l):return tuple(d['presets_map'][b]['levels_1_to_150'][l-1])
def build(d,b,l,kind='preset'):
    p=list(preset(d,b,l)); B=100+6*(l-1); a=1 if d['basic_map'][b]['damage_type']=='external' else 2
    if kind=='preset':return tuple(p)
    if kind=='balanced':
        p=[0]*7;p[0]=round(.30*B);p[a]=round(.34*B);p[3]=p[4]=round(.10*B);p[5]=round(.06*B);p[6]=B-sum(p);return tuple(p)
    if kind=='attack':
        p=[0]*7;p[0]=max(1,B//5);p[a]=B-p[0];return tuple(p)
    if kind in ('evade','accuracy','external_def','internal_def','hp'):
        p=[0]*7;p[0]=1;p[{'evade':5,'accuracy':6,'external_def':3,'internal_def':4,'hp':0}[kind]]+=B-1;return tuple(p)
    raise ValueError(kind)
def direct_raw(attack,coef,scale,element,defense,pierce=0,amp=0,reduction=0):
    after=max(0,attack*coef*scale/100*element-max(0,defense-pierce))
    return after,rnd(after*max(0,1+(amp-reduction)/100))
class Battle:
    def __init__(self,d,left,right,seed=1,quantum=50,elemental=True,trace=False,mirror=False,deadline=90000):
        assert 1<=len(left)<=5 and 1<=len(right)<=5 and 0<quantum<=50
        self.d=d;self.t=0;self.q=quantum;self.deadline=deadline; self.elemental=elemental;self.seed=seed;self.rng=random.Random(seed); self.trace=trace;self.log=[]
        self.u=[];self.queue=[];self.seq=0;self.castno=0;self.lines=[];self.reserves=[];self.cover=Counter();self.result=None;self.recent=[]
        for group,roster in enumerate((left,right)):
            side=1-group if mirror else group
            for slot,(b,l,points) in enumerate(roster):
                x=(-5-slot*1.25) if side==0 else (5+slot*1.25)
                self.u.append(Unit(f'{group}:{slot}',side,slot,b,l,tuple(points),d['basic_map'][b],d['active_map'][b],tier(d['support_map'][b],l),d['basic_map'][b]['element'],x))
        self.rng.shuffle(self.u)
        self.rank={a.id:i for i,a in enumerate(self.u)}
    def record(self,kind,**kw):
        self.cover[kind]+=1
        if self.trace:self.log.append({'t_ms':self.t,'kind':kind,**kw})
    def enemies(self,a):return [b for b in self.u if b.alive and a.side!=b.side]
    def allies(self,a,r=5):return [b for b in self.u if b.alive and a.side==b.side and dist(a,b)<=r+EPS]
    def nearest(self,a,ls):return min(ls,key=lambda b:(round(dist(a,b),9),b.id),default=None)
    def push(self,t,phase,s,fn,*args):
        self.seq+=1;heapq.heappush(self.queue,(int(t),phase,self.rank[s.id],self.seq,fn,args))
    def newcast(self,s,p,kind):
        self.castno+=1;direction=1 if s.side==0 else -1
        rear=min((b for b in self.enemies(s) if direction*(b.x-p.x)>EPS and dist(s,b)<=s.active['range_u']+EPS),key=lambda b:(dist(p,b),b.id),default=None)
        return Cast(self.castno,s,p,s.x,p.x,rear,rear.x if rear else None,direction,kind, s.id in p.poisons)
    def m_elem(self,a,b):
        if not self.elemental:return 1
        e=self.d['elements']
        if e['overcomes'].get(a.elem)==b.elem:return 1+e['base_favorable_bonus_pp']/100
        if e['overcomes'].get(b.elem)==a.elem:return 1-e['base_unfavorable_penalty_pp']/100
        return 1
    def sinh(self,a):
        if not self.elemental or not a.alive:return 0
        return self.d['elements']['sinh_bonus_pp'] if any(b is not a and b.alive and b.side==a.side and self.d['elements']['generates'].get(b.elem)==a.elem for b in self.u) else 0
    def buff(self,a,k):return a.passives.get(k,0)>self.t
    def state(self,a,k):return any(kk==k and end>self.t for (kk,_),(end,_) in a.status.items())
    def slow(self,a,k):return sum(v for (kk,_),(end,v) in a.status.items() if kk==k and end>self.t)
    def busy(self,a):return a.basic_busy or a.lock>self.t
    def controlled(self,a):return any(self.state(a,k) for k in ('stun','stagger'))
    def atk_rate(self,a):
        p=0
        if a.branch=='cb_bong':
            p=min(35,a.pp('base_speed_pp')+(a.pp('flow_speed_pp') if self.buff(a,'flow') else 0)+(a.pp('recover_speed_pp') if self.buff(a,'recover') else 0))
        return max(0,1+(p-self.slow(a,'normal_attack_slow_pct'))/100)
    def cur_atk(self,a):
        return a.atk*(1+a.passives.get('safe_buff',0)/100) if a.branch=='cb_chuong' else a.atk
    def defense(self,a,b):return b.points[3 if a.basic['damage_type']=='external' else 4]
    def cancel(self,a,kind):
        if kind in ('death','stun','stagger'):
            if a.basic_cast:a.basic_cast.cancelled=True
            a.basic_cast=None;a.basic_busy=False;a.wind=0
            if a.cast:a.cast.cancelled=True
            a.lock=self.t;a.cast=None
            if a.branch=='cb_bong':a.passives['chain_normals']=[]
        elif kind=='silence':
            if a.cast:a.cast.cancelled=True
            a.lock=self.t;a.cast=None
    def kill(self,a):
        self.cancel(a,'death');a.walking=False;a.shield=None;a.hot=None;a.poisons.clear()
        self.record('death',unit=a.id)
    def heal(self,s,b,value):
        if not b.alive:return 0
        v=min(b.maxhp-b.hp,rnd(value));b.hp+=v;s.stat['heal']+=v
        if v:self.record('heal',s=s.id,b=b.id,hp=v)
        return v
    def after_hp(self,b,before):
        if not b.alive:return
        cross=before>.30*b.maxhp and b.hp<=.30*b.maxhp
        if b.branch in ('tl_quyen','vd_kiem'):
            key='low_reduce_pp' if b.branch=='tl_quyen' else 'low_evasion_pp'
            dur='low_duration_s' if b.branch=='tl_quyen' else 'low_s';cd='low_cooldown_s' if b.branch=='tl_quyen' else 'low_cd_s'
            p=b.passives
            if b.hp>.30*b.maxhp:p['low_arm']=True
            if (cross or (b.hp<=.30*b.maxhp and not p.get('low_used'))) and b.st.get(key,0) and p.get('low_arm',True) and self.t>=p.get('low_cd',0):
                p['low']=self.t+ms(b.st[dur]);p['low_cd']=self.t+ms(b.st[cd]);p['low_used']=True;p['low_arm']=False
        if cross:
            options=[c for c in self.reserves if c.s.alive and not c.reserve_used and c.reserve_exp>self.t and b.id in c.recipients and c.s.branch=='nm_chuong']
            if options:
                val=lambda c:(b.maxhp*c.s.pp('reserve_hp_pct')+c.reserve_atk*c.s.pp('reserve_atk_pct'))/100*(1+self.sinh(c.s)/100)
                c=min(options,key=lambda c:(-val(c),c.s.id,c.id));c.reserve_used=True;self.heal(c.s,b,val(c));self.record('heal_reserve')
    def damage(self,s,b,dmg,kind):
        if not b.alive:return 0
        before=b.hp; absorbed=0; old=None
        if b.shield:
            old=b.shield;absorbed=min(old['hp'],dmg);old['hp']-=absorbed;dmg-=absorbed
            if not old['hp']:b.shield=None
        loss=min(b.hp,dmg);b.hp-=loss;s.stat['damage']+=loss;s.stat[kind+'_damage']+=loss;b.stat['taken']+=loss;b.stat['absorbed']+=absorbed
        if loss or absorbed:self.record('damage',s=s.id,b=b.id,hp_loss=loss,absorbed=absorbed,damage_kind=kind)
        if b.hp==0:self.kill(b)
        else:
            if old and not old['hp'] and old['main'] and old['cast'].s.st.get('reserve_fraction_pct',0) and not old['cast'].reserve_used:
                c=old['cast'];c.reserve_used=True;v=rnd(old['initial']*c.s.st['reserve_fraction_pct']/100)
                if v:b.shield={'hp':v,'initial':v,'end':self.t+ms(c.s.st['reserve_duration_s']),'cast':c,'main':False};self.record('shield_reserve')
            if loss:self.after_hp(b,before)
        return loss
    def reduction(self,s,b,after,kind,c):
        r=0;p=b.passives;heavy=after>=b.maxhp*.15
        if b.branch=='tl_quyen':
            r=b.pp('base_reduce_pp')
            if self.buff(b,'guard'):
                r+=b.pp('guard_reduce_pp')
                if heavy and self.t>=p.get('heavy_cd',0) and b.st['heavy_reduce_pp']:
                    r+=b.pp('heavy_reduce_pp');p['heavy_cd']=self.t+ms(b.st['heavy_cooldown_s']);self.record('heavy_guard')
                if len({k for k,v in b.pressure.items() if self.t-v<=2000}|{s.id})>=2:r+=b.pp('crowd_reduce_pp')
                if self.buff(b,'low'):r+=b.pp('low_reduce_pp')
            if hpfrac(b)<=.30 and heavy and b.st['once_per_battle'] and not p.get('extreme_used'):
                p['extreme_used']=True;p['extreme']=self.t+ms(b.st['extreme_duration_s'])
            if self.buff(b,'extreme'):r+=b.pp('extreme_reduce_pp')
            r=min(60,r)
        elif b.branch=='vd_khi' and kind=='active':
            r=b.pp('base_skill_reduce_pp')
            if self.buff(b,'flow'):
                r+=b.pp('flow_reduce_pp')
                if heavy and self.t>=p.get('heavy_cd',0) and b.st['heavy_reduce_pp']:
                    r+=b.pp('heavy_reduce_pp');p['heavy_cd']=self.t+ms(b.st['heavy_cd_s'])
                if sum(self.t-x<=2000 for x in b.hits.get(c.id,[]))>=2:r+=b.pp('multi_reduce_pp')
            if hpfrac(b)<=.30 and heavy and b.st['once_per_battle'] and not p.get('extreme_used'):
                p['extreme_used']=True;p['extreme']=self.t+ms(b.st['extreme_s'])
            if self.buff(b,'extreme'):r+=b.pp('extreme_reduce_pp')
            r=min(55,r)
        elif b.branch=='nd_dao' and b.id in s.poisons:r=b.pp('infected_direct_reduce_pp')
        return r
    def strike(self,c,b,e,coef,attack):
        if not b.alive:return
        s=c.s;kind=c.kind;main=b is c.p
        if kind=='active' and e.get('requires_prior_hit') and not c.prior:return
        s.stat['attempts']+=1;accuracy=100+s.points[6]-(self.slow(s,'normal_accuracy_down_pp') if kind=='basic' else 0)
        ev=b.points[5];vp=b.branch=='vd_kiem' and (kind=='basic' or b.st['skill_evade_enabled'])
        if vp:
            ev+=min(45,b.pp('base_evasion_pp')+(b.pp('flow_evasion_pp') if self.buff(b,'flow') else 0)+(b.pp('low_evasion_pp') if self.buff(b,'low') else 0))
        chance=clamp(accuracy-ev,0,100)
        hit=self.rng.random()*100<chance;natural_miss=not hit
        if main and e.get('poison_bonus_pct') and c.poisoned:coef*=1+e['poison_bonus_pct']/100
        defense=self.defense(s,b);pierce=min(attack*e.get('pierce_attack_pct',0)/100,defense*e.get('pierce_cap_def_pct',0)/100) if main else 0
        after=max(0,attack*coef*s.scale/100*self.m_elem(s,b)-max(0,defense-pierce))
        if vp and hit and b.st['guaranteed_evade_once'] and not b.passives.get('evade_used') and hpfrac(b)<=.30 and after>=.15*b.maxhp:
            hit=False;b.passives['evade_used']=True;self.record('guaranteed_evade')
        if not hit:
            s.stat['misses']+=1;b.stat['dodges']+=1
            if vp and natural_miss:b.passives['flow']=self.t+ms(b.st['flow_s'])
            self.record('miss',s=s.id,b=b.id,chance=chance);return
        s.stat['hits']+=1;c.hit_ids.add(b.id)
        if main:c.prior=True
        r=self.reduction(s,b,after,kind,c)
        dmg=rnd(after*max(0,1+(self.sinh(s)-r)/100));s.stat['pre_shield']+=dmg
        if dmg>0:b.pressure[s.id]=self.t
        if after>0 and b.branch=='tl_quyen':b.passives['guard']=self.t+ms(b.st['guard_duration_s'])
        if after>0 and b.branch=='vd_khi' and kind=='active':
            b.passives['flow']=self.t+ms(b.st['flow_s']);b.hits.setdefault(c.id,[]).append(self.t)
        self.damage(s,b,dmg,kind)
        if b.alive and main and e.get('status') and dmg>0 and b.id not in c.status_ids:
            c.status_ids.add(b.id);self.apply_status(s,b,e['status'])
        if b.alive and s.alive and s.branch in ('nd_dao','nd_chuong') and b.id not in c.poisoned_ids:
            c.poisoned_ids.add(b.id);self.apply_poison(c,b,attack)
        self.reactions()
    def apply_status(self,s,b,e):
        k=e['kind'];dur=e['duration_s'];p=b.passives
        chance=clamp(e['chance_pct']-self.resistance(b,k),0,100)
        if self.rng.random()*100>=chance:return
        if b.branch=='cb_bong':
            if k in ('stun','root','silence','stagger') and self.buff(b,'flow') and b.st['block_cc_once'] and not p.get('cc_used'):
                p['cc_used']=True;self.record('cc_block');return
            if k=='stun':dur*=1-min(70,b.pp('stun_duration_reduce_pct'))/100
            if 'slow' in k and self.buff(b,'flow'):dur*=1-min(70,b.pp('slow_duration_reduce_pct'))/100
        if dur<=0:return
        key=(k,s.id);end=self.t+ms(dur);b.status[key]=(max(end,b.status.get(key,(0,0))[0]),e['value'])
        self.record('status',unit=b.id,status=k)
        if k in ('stun','stagger','silence'):self.cancel(b,k)
    def resistance(self,b,k):
        return max((val for (kind,_),(end,val) in b.resist.items() if kind==k and end>self.t),default=0)
    def apply_poison(self,c,b,attack):
        s=c.s;st=s.st;old=b.poisons.get(s.id);N=st['duration_s'];cap=st['stack_cap']
        res=(b.pp('poison_resist_pp') if b.branch in ('nd_dao','nd_chuong') else 0)+self.resistance(b,'poison')
        factor=max(0,1+(self.sinh(s)-res)/100)
        if factor<=0:return
        if not old and sum(s.id in u.poisons for u in self.enemies(s))>=st['target_cap']:return
        total=attack*s.pp('per_tick_atk_pct')/100*N*self.m_elem(s,b)*factor
        if old:
            if st['refresh_existing']:
                for layer in old['layers']:layer['end']=max(layer['end'],self.t+N*1000)
            if st['boost_pct'] and (s.branch=='nd_chuong' or len(old['layers'])>=cap) and self.t>=b.boostcd.get(s.id,0):
                old['boost']=self.t+ms(st['boost_duration_s']);b.boostcd[s.id]=self.t+ms(st['boost_cd_s'])
                self.record('poison_boost')
        else:old={'s':s,'layers':[],'boost':0};b.poisons[s.id]=old
        if len(old['layers'])<cap:
            layer={'raw':total,'total':rnd(total),'strong':rnd(total*(1+st['boost_pct']/100)),'n':N,'phase':0,'next':self.t+1000,'end':self.t+N*1000}
            old['layers'].append(layer);self.record('poison_apply',s=s.id,b=b.id)
            self.push(layer['next'],0,s,self.poison_tick,b,s.id,old,layer)
    def poison_tick(self,b,sid,g,l):
        if not b.alive or b.poisons.get(sid) is not g or l not in g['layers'] or self.t>l['end']:return
        tot=l['strong'] if self.t<g['boost'] else l['total'];q,r=divmod(tot,l['n']);value=q+(r if l['phase']==l['n']-1 else 0)
        self.damage(g['s'],b,value,'dot');self.record('poison_tick')
        if b.alive and b.poisons.get(sid) is g:
            l['phase']=(l['phase']+1)%l['n'];l['next']=self.t+1000
            self.push(l['next'],0,g['s'],self.poison_tick,b,sid,g,l)
    def negative(self,b):
        rr=[(0 if k in ('stun','root','silence','stagger') else 2,-end,k,src,False) for (k,src),(end,_) in b.status.items() if end>self.t]
        rr += [(1,-max(l['end'] for l in g['layers']),'poison',src,True) for src,g in b.poisons.items() if g['layers']]
        return sorted(rr)
    def cleanse_one(self,s,b):
        rr=self.negative(b)
        if not rr:return False
        _,_,k,src,poison=rr[0]
        if poison:b.poisons.pop(src,None)
        else:b.status.pop((k,src),None)
        if s.st['same_kind_resist_pp']:b.resist[(k,s.id)]=(self.t+ms(s.st['resist_s']),s.pp('same_kind_resist_pp'))
        self.record('cleanse',s=s.id,b=b.id,status=k);return True
    def reactions(self):
        for s in self.u:
            if not s.alive or s.branch!='nm_kiem' or self.t<s.support_cd:continue
            ls=[b for b in self.allies(s) if self.negative(b)]
            ls.sort(key=lambda b:(self.negative(b)[0][0],hpfrac(b),b.id))
            cap=s.st['target_cap']
            if s.st['tier']<=4:
                ids={b.id for b in [b for b in ls if b is s]+[b for b in ls if b is not s][:cap-1]};ls=[b for b in ls if b.id in ids]
            else:ls=ls[:cap]
            if ls:
                s.support_cd=self.t+12000
                for b in ls:self.cleanse_one(s,b)
                if s.st['extra_remove']:
                    more=[b for b in ls if self.negative(b)]
                    if more:self.cleanse_one(s,min(more,key=lambda b:(hpfrac(b),b.id)))
    def hot_tick(self,b,h,i):
        if not b.alive or b.hot is not h:return
        q,r=divmod(h['total'],h['n']);self.heal(h['s'],b,q+(r if i==h['n'] else 0))
        if i<h['n']:self.push(self.t+1000,0,h['s'],self.hot_tick,b,h,i+1)
        else:b.hot=None
    def shieldheal(self,c):
        s=c.s;st=s.st;attack=self.cur_atk(s);amp=1+self.sinh(s)/100
        for b in c.targets:
            if not b.alive or dist(s,b)>5+EPS:continue
            v=(b.maxhp*s.pp('target_hp_pct')+attack*s.pp('caster_atk_pct'))/100*amp
            if s.branch=='tl_con':
                h=rnd(v)
                if h and (not b.shield or h>=b.shield['hp']):
                    b.shield={'hp':h,'initial':h,'end':self.t+ms(st['duration_s']),'cast':c,'main':True};s.stat['shield_created']+=h;self.record('shield',s=s.id,b=b.id,hp=h)
            elif b.hp<b.maxhp:
                if self.heal(s,b,v)>0:c.recipients.append(b.id)
                if b is c.targets[0] and not getattr(c,'hot_done',False):
                    c.hot_done=True
                    if st['hot_ticks']:
                        total=rnd((b.maxhp*s.pp('hot_hp_pct')+attack*s.pp('hot_atk_pct'))/100*amp);h={'total':total,'n':st['hot_ticks'],'s':s}
                        if not b.hot or total/b.hot['n']>=b.hot['total']/b.hot['n']:
                            b.hot=h;self.push(self.t+1000,0,s,self.hot_tick,b,h,1)
        if s.branch=='nm_chuong' and st['reserve_once']:
            c.reserve_exp=self.t+ms(st['reserve_s']);c.reserve_atk=attack;self.reserves.append(c)
    def support_release(self,c):
        if c.cancelled or not c.s.alive:return
        self.push(self.t,3,c.s,self.shieldheal,c)
    def support_start(self,s):
        if s.branch not in ('tl_con','nm_chuong') or self.t<s.support_cd:return False
        ls=self.allies(s);pressure=lambda b:max(b.pressure.values(),default=-1000000)
        if s.branch=='tl_con':
            if not any(self.t-pressure(b)<=2000 for b in ls):return False
            ls.sort(key=lambda b:(b is not s,self.t-pressure(b)>2000,-pressure(b) if self.t-pressure(b)<=2000 else 0,hpfrac(b),b.id))
        else:
            if not any(hpfrac(b)<=.8 for b in ls):return False
            ls=sorted([b for b in ls if b.hp<b.maxhp],key=lambda b:(hpfrac(b),self.t-pressure(b)>2000,b.id))
        c=self.newcast(s,s,'support');c.targets=ls[:s.st['target_cap']];s.cast=c;s.lock=self.t+1200;s.support_cd=self.t+12000
        self.push(s.lock,2,s,self.support_release,c);self.record('support_cast',s=s.id)
        return True
    def eligible(self,c,melee=False):
        s=c.s;origin=s.x if melee else c.origin
        return [b for b in self.enemies(s) if abs(b.x-origin)<=s.active['range_u']+EPS]
    def finish_event(self,c,e):
        if e['id'] in c.done:return
        c.done.add(e['id'])
        for nxt in c.s.events:
            if nxt.get('after')=='prev_arrival' and nxt['id']==e['id']+1:
                self.push(self.t+ms(nxt['time_s']),2,c.s,self.emit,c,nxt,True)
            if nxt.get('after')=='all_returns' and len(c.returned)==3 and nxt['id'] not in c.emitted:
                c.emitted.add(nxt['id']);self.push(self.t+ms(nxt['time_s']),2,c.s,self.emit,c,nxt,True)
    def emit(self,c,e,dependent=False):
        s=c.s;p=c.p;melee=s.active['range_type']=='melee';mode=e['mode']
        if not dependent:
            if not s.alive or c.cancelled or not p.alive or dist(s,p)>s.active['range_u']+EPS:return
            if e.get('requires_prior_hit') and not c.prior:return
        c.emitted.add(e['id']);attack=self.cur_atk(s)
        self.record('emit_'+mode,s=s.id,cast=c.id,event=e['id'])
        if mode in ('line_out','first_on_line','line_return'):
            travel=s.active['range_u']; direction=c.direction*(-1 if mode=='line_return' else 1);origin=c.origin if mode!='line_return' else c.origin+c.direction*travel
            end=self.t+math.ceil(travel/12*1000)
            line={'c':c,'e':e,'attack':attack,'start':self.t,'end':end,'origin':origin,'direction':direction,'hit':set(),'done':False}
            self.lines.append(line);self.push(end,4,s,self.finish_line,line)
        elif mode in ('chain','fan'):
            self.push(self.t,3,s,self.chain_step,c,e,attack,[],c.pivot,0)
        else:
            if dependent:
                target_pos=c.rear_x if mode=='rear' and c.rear else c.pivot
                travel=abs(target_pos-c.pivot) if mode=='rear' and c.rear else 0
            elif melee:travel=0
            else:travel=abs((p.x if mode=='main' else c.pivot)-s.x)
            self.push(self.t+math.ceil(travel/12*1000-1e-9),3,s,self.impact,c,e,attack,dependent)
    def impact(self,c,e,attack,dependent):
        s=c.s;p=c.p;mode=e['mode'];melee=s.active['range_type']=='melee';eligible=self.eligible(c,melee);ls=[]
        if e.get('requires_prior_hit') and not c.prior:self.finish_event(c,e);return
        if mode=='main':
            if p.alive and (not melee or p in eligible):ls=[(p,e['coef'])]
        elif mode=='rear':
            if c.rear is None:
                if p.alive:ls=[(p,e['fallback_coef'])]
            else:
                # Rear projectile locks the selected ID, no replacement.
                if c.rear.alive:ls=[(c.rear,e['coef'])]
        elif mode=='between':
            if c.rear is None:
                if p.alive:ls=[(p,e['fallback_coef'])]
            else:
                lo,hi=sorted((c.pivot,c.rear_x))
                candidates=[b for b in eligible if b not in (p,c.rear) and lo-EPS<=b.x<=hi+EPS]
                ls=[(b,e['coef']) for b in sorted(candidates,key=lambda b:(abs(b.x-c.pivot),b.id))[:e.get('cap',1)]]
        elif mode in ('area','new_ring'):
            center=c.origin if e.get('center')=='cast_origin' else ((c.pivot+c.rear_x)/2 if e.get('center')=='midpoint_if_rear_else_main' and c.rear_x is not None else (p.x if melee else c.pivot))
            if mode=='new_ring':
                candidates=[b for b in eligible if b.id not in c.hit_ids and ((e['inner_radius_u']<abs(b.x-center)<=e['radius_u']+EPS) or (e.get('extend_forward') and c.direction*(b.x-center)>e['inner_radius_u']))]
            else:candidates=[b for b in eligible if abs(b.x-center)<=e['radius_u']+EPS]
            candidates.sort(key=lambda b:(b is not p,round(abs(b.x-center),9),b.id))
            for b in candidates[:e.get('cap',1)]:
                full=(abs(b.x-center)<=e['core_radius_u']+EPS if 'core_radius_u'in e else b is p)
                ls.append((b,e['coef'] if full else e.get('side_coef',e['coef'])))
        else:raise AssertionError(mode)
        for b,co in ls:self.strike(c,b,e,co,attack)
        self.finish_event(c,e)
    def chain_step(self,c,e,attack,used,pos,count):
        s=c.s;p=c.p
        if count>=e.get('cap',1):self.finish_event(c,e);return
        origin=pos if e['mode']=='chain' else c.pivot
        es=[b for b in self.eligible(c) if b is not p and b.id not in used and abs(b.x-origin)<=e['hop_radius_u']+EPS]
        es.sort(key=lambda b:(bool(e.get('prefer_rear')) and c.direction*(b.x-c.pivot)<=0,round(abs(b.x-origin),9),b.id))
        if not es:
            coef=min(e['fallback_cap'],(e.get('cap',1)-count)*e['fallback_per_missing'])
            if p.alive:self.strike(c,p,e,coef,attack)
            self.record('chain_fallback');self.finish_event(c,e);return
        b=es[0];pos=b.x
        self.push(self.t+math.ceil(abs(b.x-origin)/12*1000),3,s,self.chain_arrive,c,e,attack,used+[b.id],pos,count,b)
    def chain_arrive(self,c,e,attack,used,pos,count,b):
        if b.alive:self.strike(c,b,e,e['coef'],attack)
        self.push(self.t+(180 if count+1<e.get('cap',1) else 0),3,c.s,self.chain_step,c,e,attack,used,pos,count+1)
    def finish_line(self,line):
        if line['done']:return
        line['done']=True;c=line['c'];e=line['e']
        if e['mode']=='line_out':
            out=[x for x in c.s.events if x['mode']=='line_out'];index=out.index(e)
            for nxt in c.s.events:
                if nxt['mode']=='line_return' and nxt['paired_out']==index:self.push(self.t,2,c.s,self.emit,c,nxt,True)
        if e['mode']=='line_return':c.returned.add(e['id'])
        self.finish_event(c,e)
    def line_contact(self,line,b):
        if line['done'] or not b.alive:return
        c=line['c'];e=line['e'];co=e['coef'] if b is c.p or e['mode']=='first_on_line' else e.get('side_coef',e['coef'])
        self.strike(c,b,e,co,line['attack'])
        if e['mode']=='first_on_line':self.finish_line(line)
    def line_step(self,oldpos,oldtime,newtime):
        for line in self.lines:
            if line['done'] or line['start']>=newtime:continue
            c=line['c'];e=line['e'];lo=max(oldtime,line['start']);hi=min(newtime,line['end'])
            if hi<lo:continue
            direction=line['direction'];at=lambda t:line['origin']+direction*min(c.s.active['range_u'],(t-line['start'])*.012)
            x0,x1=at(lo),at(hi);hits=[]
            for b in self.enemies(c.s):
                if b.id in line['hit']:continue
                y0=oldpos[b.id];y1=b.x
                # Crossing of linear relative positions over the step. Record contact at end of step.
                v0=direction*(y0-x0);v1=direction*(y1-x1)
                if v0>=-EPS and v1<=EPS:
                    ratio=clamp(v0/max(EPS,v0-v1),0,1)
                    hits.append((ratio,b.id,b))
            cap=e.get('cap',1)
            for _,_,b in sorted(hits)[:max(0,cap-len(line['hit']))]:
                line['hit'].add(b.id);self.push(newtime,3,c.s,self.line_contact,line,b)
        self.lines=[l for l in self.lines if not l['done']]
    def basic_release(self,c):
        s=c.s;p=c.p
        if c.cancelled or not s.alive or not p.alive or dist(s,p)>s.basic['range_u']+EPS:return
        attack=self.cur_atk(s);speed=s.basic['projectile_speed_u_per_s']
        self.push(self.t+(math.ceil(dist(s,p)/speed*1000) if speed else 0),3,s,self.basic_impact,c,attack)
    def basic_impact(self,c,attack):
        s,p=c.s,c.p
        if not p.alive or (s.basic['range_type']=='melee' and dist(s,p)>s.basic['range_u']+EPS):return
        self.strike(c,p,{},100,attack)
        if s.alive and s.branch=='cb_bong':
            h=s.passives.get('chain_normals',[]);h=[x for x in h if self.t-x<=4500]+[self.t];s.passives['chain_normals']=h
            if len(h)>=3 or self.buff(s,'flow'):
                s.passives['flow']=self.t+ms(s.st['flow_s'])
    def active_start(self,s,p):
        c=self.newcast(s,p,'active');s.cast=c;s.lock=self.t+1200;s.active_cd=self.t+12000
        for e in s.events:
            if not e.get('after') and e['mode']!='line_return':self.push(self.t+ms(e['time_s']),2,s,self.emit,c,e)
        self.record('active_cast',s=s.id,cast=c.id)
    def basic_start(self,s,p):
        c=self.newcast(s,p,'basic');s.basic_cast=c;s.basic_work=ms(s.basic['base_interval_s']);s.wind=ms(s.basic['windup_s']);s.basic_busy=True;s.stat['basic_casts']+=1
        self.record('basic_cast',s=s.id,cast=c.id)
    def safe_update(self,a):
        p=a.passives;st=a.st;near=self.nearest(a,self.enemies(a));safe=p.get('safe',False)
        new=bool(near) and (True if dist(a,near)>2 else False if dist(a,near)<=1.75 else safe)
        if new and not safe:
            p['safe_since']=self.t
            if p.get('grace',0)>self.t and st['reacquire_s']:p['reacq']=self.t+ms(st['reacquire_s'])
            else:p['safe_buff']=0;p['grace']=0;p['reacq']=0
        if safe and not new:
            g=st['grace_s'];full=p.get('full',False)
            if full and st['full_grace_once_s'] and not p.get('full_used'):
                p['full_used']=True;g=st['full_grace_once_s']
            p['grace']=self.t+ms(g);p['reacq']=0;p['full']=False
        p['safe']=new
        if new:
            if p.get('reacq',0)>self.t and p.get('grace',0)>self.t:return
            if p.get('reacq',0) and self.t>=p['reacq']:p['reacq']=0;p['grace']=0;p['safe_since']=self.t
            elapsed=self.t-p.get('safe_since',self.t);full=bool(st['full_inner_extra_pct'] and elapsed>=ms(st['full_accumulate_s']))
            p['full']=full;p['safe_buff']=min(30,a.pp('base_inner_buff_pct')+(a.pp('full_inner_extra_pct') if full else 0)) if elapsed>=ms(st['safe_accumulate_s']) else 0
        elif self.t>=p.get('grace',0):p['safe_buff']=0
    def expire(self):
        for a in self.u:
            if not a.alive:continue
            was=any(k in ('stun','stagger','root','silence') for (k,_),_ in a.status.items())
            for key,(end,val) in list(a.status.items()):
                if end<=self.t:a.status.pop(key)
            if was and not any(k in ('stun','stagger','root','silence') for k,_ in a.status) and a.branch=='cb_bong' and a.st['recover_speed_pp'] and self.t>=a.passives.get('recover_cd',0):
                a.passives['flow']=self.t+ms(a.st['flow_s']);a.passives['recover']=self.t+ms(a.st['recover_s']);a.passives['recover_cd']=self.t+ms(a.st['recover_cd_s'])
            if a.shield and a.shield['end']<=self.t:a.shield=None
            for sid,g in list(a.poisons.items()):
                g['layers'][:]=[l for l in g['layers'] if l['end']>self.t]
                if not g['layers']:a.poisons.pop(sid,None)
            if a.branch=='cb_chuong':self.safe_update(a)
            if a.hp>.30*a.maxhp:a.passives['low_arm']=True
    def decide(self):
        self.reactions()
        for a in self.u:
            a.walking=False
            if not a.alive or self.controlled(a) or self.busy(a):continue
            if a.cast and a.lock<=self.t:a.cast=None
            silence=self.state(a,'silence')
            if not silence and self.support_start(a):continue
            es=self.enemies(a)
            if not es:continue
            if not silence and self.t>=a.active_cd:
                ls=[b for b in es if dist(a,b)<=a.active['range_u']+EPS]
                if ls:
                    if a.branch=='nd_dao':ls=[b for b in ls if a.id in b.poisons] or ls
                    if a.cluster and a.active['range_type']=='ranged' and a.branch!='cb_bong':
                        p=min(ls,key=lambda b:(-sum(dist(b,z)<=a.cluster+EPS for z in ls),round(dist(a,b),9),b.id))
                    else:p=self.nearest(a,ls)
                    self.active_start(a,p);continue
            r=a.basic['range_u'];b=a.held
            if b is None or not b.alive or (a.blocked>=500 and dist(a,b)>r+EPS and any(dist(a,z)<=r+EPS for z in es)):
                b=self.nearest(a,es);a.held=b;a.blocked=0
            if dist(a,b)<=r+EPS:
                if a.basic_work<=EPS and self.atk_rate(a)>0:self.basic_start(a,b)
            elif not self.state(a,'root') and self.slow(a,'move_slow_pct')<100:a.walking=True
    def step(self,t2):
        dt=t2-self.t;old={a.id:a.x for a in self.u};rate={a.id:self.atk_rate(a) for a in self.u if a.alive}
        groups=[[a for a in self.u if a.alive and a.side==side] for side in (0,1)]
        advances={}
        for a in self.u:
            if not a.alive:continue
            if a.walking and a.held and a.held.alive:
                advances[a.id]=min(max(0,dist(a,a.held)-a.basic['range_u']),3*max(0,1-self.slow(a,'move_slow_pct')/100)*dt/1000)
            else:advances[a.id]=0
        if all(groups):
            l,r=groups;lf=max(a.x for a in l);rf=min(a.x for a in r)
            ld=max(a.x+advances[a.id] for a in l)-lf;rd=rf-min(a.x-advances[a.id] for a in r);space=max(0,rf-lf-1)
            cap=ld+rd>space+EPS;la=space*ld/(ld+rd) if cap else ld;ra=space*rd/(ld+rd) if cap else rd
            for a in l:a.x=min(a.x+advances[a.id],lf+la)
            for a in r:a.x=max(a.x-advances[a.id],rf-ra)
        for a in self.u:
            if not a.alive:continue
            if a.walking:
                a.blocked=a.blocked+dt if abs(a.x-old[a.id])<EPS else 0
            if a.branch=='cb_bong':
                if a.held and a.held.alive and dist(a,a.held)>a.basic['range_u']+EPS:
                    a.passives['out_time']=a.passives.get('out_time',0)+dt
                    if a.passives['out_time']>1500:a.passives['chain_normals']=[]
                else:a.passives['out_time']=0
            w=dt*rate[a.id];a.basic_work=max(0,a.basic_work-w)
            if a.basic_cast and a.wind>EPS:
                a.wind-=w
                if a.wind<=EPS:self.push(t2,2,a,self.basic_release,a.basic_cast);a.wind=0
            if a.basic_busy and a.basic_work<=EPS:a.basic_busy=False;a.basic_cast=None
        self.line_step(old,self.t,t2);self.t=t2
    def next_time(self):
        tt=min(self.deadline,self.t+self.q)
        if self.queue:tt=min(tt,self.queue[0][0])
        for a in self.u:
            if not a.alive:continue
            for x in (a.lock,a.active_cd,a.support_cd):
                if x>self.t:tt=min(tt,x)
            rate=self.atk_rate(a)
            if rate>0:
                for w in (a.wind,a.basic_work):
                    if w>EPS:tt=min(tt,self.t+max(1,math.ceil(w/rate-EPS)))
            for end,v in a.status.values():
                if end>self.t:tt=min(tt,end)
            if a.shield and a.shield['end']>self.t:tt=min(tt,a.shield['end'])
            for key in ('flow','recover','guard','low','extreme','grace','reacq'):
                x=a.passives.get(key,0)
                if x>self.t:tt=min(tt,x)
            for g in a.poisons.values():
                for l in g['layers']:
                    if l['end']>self.t:tt=min(tt,l['end'])
            if a.branch=='cb_chuong' and a.passives.get('safe'):
                for field in ('safe_accumulate_s','full_accumulate_s'):
                    x=a.passives.get('safe_since',self.t)+ms(a.st[field])
                    if x>self.t:tt=min(tt,x)
        return tt
    def run(self):
        while True:
            # Due DOT/HoT before expiry, then all root releases before queued impacts.
            while self.queue and self.queue[0][0]<=self.t and self.queue[0][1]==0:
                _,_,_,_,f,args=heapq.heappop(self.queue);f(*args)
            self.expire()
            while self.queue and self.queue[0][0]<=self.t:
                _,_,_,_,f,args=heapq.heappop(self.queue);f(*args)
            living=[any(a.alive and a.side==side for a in self.u) for side in (0,1)]
            if not all(living) or self.t>=self.deadline:
                if living[0] and not living[1]:side=0
                elif living[1] and not living[0]:side=1
                else:side=None
                winner=next((int(a.id.split(':')[0]) for a in self.u if a.side==side),None)
                outcome='timeout' if all(living) else 'double_ko' if not any(living) else 'elimination'
                break
            self.decide()
            nt=self.next_time();assert nt>self.t,(self.t,nt)
            self.step(nt)
            assert all(0<=a.hp<=a.maxhp for a in self.u)
        return {'winner':winner,'reason':outcome,'ms':self.t,'seed':self.seed,'units':[{'id':a.id,'branch':a.branch,'hp':a.hp,'maxhp':a.maxhp,'points':a.points,**dict(a.stat)} for a in sorted(self.u,key=lambda a:a.id)],'coverage':dict(self.cover),**({'events':self.log} if self.trace else {})}
