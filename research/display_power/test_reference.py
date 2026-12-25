import unittest
from types import SimpleNamespace
from reference import unit_power, team_power, TIER_LEVELS

def snap(p, e=(0,)*7, level=1, kind="external", owner="A", uid="main", gear=()):
    v=tuple(a+b for a,b in zip(p,e))
    inactive=2 if kind=="external" else 1
    return SimpleNamespace(owner=owner,id=uid,level=level,potential=p,equipment=e,
                           points=v,gear_ids=gear,structural_power=sum(v)-v[inactive])

class PowerTest(unittest.TestCase):
    def test_equal_investment_different_roles(self):
        for v in ((31,31,0,10,10,9,9),(60,1,0,20,10,4,5),(10,10,0,10,10,30,30)):
            self.assertEqual(unit_power(snap(v),"external").total,1000)
    def test_all_levels_preserve_budget_and_tiers(self):
        for level in range(1,151):
            b=100+10*(level-1)
            for kind in ("external","internal"):
                p=(b-1,1,0,0,0,0,0) if kind=="external" else (b-1,0,1,0,0,0,0)
                r=unit_power(snap(p,level=level,kind=kind),kind)
                self.assertEqual(r.total,10*b)
                self.assertEqual(r.tier,sum(level>=l for l in TIER_LEVELS))
    def test_sources_and_inactive_attack(self):
        p=(30,30,5,10,10,10,5)
        r=unit_power(snap(p,(1,2,0,3,4,5,6)),"external")
        self.assertEqual((r.potential_power,r.equipment_power,r.total),(950,210,1160))
        self.assertEqual(r.inactive_attack_points,5)
        self.assertEqual(sum((r.vitality,r.attack,r.external_defense,r.internal_defense,r.evasion,r.accuracy)),r.total)
    def test_increment(self):
        for kind in ("external","internal"):
            p=(20,20,20,10,10,10,10)
            v=unit_power(snap(p,kind=kind),kind).total
            for i in range(7):
                e=tuple(1 if j==i else 0 for j in range(7))
                n=unit_power(snap(p,e,kind=kind),kind).total
                self.assertEqual(n-v,0 if i==(2 if kind=="external" else 1) else 10)
    def test_team(self):
        p=(40,20,0,10,10,10,10)
        team=[(snap(p,owner=str(i),gear=(str(i),)),"external") for i in range(5)]
        self.assertEqual(team_power(team),5000)
        for size in (0,6):
            with self.assertRaises(ValueError): team_power(team[:0] if not size else team+[(snap(p,owner="6"),"external")])
        with self.assertRaises(ValueError): team_power([team[0],team[0]])
        with self.assertRaises(ValueError): team_power([team[0],(snap(p,owner="B",gear=("0",)),"external")])
    def test_invalid_snapshot(self):
        s=snap((20,20,0,10,10,10,10))
        s.points=(0,)*7
        with self.assertRaises(ValueError): unit_power(s,"external")
        s=snap((20,20,0,10,10,10,10)); s.structural_power=999
        with self.assertRaises(ValueError): unit_power(s,"external")
        with self.assertRaises(ValueError): unit_power(s,"other")
        with self.assertRaises(ValueError): unit_power(snap((1,0,0,0,0,0,0),level=151),"external")
        with self.assertRaises(ValueError): unit_power(snap((1,-1,0,0,0,0,0)),"external")
    def test_unspent_not_scored(self):
        self.assertEqual(unit_power(snap((1,0,0,0,0,0,0)),"external").total,10)

if __name__=="__main__":
    unittest.main()
