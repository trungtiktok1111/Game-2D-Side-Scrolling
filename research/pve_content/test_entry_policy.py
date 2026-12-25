import unittest
from datetime import datetime,timezone,timedelta
import content as c
import entry_policy as e
from content import core

NOW=datetime(2026,12,25,12,tzinfo=timezone.utc)
def p(uid):
    return c.Player(core.Account(uid,level=5),"tl_con",core.XP[4])
def run(uid,owners,dungeon="dungeon_005"):
    ps=[p(x) for x in owners]
    return c.start(uid,dungeon,"solo" if len(ps)==1 else "party",ps,owners[0],owners[0],{},owners,7)
def state(owners,tickets=3):
    return e.State(tuple(e.Wallet(x,100,tickets) for x in owners))
class EntryTests(unittest.TestCase):
    def test_same_dungeon_and_six_attempts(self):
        s=state(["A","B"])
        for i in range(6):
            owners=["A"] if i%2==0 else ["A","B"]
            confirms=[x for x in owners if e.available(s,x,"dungeon_005",NOW)[0]==0]
            r=run(str(i),owners)
            s,a=e.admit(s,r,confirms,NOW)
            self.assertEqual(dict(a.entries)["A"],"free" if i<3 else "ticket")
            self.assertEqual(e.admit(s,r,confirms,NOW),(s,a))
        self.assertEqual(e.available(s,"A","dungeon_005",NOW),(0,0,0))
        with self.assertRaises(core.RuleError):e.admit(s,run("7",["A"]),["A"],NOW)
        self.assertEqual(e.available(s,"A","dungeon_015",NOW),(3,3,0))
    def test_party_atomic_and_confirmation(self):
        s=state(["A","B"],tickets=0)
        for i in range(3):s,_=e.admit(s,run(str(i),["B"]),[],NOW)
        with self.assertRaises(core.RuleError):e.admit(s,run("party",["A","B"]),[],NOW)
        with self.assertRaises(core.RuleError):e.admit(s,run("party",["A","B"]),["B"],NOW)
        self.assertEqual(e.available(s,"A","dungeon_005",NOW),(3,3,0))
        with self.assertRaises(core.RuleError):e.admit(s,run("extra",["A"]),["A"],NOW)
    def test_purchase_and_day_boundary(self):
        s=state(["A"],tickets=0)
        s=e.purchase_tickets(s,"A","buy1",3,10)
        self.assertEqual(s.wallets[0].premium,70);self.assertEqual(s.wallets[0].tickets,3)
        self.assertEqual(e.purchase_tickets(s,"A","buy1",3,10),s)
        with self.assertRaises(core.RuleError):e.purchase_tickets(s,"A","buy1",2,10)
        with self.assertRaises(core.RuleError):e.purchase_tickets(s,"A","bad",3,100)
        boundary=datetime(2026,12,25,17,tzinfo=timezone.utc)
        before=boundary-timedelta(seconds=1)
        s,a=e.admit(s,run("old",["A"]),[],before)
        self.assertEqual(e.available(s,"A","dungeon_005",before),(2,3,3))
        self.assertEqual(e.available(s,"A","dungeon_005",boundary),(3,3,3))
        self.assertEqual(e.admit(s,a.run,[],boundary),(s,a))
    def test_failure_spends_entry_and_reward_requires_admission(self):
        ps=[p("A")]
        s=state(["A"])
        r=run("a",["A"])
        with self.assertRaises(core.RuleError):e.settle_admitted(s,r,ps,"win")
        s,_=e.admit(s,r,[],NOW)
        done,new=e.settle_admitted(s,r,ps,"loss")
        self.assertFalse(done.grants);self.assertEqual(new,tuple(ps))
        self.assertEqual(e.available(s,"A","dungeon_005",NOW),(2,3,3))
        r=run("b",["A"]);s,_=e.admit(s,r,[],NOW)
        done,new=e.settle_admitted(s,r,ps,"win")
        self.assertEqual(len(done.grants),1)
        self.assertEqual(e.settle_admitted(s,done,new,"win"),(done,new))
        self.assertEqual(e.available(s,"A","dungeon_005",NOW),(1,3,3))
if __name__=="__main__":unittest.main()
