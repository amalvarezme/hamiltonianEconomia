# Nineteen peer economies · quarterly data lock

Source: [ILOSTAT Labour Force Statistics](https://ilostat.ilo.org/databases/lfs/), downloaded
anonymously as official reported survey series, not modelled estimates. See the exact URLs,
UTC timestamps, row counts and SHA-256 of the decompressed responses in [raw/manifest.json](raw/manifest.json).
The eight source tables are archived here. Use `python -B panel.py` to rebuild countries.csv
offline. A separate extraction would be another vintage, not a replacement for this release.

CHL COL DOM URY MEX CRI BRA | MKD MNE SRB | LKA MNG PHL THA | AUS CAN FRA GBR KOR.
There is no focal country. These are selected cases, not a representative sample of regions.
Nominal age 15+, both sexes, quarterly, unadjusted. The international label does not
guarantee identical survey universes or a uniform national sampling calendar. The exercise
is retrospective, not an as-released backtest. No first-release vintages are inferred.

- Single survey ID per country (see panel.SURVEYS), 1976Q1–2025Q4. Require all eight
  observations, no U/S status, no imputation, absolute identity residual at most 0.002 pp
  (the earlier screening convention; not a model performance threshold). The 1,767 national
  rows include 836 in the common 2015–25 span. The earlier history can have isolated quarters.
- `*_pct`: published participation P (labour force / working-age population), employment E
  (employed / working-age population), unemployment U (unemployed / labour force), all in
  percent. `identity_gap_pp` is E − P(1 − U/100). `*_k`: working-age population, labour
  force, employed, unemployed and persons outside the labour force in thousands. Counts
  are retained for audit, not additional labels. Indicator prefixes map in panel.FIELDS.
- Gaps and B flags start new segments; also honour the additional Eurostat survey breaks
  documented in [the prior release](../latam-balkans-panel/README.md). No sample may bridge
  a gap or a break from its first input through its target. Do not treat unflagged series
  as known to be free of all methodological changes.
- For horizon h, the input is eight consecutive triples ending h quarters before the target.
  Training labels end at 2021Q4. The earliest validation origin is 2021Q4 and the latest
  validation label is 2023Q4. Test origins start 2023Q4; this embargo avoids using validation
  outcomes unavailable at forecast time. Targets therefore start 2024Q1 (h=1) and 2024Q4
  (h=4). Counts train/validation/test: 1075/118/152 and 982/67/95. COL and URY have no
  eligible validation examples following breaks; no country-specific tuning. Loss weights
  give equal weight to each participating country within each split.
