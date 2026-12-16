import unittest
import numpy as np
import scores


class EvaluationTests(unittest.TestCase):
    def test_pairing_resamples_calendar_not_individual_countries(self):
        values = np.array([[.3,.5,.2,.4],[.2,.5,.3,.4]])
        result=scores.paired(values,values+0.1,2)
        for k in ('delta','lo','hi'):
            self.assertAlmostEqual(result[k],-.1)
        self.assertEqual(result['wins'],2)
        self.assertEqual(result['dates'],4)
        with self.assertRaises(ValueError):
            scores.paired(values,values[:1],2)

    def test_all_runs(self):
        tables=scores.build()
        summary=tables['summary']
        self.assertEqual(len(summary),6*22)
        counts={r['scope']:r['country_periods'] for r in summary}
        self.assertEqual(counts,{'Q_common':240,'Q_all':280,'M_all':97,'AUS':36,'USA':33,'URY':28})
        for row in tables['paired']:
            self.assertEqual(row['scope'] in ('Q_all','M_all'),False)
            self.assertLessEqual(row['lo'],row['hi'])
        self.assertEqual(sum(1 for r in tables['countries'] if r['method']=='ph_100'),30)

    def test_curve_count_and_checkpoints(self):
        from xml.etree import ElementTree
        svg=scores.curves()
        self.assertEqual(len(ElementTree.fromstring(svg).findall('.//{http://www.w3.org/2000/svg}polyline')),36)
        self.assertEqual(svg,(scores.RESULTS/'curves.svg').read_text())
