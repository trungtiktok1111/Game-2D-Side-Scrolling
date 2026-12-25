import unittest
from dataclasses import replace
import content as c
from content import core

def player(uid,l=1,branch="tl_con",cards=()):
    return c.Player(core.Account(uid,level=l,cards=cards),branch,core.XP[l-1])

class ReferenceTests(unittest.TestCase):
    def test_all_encounters(self):
        self.assertEqual(len(c.ENCOUNTERS),166)
        for e in c.ENCOUNTERS.values():
            self.assertEqual(e['level'],e['min_level'])
            self.assertTrue(1<=len(e['waves'])<=3)
            for w in e['waves']:
                self.assertTrue(1<=len(w)<=5)
                for uid,l in w:
                    n=c.ENEMIES[uid];self.assertTrue(n['level_min']<=l<=n['level_max'])
            self.assertEqual(e['waves'][-1][0][0].endswith('_boss'),e['kind']=='dungeon')
    def test_drop_tables(self):
        self.assertEqual(len(c.DROP),6)
        for table in c.DROP:
            self.assertEqual(sum(table),10000)
            self.assertTrue(all(a>b for a,b in zip([v for v in table if v>0],[v for v in table if v>0][1:])))
            self.assertTrue(all(a>=b>=0 for a,b in zip(table,table[1:])))
    def test_xp_curve(self):
        self.assertEqual(c.level_from_xp(0),1)
        for level in range(1,151):
            self.assertEqual(c.level_from_xp(core.XP[level-1]),level)
            self.assertGreater(c.xp_cost(level),0)
        self.assertEqual(c.level_from_xp(core.XP[-1]),150)
    def test_party_reward_and_replay(self):
        players=[player(str(i),5) for i in range(5)]
        run=c.start('r1','dungeon_005','party',players,'0','0',{},[str(i) for i in range(5)],1234)
        self.assertEqual(len(run.slots),5)
        done,p=c.settle(run,players,'win')
        self.assertEqual(len(done.grants),5)
        self.assertEqual(len({g.receipt for g in done.grants}),5)
        self.assertEqual(len({g.equipment[0] for g in done.grants}),5)
        for old,new,g in zip(players,p,done.grants):
            self.assertEqual(new.account.xp-old.account.xp,g.card_xp)
            self.assertIn('dungeon_005',new.clears)
            self.assertTrue(g.first_clear and g.equipment)
        self.assertEqual(c.settle(done,p,'win'),(done,p))
        with self.assertRaises(core.RuleError):c.settle(done,p,'loss')
        solo=c.start('r2','dungeon_005','solo',[p[0]],'0','0',{},['0'],555)
        again,p2=c.settle(solo,[p[0]],'win')
        self.assertFalse(again.grants[0].first_clear)
        self.assertLess(again.grants[0].card_xp,done.grants[0].card_xp)
    def test_invalid_start_and_loss(self):
        p=player('A')
        for bad in ('dungeon_005','missing'):
            with self.assertRaises(core.RuleError):c.start('x',bad,'solo',[p],'A','A',{},['A'],1)
        with self.assertRaises(core.RuleError):c.start('x','train_001','solo',[p],'A','A',{},[],1)
        with self.assertRaises(core.RuleError):c.start('x','train_001','solo',[p],'A','B',{},['A'],1)
        r=c.start('x','train_001','solo',[p],'A','A',{},['A'],1)
        for outcome in ('loss','timeout','abandon'):
            done,after=c.settle(r,[p],outcome)
            self.assertEqual(after,(p,));self.assertFalse(done.grants)
        changed=replace(p,account=replace(p.account,version=1))
        with self.assertRaises(core.RuleError):c.settle(r,[changed],'win')
    def test_training_reward_cap_and_quests(self):
        p=player('A')
        r=c.start('a','train_001','solo',[p],'A','A',{},['A'],2)
        done,after=c.settle(r,[p],'win')
        self.assertEqual(done.grants[0].equipment[1:4],(0,1,"armor"))
        self.assertEqual(after[0].main_xp,10)
        hi=player('B',150)
        r=c.start('b','train_150','solo',[hi],'B','B',{},['B'],2)
        done,after=c.settle(r,[hi],'win')
        self.assertEqual(done.grants[0].main_xp,0)
        self.assertGreater(done.grants[0].card_xp,0)
        self.assertEqual(after[0].account.level,150)
        self.assertEqual([c.xp_factor(l,1) for l in (1,7,17)],[100,50,0])
        ids=set()
        for q in c.TUTORIAL:
            self.assertTrue(q['requires'] is None or q['requires'] in ids)
            self.assertNotIn(q['id'],ids);ids.add(q['id'])
        for q in c.TUTORIAL:
            for cid in q['reward'].get('starter_choice',[]):self.assertIn(cid,c.CARDS)

if __name__=="__main__":unittest.main()
