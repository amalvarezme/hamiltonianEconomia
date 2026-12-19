import unittest
from origins import windows

class WindowsTest(unittest.TestCase):
    def test_disjoint_windows_gaps_and_breaks(self):
        ix=set(range(33))
        a,b=windows(ix,ix,set(),3,6)
        self.assertEqual((len(a),len(b)),(25,3))
        a,b=windows(set(range(8)),set(range(8)),set(),1,2)
        self.assertEqual((len(a),len(b)),(6,2))
        a,_=windows({0,1,2,4,5,6,7},{0,1,2,4,5,6,7},{5},1,2)
        self.assertEqual(a,[0,5])
