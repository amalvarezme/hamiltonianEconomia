import unittest
import numpy as np
import monthly


class Colombia(unittest.TestCase):
    def test_actual_calendar_guard_and_asof(self):
        z=monthly.series()
        self.assertEqual(len(z),19*12)
        self.assertTrue(z[2022*12][1])
        sets=monthly.splits(z)
        tr,v,test=sets
        self.assertEqual((len(v['keys']),len(test['keys'])),(36,24))
        self.assertTrue(max(tr['keys']) < min(v['keys']) < min(test['keys']))
        self.assertEqual(test['keys'],list(range(2024*12,2026*12)))
        for i,t in enumerate(test['keys']):
            self.assertAlmostEqual(test['seasonal'][i],z[t-12][0][2])
        # Perturb a held-out label and check the same forecast origin does not see it.
        t=2024*12
        z[t]=([62.,55.8,10.],False)
        changed=monthly.splits(z)[2]
        for key in ('x','b','raw','seasonal'):
            np.testing.assert_array_equal(changed[key][0],test[key][0])
        self.assertFalse(np.array_equal(changed['y'][0],test['y'][0]))

    def test_conditional_errors_use_the_annual_lag(self):
        z=np.zeros((40,3))
        z[:,0]=60
        z[:,1]=54
        z[:,2]=10
        np.testing.assert_allclose(monthly.regression([z]),[60,54,10],atol=1e-8)
        with self.assertRaises(ValueError):
            monthly.regression([z[:18]])

    def test_frozen_evidence(self):
        import csv
        from collections import defaultdict
        path=monthly.ROOT/'MonthlyResults'
        with (path/'forecasts.csv').open() as f:
            rows=list(csv.DictReader(f))
        with (path/'scores.csv').open() as f:
            scores={a['method']:a for a in csv.DictReader(f)}
        with (path/'attributions.csv').open() as f:
            attribution=list(csv.DictReader(f))
        actual=monthly.series()
        base={x['month']:float(x['u']) for x in rows if x['method']=='raw_anchor'}
        self.assertEqual(len(base),24)
        forecast={}
        errors=defaultdict(list)
        for row in rows:
            m=row['method']
            y,k=map(int,row['month'].split('-'))
            t=12*y+k-1
            u=float(row['u'])
            p,e=float(row['p']),float(row['e'])
            self.assertEqual(float(row['observed_u']),actual[t][0][2])
            if m not in ('free','soft','raw_anchor','seasonal'):
                self.assertAlmostEqual(e,p*(1-u/100))
            if m.startswith('guarded'):
                self.assertLessEqual(abs(u-base[row['month']]),.015000001)
            if m=='seasonal':
                self.assertEqual(u,actual[t-12][0][2])
            if m=='protected':
                self.assertEqual(u,base[row['month']])
            errors[m].append(abs(u-actual[t][0][2]))
            forecast[m,row['seed'],row['month']]=u
        self.assertEqual(len(rows),len(forecast))
        self.assertEqual(len(attribution),4*24*5)
        for row in attribution:
            value=base[row['month']]+sum(float(row[k]) for k in monthly.r.GROUPS)
            self.assertAlmostEqual(value,forecast['guarded_'+row['arm'],row['seed'],row['month']])
        for m,v in errors.items():
            self.assertAlmostEqual(float(scores[m]['mae_u']),np.mean(v))
