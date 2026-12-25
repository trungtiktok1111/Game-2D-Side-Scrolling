import unittest
import model as m
import core
import gear_state as gs
class GearState(unittest.TestCase):
    def test_transition(self):
        d=m.read_combat();f=m.main('A','tl_con',30,(100,0,0,0,0,0,0))
        c=m.CARDS['hk_tl_con'];a=core.Account('A',30,cards=(core.Card(c['id'],c['grade'],c['grade'],core.Profile(core.XP[29],2)),))
        h=m.card(a,c['id']);ledger=gs.Ledger('A')
        def op(l,id,act,*args):return gs.apply(l,'A',l.version,id,act,*args,fighters=(f,h),data=d)
        g1=m.Gear('g1','A','weapon',30,3,0,'tl_con')
        g2=m.Gear('g2','A','weapon',30,7,0,'tl_con')
        ledger=op(ledger,'grant1','grant',g1);ledger=op(ledger,'grant2','grant',g2)
        ledger=op(ledger,'equip1','equip','g1','main')
        with self.assertRaises(core.RuleError):op(ledger,'dup','equip','g1',h.id)
        ledger=op(ledger,'equip2','equip','g2','main')
        self.assertEqual(gs.loadout(ledger),{('A','main'):(g2,)})
        ledger=op(ledger,'equip3','equip','g1',h.id)
        with self.assertRaises(core.RuleError):op(ledger,'fail','enhance','g1')
        ledger=op(ledger,'reward','reward_stones',10000)
        balance=ledger.stones
        for i in range(10):ledger=op(ledger,f'up{i}','enhance','g1')
        self.assertEqual(ledger.stones,balance-8*sum(range(1,11)))
        self.assertEqual(ledger.inventory[0].reinforce,10)
        self.assertEqual(ledger,gs.apply(ledger,'A',0,'up9','enhance','g1'))
        with self.assertRaises(core.RuleError):op(ledger,'up11','enhance','g1')
        with self.assertRaises(core.RuleError):gs.apply(ledger,'B',ledger.version,'x','enhance','g1')
        with self.assertRaises(core.RuleError):gs.apply(ledger,'A',0,'x','enhance','g1')
        team=m.team([a],'A','A',{'A':(h.id,)},'solo',{'A':f},gs.loadout(ledger),d)
        self.assertEqual(len(team),2)
        self.assertNotEqual(team[0].gear_ids,team[1].gear_ids)
        ledger=op(ledger,'remove','unequip','g1')
        self.assertEqual(gs.loadout(ledger),{('A','main'):(g2,)})
if __name__=='__main__':unittest.main()
