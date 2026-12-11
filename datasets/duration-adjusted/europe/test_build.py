import unittest
from build import records


class EurostatTest(unittest.TestCase):
    def test_preserves_absence_flag_and_zero(self):
        d=dict(id=['geo','duration','time'],size=[1,1,3],dimension={
            'geo':{'category':{'index':{'RS':0}}},'duration':{'category':{'index':{'M12-17':0}}},
            'time':{'category':{'index':{'2020-Q1':0,'2020-Q2':1,'2020-Q3':2}}}},
            value={'0':0,'2':2.1},status={'0':'u','1':':'})
        rows=list(records(d,'lfsq_ugad'))
        self.assertEqual([x['value'] for x in rows],[0,'',2.1])
        self.assertEqual([x['country'] for x in rows],['SRB']*3)
        self.assertIn('missing',rows[1]['quality'])
        self.assertEqual(rows[0]['quality'],'u')
