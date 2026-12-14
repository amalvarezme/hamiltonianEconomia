"""Declared raw requests and code maps for the Colombia contrast panel.

Colombia is the focal country. Chile, Uruguay and the Dominican Republic are
monthly contrasts with a similar unemployment pattern; Serbia, Montenegro and
North Macedonia are quarterly contrasts with persistent long-term unemployment.
"""
from urllib.parse import urlencode

MONTHLY = ("COL", "CHL", "URY", "DOM")
QUARTERLY_ONLY = ("SRB", "MNE", "MKD")
COUNTRIES = MONTHLY + QUARTERLY_ONLY
EUROSTAT_GEO = {"RS": "SRB", "ME": "MNE", "MK": "MKD"}

ILO_URL = "https://rplumber.ilo.org/data/indicator/"
ESTAT_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"

AGES = "AGE_YTHADULT_YGE15+AGE_YTHADULT_Y15-24+AGE_YTHADULT_YGE25"
ADULT_AGES = "AGE_YTHADULT_YGE15+AGE_YTHADULT_YGE25"
SEXES = "SEX_T+SEX_F+SEX_M"
EDU_AGG = "+".join("EDU_AGGREGATE_" + c for c in ("TOTAL", "LTB", "BAS", "INT", "ADV", "X"))

# (ILOSTAT indicator without frequency suffix, variable, unit, classif1 filter, frequencies)
ILOSTAT = (
    ("UNE_DEAP_SEX_AGE_RT", "une_rate", "pct", AGES, "MQ"),
    ("EAP_TEAP_SEX_AGE_NB", "lf_count", "thousands", AGES, "MQ"),
    ("UNE_TUNE_SEX_AGE_DUR_NB", "une_count", "thousands", AGES, "MQ"),
    ("UNE_DEAP_SEX_AGE_EDU_RT", "une_rate", "pct", ADULT_AGES, "MQ"),  # classif2 limited to EDU_AGG
    ("EAP_TEAP_SEX_AGE_EDU_NB", "lf_count", "thousands", ADULT_AGES, "MQ"),  # classif2 limited to EDU_AGG
    ("EMP_NIFL_SEX_RT", "informal_rate", "pct", None, "MQ"),
    ("LUU_XLU3_SEX_RT", "lu3_rate", "pct", None, "Q"),
    ("UNE_TUNE_SEX_CAT_NB", "une_count", "thousands", None, "Q"),
)

# (Eurostat dataset, filters, role). Roles: primary when ILOSTAT lacks the series.
EUROSTAT = (
    ("lfsq_ugad", {"sex": ["T", "F", "M"], "age": ["Y15-74", "Y15-24", "Y25-74"], "unit": ["THS_PER"]}),
    ("lfsq_urgaed", {"sex": ["T", "F", "M"], "age": ["Y15-74", "Y25-74"], "unit": ["PC"],
                     "isced11": ["TOTAL", "ED0-2", "ED3_4", "ED5-8", "NRP"]}),
    ("lfsq_agaed", {"sex": ["T", "F", "M"], "age": ["Y15-74", "Y25-74"], "unit": ["THS_PER"],
                    "isced11": ["TOTAL", "ED0-2", "ED3_4", "ED5-8", "NRP"]}),
    ("une_ltu_q", {"sex": ["T", "F", "M"], "age": ["Y15-74"], "unit": ["PC_ACT", "PC_UNE"],
                   "s_adj": ["NSA"], "indic_em": ["LTU", "VLTU"]}),
    ("jvs_q_nace2", {"nace_r2": ["B-S"], "sizeclas": ["TOTAL"], "s_adj": ["NSA"],
                     "indic_em": ["JOBVAC", "JVR"]}),
)

# Eurostat series that duplicate an ILOSTAT primary series for the same country.
EUROSTAT_CROSSCHECK = {
    ("lfsq_ugad", "SRB"), ("lfsq_ugad", "MNE"),
    ("lfsq_urgaed", "SRB"), ("lfsq_urgaed", "MNE"), ("lfsq_urgaed", "MKD"),
    ("lfsq_agaed", "SRB"), ("lfsq_agaed", "MNE"), ("lfsq_agaed", "MKD"),
}

AGE = {
    "AGE_YTHADULT_YGE15": "15+", "AGE_YTHADULT_Y15-24": "15-24", "AGE_YTHADULT_YGE25": "25+",
    "Y15-74": "15-74", "Y15-24": "15-24", "Y25-74": "25-74",
}
EDUCATION = {  # native code -> (label, ISCED-11 levels)
    "EDU_AGGREGATE_TOTAL": ("total", "0-8"), "EDU_AGGREGATE_LTB": ("less_than_basic", "0"),
    "EDU_AGGREGATE_BAS": ("basic", "1-2"), "EDU_AGGREGATE_INT": ("intermediate", "3-4"),
    "EDU_AGGREGATE_ADV": ("advanced", "5-8"), "EDU_AGGREGATE_X": ("not_stated", ""),
    "TOTAL": ("total", "0-8"), "ED0-2": ("low", "0-2"), "ED3_4": ("intermediate", "3-4"),
    "ED5-8": ("advanced", "5-8"), "NRP": ("not_stated", ""),
}
DURATION = {  # native code -> (scheme, lower bound in months, upper bound or None)
    "DUR_AGGREGATE_TOTAL": ("aggregate", 0, None), "DUR_AGGREGATE_MLT6": ("aggregate", 0, 6),
    "DUR_AGGREGATE_MGE6LT12": ("aggregate", 6, 12), "DUR_AGGREGATE_MGE12": ("aggregate", 12, None),
    "DUR_AGGREGATE_X": ("aggregate", None, None),
    "DUR_DETAILS_TOTAL": ("details", 0, None), "DUR_DETAILS_MLT1": ("details", 0, 1),
    "DUR_DETAILS_MGE1LT3": ("details", 1, 3), "DUR_DETAILS_MGE3LT6": ("details", 3, 6),
    "DUR_DETAILS_MGE6LT12": ("details", 6, 12), "DUR_DETAILS_MGE12LT24": ("details", 12, 24),
    "DUR_DETAILS_MGE24": ("details", 24, None), "DUR_DETAILS_X": ("details", None, None),
    "TOTAL": ("eurostat", 0, None), "M_LT1": ("eurostat", 0, 1), "M1-2": ("eurostat", 1, 3),
    "M3-5": ("eurostat", 3, 6), "M6-11": ("eurostat", 6, 12), "M12-17": ("eurostat", 12, 18),
    "M18-23": ("eurostat", 18, 24), "M24-47": ("eurostat", 24, 48), "M_GE48": ("eurostat", 48, None),
    "NRP": ("eurostat", None, None),
}
SEX = {"SEX_T": "T", "SEX_F": "F", "SEX_M": "M", "T": "T", "F": "F", "M": "M"}


def ilostat_requests():
    """Yield (file, url, meta) for every declared ILOSTAT request."""
    for ind, variable, unit, classif1, freqs in ILOSTAT:
        for freq in freqs:
            areas = MONTHLY if freq == "M" else COUNTRIES
            query = {"id": f"{ind}_{freq}", "ref_area": "+".join(areas), "sex": SEXES,
                     "format": ".csv", "type": "code"}
            if classif1:
                query["classif1"] = classif1
            if "_EDU_" in ind:  # one harmonized scheme; ISCED-97/11 detail schemes are not requested
                query["classif2"] = EDU_AGG
            url = ILO_URL + "?" + urlencode(query, safe="+")
            yield (f"ilostat/{ind}_{freq}.csv.gz", url,
                   {"provider": "ilostat", "dataset": f"{ind}_{freq}", "variable": variable, "unit": unit})


def eurostat_requests():
    """Yield (file, url, meta) for every declared Eurostat request."""
    for ds, filters in EUROSTAT:
        pairs = [("format", "JSON"), ("lang", "en")] + [("geo", g) for g in EUROSTAT_GEO]
        pairs += [(k, v) for k, vals in filters.items() for v in vals]
        yield (f"eurostat/{ds}.json.gz", ESTAT_URL + ds + "?" + urlencode(pairs),
               {"provider": "eurostat", "dataset": ds})
