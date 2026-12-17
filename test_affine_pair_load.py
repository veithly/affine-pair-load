from dataclasses import replace
from itertools import combinations
from random import Random
import unittest
from affine_pair_load import certify, hit_for_coloring, verify


class TestCertificate(unittest.TestCase):
    def test_independent_rows(self):
        self.assertIsNone(certify([1,3,5],[2,4,6],1))

    def test_tampering(self):
        c = certify(range(-20,20),range(-20,21),3)
        self.assertIsNotNone(c)
        self.assertTrue(verify(range(-20,20),range(-20,21),c))
        for kw in [dict(stride=3),dict(columns=2),dict(quota=-1),dict(red_needed=1),dict(blue_needed=100)]:
            self.assertFalse(verify(range(-20,20),range(-20,21),replace(c,**kw)))

    def test_exhaustive(self):
        for n in range(3,12):
            left=list(range(-2,n-2))+[4000]
            right=list(range(-2,n-2))+[5000]
            common=set(left)&set(right)
            for quota in range(1,4):
                c=certify(left,right,quota)
                if c is None:
                    continue
                for mask in range(1<<n):
                    red={i-2 for i in range(n) if (mask>>i)&1}
                    hit=hit_for_coloring(c,red)
                    self.assertEqual(len(set(hit.pairs)),quota)
                    for u,v in hit.pairs:
                        self.assertLess(u,v)
                        self.assertTrue({u,v} <= (red if hit.kind=="difference" else common-red))
                        self.assertEqual((v-u) if hit.kind=="difference" else (u+v),hit.label)

    def test_affine_randomized(self):
        rg=Random(42)
        for _ in range(300):
            base,step,quota=rg.randint(-999,999),rg.randint(1,100),rg.randint(1,4)
            x=[base+step*i for i in range(42)]
            c=certify(x,x,quota)
            self.assertTrue(verify(x,x,c))
            red={p for p in x if rg.randrange(2)}
            hit=hit_for_coloring(c,red)
            chosen=red if hit.kind=="difference" else set(x)-red
            labels=[v-u if hit.kind=="difference" else v+u for u,v in combinations(sorted(chosen),2)]
            self.assertGreaterEqual(labels.count(hit.label),quota)

    def test_invalid_quota(self):
        with self.assertRaises(ValueError):
            certify([],[],0)


if __name__ == '__main__':
    unittest.main()
