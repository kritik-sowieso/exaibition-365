import unittest
from reproduce import read,usable

class Checks(unittest.TestCase):
    def test_illustrative_cases(self):
        self.assertTrue(usable(3, True, False))
        for vals in [(2,True,False),(4,False,False),(3,True,True)]:
            self.assertFalse(usable(*vals))
        with self.assertRaises(ValueError):
            usable(3,None,False)
    def test_paper_tables(self):
        def sums(fname,fields,model=None):
            rows = [r for r in read(fname+".csv") if model is None or r["model"]==model]
            return [sum(int(r[f]) for r in rows) for f in fields.split()]
        self.assertEqual(sums("exp08-curator","C5 B0FS both"),[9,8,5])
        self.assertEqual(sums("exp08-format","n raw post"),[48,37,46])
        self.assertEqual(sums("exp09-counts","n complete"),[60,59])
        for model,values in zip(("B0","B0FS","B128","C5168","C5+16"),
                                ([12,8,3,0],[23,9,3,1],[27,11,0,3],[28,10,0,4],[18,6,3,1])):
            self.assertEqual(sums("exp09-counts","points support major usable",model),values)
