import unittest

import australia
from matrices import assemble


class Australia(unittest.TestCase):
    def test_current_weights_and_orientation(self):
        data=assemble(australia.records())
        self.assertEqual((len(data),data[0]['period'],data[-1]['period']),(422,'1991-02','2026-03'))
        self.assertTrue(all(r['eligible'] for r in data))
        self.assertAlmostEqual(data[-1]['UE'],39.598062965+74.429022972)
        self.assertAlmostEqual(data[-1]['EU'],29.818716177+43.240976684)
        self.assertAlmostEqual(data[-1]['EE'],7282.657466672+366.0616254+390.597912445+2931.420064821)

    def test_overlap(self):
        recent,old=australia.tables()
        dates=set(recent)&set(old)
        self.assertEqual(len(dates),46)
        for t in dates:
            self.assertLess(max(abs(x-y) for x,y in zip(recent[t][1],old[t][1])),1e-6)
