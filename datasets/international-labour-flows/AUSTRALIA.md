# Australia: monthly matched-sample flows

Source: Australian Bureau of Statistics, [Labour Force, Australia, March 2026](https://www.abs.gov.au/statistics/labour/employment-and-unemployment/labour-force-australia/mar-2026), GM1 and GM1 Historical, Table 1.
© Commonwealth of Australia (ABS), [conditions of use](https://www.abs.gov.au/participate-survey/privacy-and-security-abs/abs-conditions-use-and-copyright).
Derived by the project. Do not interpret as an official ABS derivative or as an endorsement.

This is the national 15+ total, all ages, states and sexes in the worksheet, with **current**
month weights and units of thousands. Table 1 labels the month and the preceding status in the
rows, and current status in the columns. Keep only the matched full-time, part-time, unemployed
and outside-labour-force cells; sum full-time and part-time in both directions into E. No
unmatched person or rotation group is classified as inactive. No adjustment field was used to
assert an NSA classification. The conditional denominator is not a national stock total.

[Manifest](abs_raw/manifest.json) stores workbook URLs, retrieval dates and hashes. To re-extract
from these exact workbooks, run `python3 -B australia.py GM1.xlsx` or use GM1_Historical.xlsx.
The resulting 4×4 numeric CSV is the offline input, not a digitized chart. The older file spans
1991-02 through 2011-01 and the current one 2007-04 through 2026-03. Retain the current
file once across the 46 overlapping months; all 736 matched cells agree within 0.000001 thousand.
