"""Declared ILOSTAT requests for the mixed panel: one harmonized definition for every country.

Target and inputs come from ILOSTAT quarterly labour force statistics (not seasonally
adjusted, ages 15+ / 15-24 / 25+, both sexes). Eurostat flow tables, where they exist,
are joined later as optional inputs; they never replace an ILOSTAT value.
"""
from urllib.parse import urlencode

EUROPE = tuple("AUT BEL CHE CYP CZE DEU FIN GRC HUN ITA LTU NLD NOR POL PRT ROU SVN SWE TUR".split())
BALKANS = ("SRB", "MNE", "MKD")
PACIFIC_ALLIANCE = ("COL", "CHL", "MEX", "PER")
OTHER_LATAM = ("URY", "DOM")
GROUP = {**{c: "Europe" for c in EUROPE}, **{c: "Balkans" for c in BALKANS},
         **{c: "Pacific Alliance" for c in PACIFIC_ALLIANCE}, **{c: "Other Latin America" for c in OTHER_LATAM}}
COUNTRIES = EUROPE + BALKANS + PACIFIC_ALLIANCE + OTHER_LATAM

ILO_URL = "https://rplumber.ilo.org/data/indicator/"
SINCE = "2000"
AGES = "AGE_YTHADULT_YGE15+AGE_YTHADULT_Y15-24+AGE_YTHADULT_YGE25"
ADULT = "AGE_YTHADULT_YGE25"
EDU_AGG = "+".join("EDU_AGGREGATE_" + c for c in ("TOTAL", "LTB", "BAS", "INT", "ADV", "X"))

# (indicator without the _Q suffix, variable, unit, classif1, classif2)
ILOSTAT = (
    ("UNE_DEAP_SEX_AGE_RT", "une_rate", "pct", AGES, None),
    ("EAP_DWAP_SEX_AGE_RT", "participation_rate", "pct", AGES, None),
    ("EMP_DWAP_SEX_AGE_RT", "employment_rate", "pct", AGES, None),
    ("POP_XWAP_SEX_AGE_NB", "population", "thousands", AGES, None),
    ("EAP_TEAP_SEX_AGE_NB", "labour_force", "thousands", AGES, None),
    ("UNE_TUNE_SEX_AGE_DUR_NB", "unemployed", "thousands", "AGE_YTHADULT_YGE15", None),
    ("UNE_DEAP_SEX_AGE_EDU_RT", "une_rate_edu", "pct", ADULT, EDU_AGG),
    ("EAP_TEAP_SEX_AGE_EDU_NB", "labour_force_edu", "thousands", ADULT, EDU_AGG),
)


def ilostat_requests():
    """Yield (file, url, meta) for every declared request: quarterly, total sex, all countries."""
    for ind, variable, unit, classif1, classif2 in ILOSTAT:
        query = {"id": f"{ind}_Q", "ref_area": "+".join(COUNTRIES), "sex": "SEX_T",
                 "classif1": classif1, "timefrom": SINCE, "format": ".csv", "type": "code"}
        if classif2:
            query["classif2"] = classif2
        yield (f"ilostat/{ind}_Q.csv.gz", ILO_URL + "?" + urlencode(query, safe="+"),
               {"provider": "ilostat", "dataset": f"{ind}_Q", "variable": variable, "unit": unit})
