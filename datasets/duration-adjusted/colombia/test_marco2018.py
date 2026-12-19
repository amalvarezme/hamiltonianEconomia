import csv
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from marco2018 import gaps, last_weeks

KEY = dict(DIRECTORIO="1", SECUENCIA_P="1", ORDEN="1", MES="01")
NONEMP = dict(KEY, DSI="1", FEX_C18="2.5", P7430="1", P7250="80", P7440S1="12", P7440S2="0")


class Marco2018Tests(unittest.TestCase):
    def test_completed_months_do_not_mean_exact_weeks(self):
        self.assertEqual(last_weeks("12", "0"), (52, 53))
        self.assertEqual(last_weeks("0", "3"), (3, 3))
        self.assertIsNone(last_weeks("12", ""))

    def test_vintage_codes_support_and_clock_boundary(self):
        general = [dict(KEY, P6040="35"), dict(KEY, ORDEN="2", P6040="35"),
                   dict(KEY, ORDEN="3", P6040="36"), dict(KEY, ORDEN="4", P6040="38")]
        row = [NONEMP, dict(NONEMP, ORDEN="2", P7430="2", P7440S1="", P7440S2=""),
               dict(NONEMP, ORDEN="3", P7250="", P7440S1="0", P7440S2="2"),
               dict(NONEMP, ORDEN="4", DSI="")]
        a,b = gaps(general,row,"2024-01")
        self.assertEqual((a["denominator"], a["no_qualifying_work_excluded"]), (5, 2.5))
        self.assertEqual((a["lower_pp"], a["upper_pp"]), (0, 50))
        self.assertEqual((b["lower_pp"], b["upper_pp"]), (0, 100))

    def test_search_sentinels_are_unknown_not_long_or_excluded(self):
        general = [dict(KEY, P6040="35"), dict(KEY, ORDEN="2", P6040="35")]
        row = [dict(NONEMP, P7250="999", P7440S1="0", P7440S2="1"),
               dict(NONEMP, ORDEN="2", P7250="998", P7440S1="0", P7440S2="1")]
        for r in gaps(general,row,"2024-01"):
            self.assertEqual(r["denominator"],5)
            self.assertEqual(r["complete_answer_mass"],0)
            self.assertEqual((r["lower_pp"], r["upper_pp"]),(0,100))

    def test_unmatched_duplicate_and_month_rejected(self):
        g = dict(KEY, P6040="35")
        for gen, non in [([g], [dict(NONEMP, ORDEN="2")]),
                         ([g,g], [NONEMP]), ([g], [dict(NONEMP,MES="02")])]:
            with self.assertRaises(ValueError):
                gaps(gen,non,"2024-01")

    def test_command_outputs_only_aggregates(self):
        with TemporaryDirectory() as t:
            dir=Path(t)
            for name,row in [("g.csv",dict(KEY,P6040="35")),("n.csv",NONEMP)]:
                with (dir/name).open("w") as f:
                    w=csv.DictWriter(f,fieldnames=list(row));w.writeheader();w.writerow(row)
            cmd=[sys.executable,"-B",str(Path(__file__).with_name("marco2018.py")), "--period","2024-01",
                 str(dir/"g.csv"),str(dir/"n.csv"),str(dir/"summary.csv")]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            out=(dir/"summary.csv").read_text()
            self.assertNotIn("DIRECTORIO",out)
            self.assertEqual(len(out.splitlines()),3)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(out,(dir/"summary.csv").read_text())
