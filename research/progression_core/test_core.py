import unittest
from dataclasses import replace
from itertools import product
from core import *

class TestCore(unittest.TestCase):
    def test_main(self):
        for level in range(1,151):
            self.assertEqual(main_budget(level),100+10*(level-1))
        self.assertEqual(main_budget(150),1590)

    def test_grades(self):
        for g in range(8):
            for l in range(1,151):
                b=card_budget(g,l)
                if l>1: self.assertGreater(b,card_budget(g,l-1))
                if g>0: self.assertGreater(b,card_budget(g-1,l))
        self.assertEqual(card_budget(7,150),1446)
        self.assertEqual(card_budget(4,150),909)
        self.assertEqual(card_budget(6,150),1232)

    def test_allocation_prefix(self):
        for weights in [(30,32,0,10,10,6,12),(30,0,32,10,10,6,12),(70,0,0,15,15,0,0),(1,0,0,0,0,49,50)]:
            prev=allocation(0,weights)
            # All distinct card budgets, increasing
            for b in sorted({card_budget(g,l) for g in range(8) for l in range(1,151)}):
                a=allocation(b,weights)
                self.assertEqual(sum(a),b)
                self.assertTrue(all(x>=y for x,y in zip(a,prev)))
                if weights[0]==1 and b<51: continue
                self.assertGreater(a[0],0)
                prev=a

    def test_xp(self):
        self.assertEqual(XP[-1],2418568)
        for l,t in product(range(1,151),range(1,7)):
            p=Profile(XP[l-1],t)
            self.assertEqual(effective(p,150),min(l,CAP[t-1]))
            self.assertEqual(effective(p,1),1)
            self.assertEqual(skill_tier(p,150),bisect_right(MILESTONES,min(l,CAP[t-1])))
            if l>1:
                self.assertEqual(effective(Profile(XP[l-1]-1,t),150),min(l-1,CAP[t-1]))

    def test_transactions(self):
        a=Account("A",150,XP[-1]+10,325,2540)
        def op(a,key,action,*args): return apply(a,"A",a.version,key,action,*args)
        a=op(a,"r1","recruit","gold",4)
        a=op(a,"r2","recruit","red",6)
        a=op(a,"t1","train","gold",XP[-1]+10)
        self.assertEqual(a.xp,10)
        self.assertEqual(effective(a.cards[0].profile,150),29)
        for t in range(2,7):
            a=op(a,"b"+str(t),"break","gold")
            self.assertEqual(a.cards[0].profile.tier,t)
        self.assertEqual(a.pills,0)
        self.assertEqual(effective(a.cards[0].profile,150),150)
        before=a
        a=op(a,"i1","inherit","gold","red")
        self.assertEqual(a.cards[1].profile,before.cards[0].profile)
        self.assertEqual(a.cards[0].profile,before.cards[1].profile)
        self.assertEqual([c.grade for c in a.cards],[4,6])
        self.assertEqual(a,apply(a,"A",0,"i1","inherit","gold","red"))
        with self.assertRaises(RuleError): apply(a,"A",a.version,"i1","inherit","red","gold")
        a=op(a,"i2","inherit","gold","red")
        self.assertEqual(a.cards,before.cards)
        a=op(a,"p1","promote","red")
        self.assertEqual(a.cards[1].grade,7)
        a=op(a,"r3","recruit","red",6)
        self.assertEqual(a.seals,2540-1280+64)
        with self.assertRaises(RuleError): op(a,"p2","promote","red")
        with self.assertRaises(RuleError): op(a,"b7","break","gold")
        with self.assertRaises(RuleError): op(a,"t2","train","gold",1)
        with self.assertRaises(RuleError): apply(a,"B",a.version,"x","reward",1,0,0)
        with self.assertRaises(RuleError): apply(a,"A",0,"x","reward",1,0,0)
        a=op(a,"reward1","reward",10,1,2)
        self.assertEqual(a,op(a,"reward1","reward",10,1,2))
        locked=replace(a,cards=(replace(a.cards[0],busy=True),a.cards[1]))
        with self.assertRaises(RuleError): op(locked,"i3","inherit","gold","red")

    def test_break_gates(self):
        a=Account("A",29,0,10,0,(Card("x",0,0,Profile(XP[29],1)),))
        with self.assertRaises(RuleError): apply(a,"A",0,"b","break","x")
        a=replace(a,level=30,pills=9)
        with self.assertRaises(RuleError): apply(a,"A",0,"b","break","x")
        a=replace(a,pills=10,cards=(replace(a.cards[0],profile=Profile(XP[29]-1,1)),))
        with self.assertRaises(RuleError): apply(a,"A",0,"b","break","x")
        a=replace(a,cards=(replace(a.cards[0],profile=Profile(XP[29],1)),))
        b=apply(a,"A",0,"b","break","x")
        self.assertEqual((b.pills,effective(b.cards[0].profile,b.level)),(0,30))

    def test_formation_counts(self):
        accounts=[Account(str(i),cards=tuple(Card(str(j),0,0) for j in range(4))) for i in range(5)]
        for n in range(1,6):
            limit=4 if n==1 else 2
            for counts in product(range(limit+1),repeat=n):
                extra={str(i):tuple(str(j) for j in range(c)) for i,c in enumerate(counts)}
                args=(accounts[:n],"0","0",extra,"solo" if n==1 else "party")
                if n+sum(counts)<=5:
                    s=formation(*args)
                    self.assertEqual(len(s),n+sum(counts))
                    self.assertEqual(sum(x[1]=="main" for x in s),n)
                else:
                    with self.assertRaises(RuleError): formation(*args)
        for extras in ({"0":("0","0")},{"0":("unknown",)},{"X":("0",)}):
            with self.assertRaises(RuleError): formation(accounts[:2],"0","0",extras,"party")
        with self.assertRaises(RuleError): formation(accounts[:2],"0","1",{},"party")
        with self.assertRaises(RuleError): formation(accounts[:2],"0","0",{"0":("0","1","2")},"party")
        with self.assertRaises(RuleError): formation(accounts[:1],"0","0",{},"party")

if __name__=="__main__":
    unittest.main(verbosity=2)
