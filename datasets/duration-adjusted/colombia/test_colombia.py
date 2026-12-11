import csv
import unittest
from pathlib import Path

from geih import aggregate, band

class Tests(unittest.TestCase):
    def test_two_clocks_and_eligible_universe(self):
        def row(key,w,s,last,prior="2",age="40",status="1"):
            return dict(person_key=key,period="2024-05",weight=str(w),age=age,
                        unemployed=status,P7250=s,P7320=last,P7310=prior)
        rows=[row("a",5,"60","19"),row("b",2,"52","","1"),row("c",1,"","30"),
              row("d",6,"80","80",age="14"),row("e",6,"80","80",status="0")]
        result=aggregate(rows)
        lookup={(r["clock"],r["population"],r["bin"]):float(r["value"]) for r in result}
        self.assertEqual(lookup["search_weeks","worked_before","gt52w"],5)
        self.assertEqual(lookup["min_search_since_job_weeks","worked_before","13_to_25w"],5)
        self.assertEqual(lookup["min_search_since_job_weeks","worked_before","unknown"],1)
        self.assertEqual(lookup["search_weeks","first_search","eq52w"],2)
        self.assertEqual(lookup["min_search_since_job_weeks","first_search","not_applicable"],2)
        self.assertEqual(sum(v for (clock,*_),v in lookup.items() if clock=="search_weeks"),8)
        self.assertEqual(band(51),"26_to_51w")
        self.assertEqual({r["clock"]:sum(float(v["value"]) for v in result if v["clock"]==r["clock"] and v["paired_support"]) for r in result},{"search_weeks":5,"min_search_since_job_weeks":5})

    def test_duplicate_person_in_period_rejected(self):
        r=dict(person_key="x",period="2024-01",age="25",weight="2",unemployed="1",
               P7250="52",P7310="2",P7320="30")
        with self.assertRaises(ValueError):aggregate([r,r])

    def test_annual_table_transcription(self):
        with Path(__file__).with_name("observations.csv").open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),50)
        self.assertEqual(len(set((r['period'],r['bin']) for r in rows)),50)
        self.assertEqual({r['frequency'] for r in rows},{'A'})
        self.assertEqual({r['unit'] for r in rows},{'thousand_persons'})
        self.assertEqual([r['value'] for r in rows if r['period']=='2021' and r['bin']=='ge_1y'],['569.3'])
