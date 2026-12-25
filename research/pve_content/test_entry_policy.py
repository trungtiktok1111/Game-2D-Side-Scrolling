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
    return e.State(tuple(e.Wallet(x,0,tickets) for x in owners))
def finish(s,r,outcome):
    return e.settle_admitted(s,r,[p(x[0]) for x in r.snapshots],outcome)
class EntryTests(unittest.TestCase):
    def test_same_dungeon_six_wins(self):
        s=state(["A","B"])
        for i in range(6):
            owners=["A"] if i%2==0 else ["A","B"]
            confirms=[x for x in owners if e.available(s,x,"dungeon_005",NOW)[0]==0]
            r=run(str(i),owners)
            prior=e.available(s,"A","dungeon_005",NOW)
            s,a=e.admit(s,r,confirms,NOW)
            self.assertEqual(e.available(s,"A","dungeon_005",NOW),prior)
            self.assertEqual(dict(a.entries)["A"],"free" if i<3 else "ticket")
            self.assertEqual(e.admit(s,r,confirms,NOW),(s,a))
            s,done,ps=finish(s,r,"win")
            self.assertEqual(e.settle_admitted(s,done,ps,"win"),(s,done,ps))
        self.assertEqual(e.available(s,"A","dungeon_005",NOW),(0,0,0))
        with self.assertRaises(core.RuleError):e.admit(s,run("7",["A"]),["A"],NOW)
        self.assertEqual(e.available(s,"A","dungeon_015",NOW),(3,3,0))
    def test_free_loss_and_paid_loss(self):
        s=state(["A"])
        for i in range(5):
            r=run("fail"+str(i),["A"])
            s,_=e.admit(s,r,[],NOW)
            s,done,ps=finish(s,r,"loss")
            self.assertEqual(e.available(s,"A","dungeon_005",NOW),(3,3,3))
            self.assertFalse(done.grants)
        for i in range(3):
            r=run("win"+str(i),["A"]);s,_=e.admit(s,r,[],NOW);s,_,_=finish(s,r,"win")
        for i,outcome in enumerate(("loss","timeout","abandon")):
            r=run("paidfail"+str(i),["A"]);s,_=e.admit(s,r,["A"],NOW)
            s,done,ps=finish(s,r,outcome)
            self.assertEqual(e.available(s,"A","dungeon_005",NOW),(0,3,3))
            self.assertEqual(e.settle_admitted(s,done,ps,outcome),(s,done,ps))
        r=run("paidwin",["A"]);s,_=e.admit(s,r,["A"],NOW)
        s,done,ps=finish(s,r,"win")
        self.assertEqual(e.available(s,"A","dungeon_005",NOW),(0,2,2))
        with self.assertRaises(core.RuleError):e.settle_admitted(s,done,ps,"loss")
    def test_party_atomic_and_mixed_free_paid(self):
        s=state(["A","B"],tickets=1)
        for i in range(3):
            r=run(str(i),["B"]);s,_=e.admit(s,r,[],NOW);s,_,_=finish(s,r,"win")
        r=run("party",["A","B"])
        with self.assertRaises(core.RuleError):e.admit(s,r,[],NOW)
        self.assertEqual(e.available(s,"A","dungeon_005",NOW),(3,3,1))
        s,a=e.admit(s,r,["B"],NOW)
        self.assertEqual(dict(a.entries),{"A":"free","B":"ticket"})
        with self.assertRaises(core.RuleError):e.admit(s,run("concurrent",["A"]),[],NOW)
        s,_,_=finish(s,r,"loss")
        self.assertEqual(e.available(s,"A","dungeon_005",NOW),(3,3,1))
        self.assertEqual(e.available(s,"B","dungeon_005",NOW),(0,3,1))
        r=run("partywin",["A","B"]);s,_=e.admit(s,r,["B"],NOW);s,_,_=finish(s,r,"win")
        self.assertEqual(e.available(s,"A","dungeon_005",NOW),(2,3,1))
        self.assertEqual(e.available(s,"B","dungeon_005",NOW),(0,2,0))
        with self.assertRaises(core.RuleError):e.admit(s,run("no_ticket",["A","B"]),["B"],NOW)
    def test_reset_and_replay_no_admission(self):
        s=state(["A"])
        boundary=datetime(2026,12,25,17,tzinfo=timezone.utc)
        before=boundary-timedelta(seconds=1)
        r=run("old",["A"])
        with self.assertRaises(core.RuleError):finish(s,r,"win")
        s,a=e.admit(s,r,[],before)
        self.assertEqual(e.admit(s,r,[],boundary),(s,a))
        with self.assertRaises(core.RuleError):e.admit(s,run("new",["A"]),[],boundary)
        s,done,ps=finish(s,r,"win")
        self.assertEqual(e.available(s,"A","dungeon_005",before),(2,3,3))
        self.assertEqual(e.available(s,"A","dungeon_005",boundary),(3,3,3))
        self.assertEqual(e.settle_admitted(s,r,ps,"win"),(s,done,ps))
if __name__=="__main__":unittest.main()
