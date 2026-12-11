import unittest
from adjust import mexico_counts, bounds, per_counts


class AdjustmentTests(unittest.TestCase):
    def test_first_release_uses_current_not_prior_year_and_rejects_bad_total(self):
        sample = """Duración de la desocupación     88 000     100 000       12 000
    Hasta 1 mes                     66 000      70 000        4 000
    Más de 1 mes hasta 3 meses       2 000       4 000        2 000
    Más de 3 meses hasta 6 meses     2 000       4 000        2 000
    Más de 6 meses hasta 1 año       2 000       4 000        2 000
    Más de 1 año                     8 000       9 000        1 000
    No especificado                  8 000       9 000        1 000"""
        a=mexico_counts(sample)
        self.assertEqual((a['total'],a['gt12m'],a['unknown']),(100000,9000,9000))
        self.assertEqual(bounds(a),(9.,18.))
        with self.assertRaises(ValueError):
            mexico_counts(sample.replace('100 000','200 000'))

    def test_peru_week_clock_unknowns_and_universe(self):
        rows=[dict(status='U',duration=s,weight='2',resident='1') for s in ('1','52','53','999','')]
        rows += [dict(status='O',duration='99',weight='8',resident='1')]
        self.assertEqual(per_counts(rows, 'U')['ge10w_reported'],4)
        self.assertEqual(per_counts(rows, 'U')['unknown'],4)
        self.assertEqual(per_counts(rows, 'U')['total'],10)

class ChileTests(unittest.TestCase):
    def test_clock_thresholds_unknown_month_and_eligibility(self):
        from chile import summarize
        rows=[dict(cae_especifico="8",fact_cal="2,5",ano_encuesta="2025",mes_encuesta="5",
                   e6_ano=y,e6_mes=m) for y,m in [("2024","5"),("2024","4"),("2024","88"),("8888","88")]]
        rows.append(dict(rows[0],cae_especifico="1"))
        raw,imputed,imputed_weight=summarize(rows)
        self.assertEqual(raw["total"],10)
        self.assertEqual((raw["exactly12m"],raw["gt12m"],raw["unknown"]),(2.5,2.5,5))
        self.assertEqual((imputed["6_11m"],imputed["unknown"],imputed_weight),(2.5,2.5,2.5))

class PublishedOutputTests(unittest.TestCase):
    def test_observed_coverage_and_denominators(self):
        import csv, json, collections, math
        from pathlib import Path
        root=Path(__file__).resolve().parent
        for country,periods,clocks in [('mexico',33,1),('chile',8,2),('peru',4,1)]:
            with (root/country/'observed.csv').open() as f:
                rows=list(csv.DictReader(f))
            grouped=collections.defaultdict(dict)
            for r in rows:
                g=grouped[r['period'],r['clock']]
                self.assertNotIn(r['bin'],g)
                g[r['bin']]=float(r['value']);self.assertGreaterEqual(g[r['bin']],0)
            self.assertEqual(len(grouped),periods*clocks)
            self.assertEqual(len(json.loads((root/country/'sources.json').read_text())),periods)
            for bins in grouped.values():
                self.assertTrue(math.isclose(bins['total'],sum(v for k,v in bins.items() if k!='total'),abs_tol=.00001))
            if country=='chile':
                g=grouped['2025-Q2','search_months_june_if_prior_year']
                self.assertEqual(round(g['gt12m']+g['exactly12m']),171284)
            if country=='mexico':
                g=grouped['2025-05','ENOE_reported_unemployment_duration']
                self.assertEqual((g['total'],g['gt12m'],g['unknown']),(1693406,29764,71029))
            if country=='peru':
                self.assertFalse(any('52w' in r['bin'] for r in rows))
