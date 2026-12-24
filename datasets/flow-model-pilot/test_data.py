"""Loader and coverage: nothing dated 2023 or later passes, whatever the raw files hold."""
import csv
import gzip

import pytest

import coverage
import data


def test_no_row_of_2023_or_later_is_loaded():
    rates, flows = data.load()
    assert rates and flows
    assert max(q for _, q in rates) == data.CUTOFF - 1          # 2022Q4 is there, 2023Q1 is not
    assert max(q for _, q in flows) == data.CUTOFF - 1


def test_a_late_value_is_never_parsed(tmp_path):
    """A 2023 row holding an unparsable value must not raise: the row is dropped before its value is read."""
    p = tmp_path / "panel.csv"
    p.write_text("country,quarter,une15,brk\nAUT,8091,5.0,0\nAUT,8092,POISON,0\n")
    assert data.read_rates(p) == {("AUT", 8091): (5.0, 0)}
    p.write_text("country,quarter,une15,brk\nAUT,8091,POISON,0\n")
    with pytest.raises(ValueError):                              # the poison is live inside the window
        data.read_rates(p)


def test_late_flow_cells_are_dropped_before_the_table_loader(tmp_path):
    src = tmp_path / "cells.csv.gz"
    cols = "country,provider,period,frequency,adjustment,unit,age,origin,destination,value,flag,source_ref".split(",")
    with gzip.open(src, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for period, v in (("2022-Q4", "10"), ("2023-Q1", "POISON")):
            for a in "EUI":
                for b in "EUI":
                    w.writerow(["AUT", "Eurostat", period, "Q", "NSA", "thousands", "15-74", a, b, v, "", ""])
    assert list(data.read_flows(src)) == [("AUT", 8091)]


def test_scored_target_guard():
    data.check_target(8091)
    with pytest.raises(AssertionError):
        data.check_target(8092)


def test_admission_counts_only_quarters_before_the_fold_year():
    flows = {("AAA", q): None for q in range(4 * 2015, 4 * 2019)}         # exactly 16 quarters, 2015-2018
    adm = coverage.admitted(flows)
    assert ("AAA", 2018) not in adm and ("AAA", 2019) in adm
    flows.pop(("AAA", 4 * 2015))                                          # 15 quarters: one short
    assert ("AAA", 2019) not in coverage.admitted(flows)
