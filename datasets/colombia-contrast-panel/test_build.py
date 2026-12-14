"""Checks for the Colombia contrast panel: native values only, breaks kept, codes mapped fail-closed."""
import csv
import hashlib
import json
import os
import tempfile
import unittest

import build as b
import sources as s

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")

ILO_HEADER = "ref_area,source,indicator,sex,classif1,classif2,time,obs_value,obs_status,note_classif,note_indicator,note_source\n"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def jsonstat(geo, times, sex, values, status):
    return {
        "id": ["freq", "unit", "sex", "age", "duration", "geo", "time"],
        "size": [1, 1, len(sex), 1, 2, len(geo), len(times)],
        "dimension": {
            "freq": {"category": {"index": {"Q": 0}}},
            "unit": {"category": {"index": {"THS_PER": 0}}},
            "sex": {"category": {"index": {k: i for i, k in enumerate(sex)}}},
            "age": {"category": {"index": {"Y15-74": 0}}},
            "duration": {"category": {"index": {"TOTAL": 0, "M_GE48": 1}}},
            "geo": {"category": {"index": {k: i for i, k in enumerate(geo)}}},
            "time": {"category": {"index": {k: i for i, k in enumerate(times)}}},
        },
        "value": values,
        "status": status,
    }


class Parsing(unittest.TestCase):
    def test_ilostat_rows_keep_native_values_periods_and_breaks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "x.csv")
            write(path, ILO_HEADER
                  + "COL,BA:358,UNE_DEAP_SEX_AGE_RT,SEX_F,AGE_YTHADULT_Y15-24,,2022M01,25.5,B,,,\n"
                  + "COL,BA:358,UNE_DEAP_SEX_AGE_RT,SEX_T,AGE_YTHADULT_YGE15,,2014Q3,9.1,,,,\n"
                  + "COL,BA:358,UNE_DEAP_SEX_AGE_RT,SEX_T,AGE_YTHADULT_YGE15,,2014Q4,,,,,\n")
            rows = b.load_ilostat(path, {"variable": "une_rate", "unit": "pct"})
        self.assertEqual(len(rows), 2)  # the empty value is not invented
        first, second = rows
        self.assertEqual((first["period"], first["freq"], first["sex"], first["age"]), ("2022-01", "M", "F", "15-24"))
        self.assertEqual(first["value"], 25.5)
        self.assertTrue(first["is_break"])
        self.assertEqual((second["period"], second["freq"], second["age"]), ("2014-Q3", "Q", "15+"))
        self.assertFalse(second["is_break"])
        self.assertEqual(first["raw_key"], "2")

    def test_ilostat_duration_and_education_codes_map_to_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "x.csv")
            write(path, ILO_HEADER
                  + "CHL,BA:460,UNE_TUNE_SEX_AGE_DUR_NB,SEX_T,AGE_YTHADULT_YGE15,DUR_DETAILS_MGE12LT24,2015M03,40,,,,\n"
                  + "CHL,BA:460,UNE_DEAP_SEX_AGE_EDU_RT,SEX_T,AGE_YTHADULT_YGE25,EDU_AGGREGATE_ADV,2015M03,7.2,,,,\n")
            dur, edu = b.load_ilostat(path, {"variable": "x", "unit": "x"})
        self.assertEqual((dur["duration"], dur["dur_lo_m"], dur["dur_hi_m"]), ("MGE12LT24", 12, 24))
        self.assertEqual((edu["education"], edu["isced"]), ("advanced", "5-8"))

    def test_unknown_code_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "x.csv")
            write(path, ILO_HEADER + "COL,BA:358,UNE_DEAP_SEX_AGE_RT,SEX_T,AGE_5YRBANDS_Y20-24,,2014M01,9,,,,\n")
            with self.assertRaises(ValueError):
                b.load_ilostat(path, {"variable": "une_rate", "unit": "pct"})

    def test_eurostat_jsonstat_flattening_and_break_flags(self):
        doc = jsonstat(["MK", "RS"], ["2021-Q1", "2021-Q2"], ["T"],
                       {"0": 100.0, "1": 101.0, "3": 55.0, "4": 20.0, "6": 7.0},
                       {"0": "b", "4": "b"})
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "x.json")
            write(path, json.dumps(doc))
            rows = b.load_eurostat(path, {"variable": "une_count", "unit": "thousands", "dataset": "lfsq_ugad"})
        got = {(r["country"], r["period"], r["duration"]): (r["value"], r["is_break"]) for r in rows}
        self.assertEqual(got[("MKD", "2021-Q1", "TOTAL")], (100.0, True))
        self.assertEqual(got[("MKD", "2021-Q2", "TOTAL")], (101.0, False))
        self.assertEqual(got[("SRB", "2021-Q2", "TOTAL")], (55.0, False))
        self.assertEqual(got[("MKD", "2021-Q1", "M_GE48")], (20.0, True))
        self.assertEqual(got[("SRB", "2021-Q1", "M_GE48")], (7.0, False))
        self.assertEqual(len(rows), 5)  # missing cells stay missing


class Panel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel, cls.coverage, cls.breaks, cls.manifest = b.build(RAW)

    def test_exactly_the_seven_countries_and_monthly_only_where_declared(self):
        self.assertEqual({r["country"] for r in self.panel}, set(s.COUNTRIES))
        monthly = {r["country"] for r in self.panel if r["freq"] == "M"}
        self.assertTrue(monthly <= set(s.MONTHLY))
        self.assertEqual(monthly, set(s.MONTHLY))

    def test_rows_are_unique_and_trace_to_raw_values(self):
        keys = [b.row_key(r) for r in self.panel]
        self.assertEqual(len(keys), len(set(keys)))
        sample = [r for r in self.panel if r["provider"] == "ilostat"][::997]
        cache = {}
        for r in sample:
            if r["raw_file"] not in cache:
                with b.opener(r["raw_file"])(os.path.join(RAW, r["raw_file"]), "rt", encoding="utf-8-sig") as fh:
                    cache[r["raw_file"]] = list(csv.DictReader(fh))
            raw = cache[r["raw_file"]][int(r["raw_key"]) - 2]
            self.assertEqual(float(raw["obs_value"]), r["value"])

    def test_colombia_monthly_covers_v03_origins_for_every_variable_type(self):
        def missing(pred):
            have = {r["period"] for r in self.panel
                    if r["country"] == "COL" and r["freq"] == "M" and pred(r)}
            return window - have
        window = {f"{y}-{m:02d}" for y in range(2014, 2021) for m in range(1, 13)}
        total = lambda r: r["sex"] == "T" and r["age"] in ("15+", "")
        # The 2020 pandemic months lack the detailed modules in ILOSTAT; the gaps are kept, never filled.
        covid_gap = {"2020-03", "2020-04", "2020-05"}
        self.assertEqual(missing(lambda r: r["variable"] == "une_rate" and total(r) and r["education"] == ""), set())
        self.assertEqual(missing(lambda r: r["duration"] == "MGE12" and total(r)), covid_gap)
        self.assertEqual(missing(lambda r: r["education"] == "advanced" and r["sex"] == "T"), covid_gap)
        self.assertEqual(missing(lambda r: r["variable"] == "informal_rate" and r["sex"] == "T"),
                         covid_gap | {"2020-06", "2020-07"})

    def test_macedonia_duration_and_vacancies_come_from_eurostat(self):
        mkd = [r for r in self.panel if r["country"] == "MKD" and r["role"] == "primary"]
        self.assertTrue(any(r["dataset"] == "lfsq_ugad" and r["duration"] == "M_GE48" for r in mkd))
        self.assertTrue(any(r["variable"] == "vacancy_rate" for r in mkd))
        self.assertFalse(any(r["variable"] == "vacancy_rate" and r["country"] != "MKD" for r in self.panel))

    def test_breaks_are_kept_for_colombia_2022(self):
        self.assertIn(("COL", "M", "ilostat", "2022-01"),
                      {(x["country"], x["freq"], x["provider"], x["period"]) for x in self.breaks})

    def test_manifest_checksums_match_raw_files(self):
        for item in self.manifest["sources"]:
            with b.opener(item["file"])(os.path.join(RAW, item["file"]), "rb") as fh:
                self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), item["sha256"])
        self.assertFalse(self.manifest["interpolated"])


if __name__ == "__main__":
    unittest.main()
