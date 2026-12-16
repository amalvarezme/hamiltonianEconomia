import csv
import io
import unittest
from collections import Counter

import labour


class LabourTest(unittest.TestCase):
    def test_frozen_release_matches_all_panel_quarters_without_imputation(self):
        snapshot = labour.ROOT / "labour_raw"
        data = labour.panel.read()
        rendered, _ = labour.render(snapshot, data)
        self.assertEqual(rendered, (labour.ROOT / "labour.csv").read_text())
        reader = csv.DictReader(io.StringIO(rendered))
        self.assertEqual(reader.fieldnames, ["country", "period", "advanced_pct", "vacancy_pct"])
        rows = {(r["country"], r["period"]): r for r in reader}
        self.assertEqual(set(rows), {(c, labour.panel.quarter(t)) for c, series in data.items() for t in series})
        self.assertEqual(len(rendered.splitlines()), len(rows) + 1)
        self.assertEqual(rows["AUS", "2025Q4"]["advanced_pct"], "54.511814")
        self.assertEqual(rows["AUS", "2018Q1"]["advanced_pct"], "")
        self.assertEqual(rows["AUS", "1978Q2"]["advanced_pct"], "")
        self.assertEqual(rows["FRA", "2025Q4"]["vacancy_pct"], "")
        vacancies = Counter(c for (c, _), row in rows.items() if row["vacancy_pct"])
        self.assertEqual(set(vacancies), {"GBR", "MKD"})

    def test_education_excludes_unreliable_missing_and_other_surveys(self):
        content = (
            "ref_area,source,indicator,sex,classif1,classif2,time,obs_value,obs_status\n"
            "AUS,BA:518,EAP_TEAP_SEX_AGE_EDU_NB,SEX_T,AGE_YTHADULT_YGE25,EDU_AGGREGATE_ADV,2018Q1,5,U\n"
            "AUS,BA:518,EAP_TEAP_SEX_AGE_EDU_NB,SEX_T,AGE_YTHADULT_YGE25,EDU_AGGREGATE_ADV,2018Q2,,B\n"
            "AUS,BA:519,EAP_TEAP_SEX_AGE_EDU_NB,SEX_T,AGE_YTHADULT_YGE25,EDU_AGGREGATE_ADV,2018Q3,3,\n"
            "AUS,BA:518,EAP_TEAP_SEX_AGE_EDU_NB,SEX_T,AGE_YTHADULT_YGE25,EDU_AGGREGATE_ADV,2018Q4,0,\n"
        )
        values, breaks = labour.ilo_stock(content, "EAP_TEAP_SEX_AGE_EDU_NB", "EDU_AGGREGATE_ADV")
        self.assertEqual(values, {("AUS", "2018Q4"): 0.0})
        self.assertEqual(breaks, {("AUS", "2018Q2")})

    def test_hash_mismatch_refuses_source(self):
        with self.assertRaisesRegex(ValueError, "Source hash mismatch"):
            labour.verified_bytes(
                labour.ROOT / "labour_raw", {"file": "jvs_q_nace2.json.gz", "sha256": "invalid"}
            )
