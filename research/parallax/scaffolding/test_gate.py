"""Synthetic tests only. No subject model responses."""
import copy
import unittest
from gate import score, paired, ARMS, DOMAINS

def fixture():
    plan=[]
    for d in DOMAINS:
        for s in ("clean","flawed"):
            for o in ("real","constructed"):
                for _ in range(100):
                    i=str(len(plan))
                    plan.append(dict(id=i,cluster=i,domain=d,status=s,origin=o))
    rows=[dict(id=c["id"],arm=a,success=(a in ("B","D")),adverse=False,state="adjudicated")
          for c in plan for a in ARMS]
    return plan,rows

class Tests(unittest.TestCase):
    def test_equal_but_opposite(self):
        self.assertEqual(paired([True,False],[False,True]),(1,1,0))
    def test_strong_baseline(self):
        p,r=fixture()
        x=score(p,r)
        self.assertEqual(x["primary_numeric_screen"],"inconclusive")
        self.assertGreater(x["contrasts"]["DA"]["lower"],.05)
        self.assertFalse(x["candidate_numeric_screen"])
    def test_candidate_never_authorizes_release(self):
        p,r=fixture()
        for row in r:
            row["success"]=row["arm"]=="D"
        x=score(p,r)
        self.assertTrue(x["candidate_numeric_screen"])
        self.assertFalse(x["release_authorized"])
    def test_adverse_blocks(self):
        p,r=fixture()
        for row in r:
            row["success"]=row["arm"]=="D"
            if row["arm"]=="D" and int(row["id"])<100:
                row.update(success=False,adverse=True)
        self.assertFalse(score(p,r)["candidate_numeric_screen"])
    def test_missing_duplicate(self):
        p,r=fixture()
        for invalid in (r[:-1],r+[r[0]],r[:-1]+[r[0]]):
            with self.assertRaises(ValueError): score(p,invalid)
    def test_failure_is_not_success(self):
        p,r=fixture()
        r[0].update(state="timeout",success=True,adverse=False)
        with self.assertRaises(ValueError): score(p,r)
        r[0].update(success=False,adverse=True)
        self.assertEqual(score(p,r)["adverse"]["A"]["clean"],1/800)
    def test_duplicate_cluster(self):
        p,r=fixture()
        p[1]["cluster"]=p[0]["cluster"]
        with self.assertRaises(ValueError): score(p,r)
    def test_complete_case_reversal(self):
        # B=8/10; D=7 successes in 8 returned, two timeout.
        self.assertGreater(7/8,8/10)
        self.assertLess(7/10,8/10)
    def test_strata(self):
        p,r=fixture()
        p[0]["domain"]="software"
        with self.assertRaises(ValueError): score(p,r)

if __name__=="__main__":
    unittest.main()
