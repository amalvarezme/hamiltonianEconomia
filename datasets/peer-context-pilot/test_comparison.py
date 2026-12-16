import unittest
import numpy as np
import comparison


class ContrastTests(unittest.TestCase):
    def test_factorial_delta_and_missingness(self):
        arrays = {}
        for s in comparison.cm.FACTORS:
            arrays[s] = np.ones((19,8))* (5. - ('Q' in s) + 2*('I' in s) + 3*('E' in s))
        arrays['QI_masks'] = arrays['QI'] + 1
        arrays['QI_cpi_yoy'] = arrays['QI_masks'] - 0.2
        arrays['QIE_no_AUS_industry'] = arrays['QIE'] - 0.25
        stats = {r['contrast']:r for r in comparison.effects(arrays,1,['cpi_yoy'])}
        for name,delta in [('factor_Q',-1.),('factor_I',2.),('factor_E',3.),
                           ('values_vs_masks',2.),('masks_vs_QI',1.),('cpi_yoy',-0.2),
                           ('exclude_aus_industry',-.25)]:
            self.assertAlmostEqual(stats[name]['delta_mae_pp'],delta)
            self.assertEqual(stats[name]['wins'],19 if delta<0 else 0)

    def test_release_checks(self):
        data = comparison.build(comparison.cm.ROOT/'Results')
        self.assertEqual(len(data['scores']),2*2*4*14)
        self.assertEqual(len(data['countries']),2*2*4*14*19)
        for r in data['scores']:
            if r['arm'] in ('C1','C3'):
                self.assertEqual(r['incoherent_pct'],0)

    def test_joint_learning_curves(self):
        import xml.etree.ElementTree as ET
        text = comparison.joint_curves(comparison.cm.ROOT/'Results')
        self.assertEqual(len(ET.fromstring(text).findall('.//{http://www.w3.org/2000/svg}polyline')),24)
