import unittest
from dataclasses import replace
import model as m
import core

class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=m.read_combat()
    def test_catalog(self):
        m.verify_catalog(self.d)
        count=0
        for c in m.CARDS.values():
            prev=None
            for g in range(8):
                for l in range(1,151):
                    s=m.fixture_card(c['id'],g,l,self.d)
                    self.assertEqual(sum(s.potential),core.card_budget(g,l))
                    self.assertGreater(s.potential[0],0)
                    self.assertEqual(s.structural_power,sum(s.potential))
                    if l>1:self.assertTrue(all(x>=y for x,y in zip(s.potential,prev)))
                    if l in core.MILESTONES:self.assertEqual(s.potential,core.allocation(core.card_budget(g,l),tuple(c['weights'])))
                    prev=s.potential;count+=1
        self.assertEqual(count,12000)
    def test_gear_budget(self):
        count=0
        for l in range(1,151):
            for g in range(8):
                for u in range(11):
                    total=0
                    for slot in m.SLOTS:
                        gear=m.Gear(slot,'A',slot,l,g,u,'tl_con' if slot=='weapon' else '')
                        b=m.gear_budget(gear)
                        self.assertGreaterEqual(b,0)
                        if u:self.assertGreaterEqual(b,m.gear_budget(replace(gear,reinforce=u-1)))
                        if g:self.assertGreaterEqual(b,m.gear_budget(replace(gear,grade=g-1)))
                        if l>1:self.assertGreaterEqual(b,m.gear_budget(replace(gear,level=l-1)))
                        total+=b;count+=1
                    self.assertLessEqual(total,core.main_budget(l)*288//1000)
        self.assertEqual(count,79200)
    def test_resolution(self):
        for b in self.d['basic_map']:
            for l in core.MILESTONES:
                a=m.fixture_main(b,l,self.d,owner='A')
                q=m.fixture_main(b,l,self.d,m.full_gear('A',b,l),owner='A')
                self.assertEqual(a.potential,q.potential)
                self.assertEqual(q.points,tuple(x+y for x,y in zip(q.potential,q.equipment)))
                self.assertEqual(a.structural_power,core.main_budget(l))
                self.assertGreaterEqual(q.structural_power,a.structural_power)
                self.assertEqual(sum(q.equipment),sum(m.gear_budget(g) for g in m.full_gear('A',b,l)))
    def test_variants(self):
        count=0
        for b in self.d['basic_map']:
            typ=self.d['basic_map'][b]['damage_type']
            for l in core.MILESTONES:
                for slot,sp in m.SLOTS.items():
                    for style in ('standard',*sp['variants']):
                        g=m.Gear(slot,'A',slot,l,7,10,b if slot=='weapon' else '',style)
                        a=m.gear_points(g,b,typ,'A',l)
                        self.assertEqual(sum(a),m.gear_budget(g))
                        self.assertEqual(a[2 if typ=='external' else 1],0)
                        count+=1
        self.assertEqual(count,1080)
        g=m.Gear('x','A','weapon',1,0,0,'tl_con','invalid')
        with self.assertRaises(core.RuleError):m.gear_budget(g)
    def test_ownership(self):
        f=m.main('A','tl_con',30,(100,0,0,0,0,0,0))
        g=m.full_gear('A','tl_con',30)[0]
        for bad in [(replace(g,owner='B'),),(replace(g,level=31),),(replace(g,weapon_branch='vd_kiem'),),(g,g),(replace(g,slot='invalid'),),(replace(g,reinforce=11),)]:
            with self.assertRaises(core.RuleError):m.resolve(replace(f,gear=bad),self.d)
        with self.assertRaises(core.RuleError):m.resolve(replace(f,potential=(391,0,0,0,0,0,0)),self.d)
        with self.assertRaises(core.RuleError):m.resolve(replace(f,potential=(0,100,0,0,0,0,0)),self.d)
        c=m.CARDS['hk_tl_con'];a=core.Account('A',30,cards=(core.Card(c['id'],c['grade'],c['grade'],core.Profile(core.XP[29],2)),))
        u=m.card(a,c['id'])
        self.assertEqual(u.level,30)
        with self.assertRaises(core.RuleError):m.card(a,'unknown')
        with self.assertRaises(core.RuleError):m.resolve(replace(u,potential=(100,0,0,0,0,0,0)),self.d)
        roster=m.team([a],'A','A',{'A':(c['id'],)},'solo',{'A':f},{('A','main'):(g,)},self.d)
        self.assertEqual(len(roster),2)
        self.assertEqual(m.team_power(roster),sum(x.structural_power for x in roster))
        with self.assertRaises(core.RuleError):m.team([a],'A','A',{'A':(c['id'],)},'solo',{'A':f},{('A','main'):(g,),('A',c['id']):(g,)},self.d)
        with self.assertRaises(core.RuleError):m.team([a],'A','A',{},'solo',{'A':f},{('A','absent'):(g,)},self.d)
    def test_adapter_control_and_mirror(self):
        for b in self.d['basic_map']:
            a=m.fixture_main(b,1,self.d)
            c=m.fixture_main('nm_chuong',1,self.d,owner='B')
            ref=m.sim.Battle(self.d,[(a.branch,a.level,a.points)],[(c.branch,c.level,c.points)],seed=19).run()
            got=m.battle(self.d,[a],[c],19)
            self.assertEqual(ref,got)
            r=m.battle(self.d,[a],[c],19,True)
            self.assertEqual(got,r)
    def test_healing_rule(self):
        for c in m.CARDS.values():
            a=m.fixture_card(c['id'],7,60,self.d)
            b=m.fixture_main('tl_quyen',60,self.d,owner='B')
            r=m.battle(self.d,[a],[b],23)
            for u in r['units']:
                if u['branch']!='nm_chuong':self.assertEqual(u.get('heal',0),0)

if __name__=='__main__':unittest.main(verbosity=2)
