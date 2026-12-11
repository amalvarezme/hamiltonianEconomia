import unittest
from integrate import normalize


class PanelTests(unittest.TestCase):
    def test_provenance_zero_and_missing_survive(self):
        r=dict(country='COL',period='2020',frequency='A',clock='duration',bin='long',
               unit='thousand_persons',value='0',quality='reported',source='src')
        out=normalize(r,'colombia/observations.csv')
        self.assertEqual((out['value'],out['unit'],out['source_table']),('0','persons','colombia/observations.csv'))
        out=normalize(dict(r,value='',quality='missing:u'),'europe/observed/observations.csv')
        self.assertEqual(out['value'],'')
        self.assertEqual(out['quality'],'missing:u')
