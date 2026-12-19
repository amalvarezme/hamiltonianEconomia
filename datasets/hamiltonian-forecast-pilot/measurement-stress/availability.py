"""Count ex-post overlap of official aggregate series; do not treat these as vintages."""
import json
from urllib.parse import urlencode
from urllib.request import urlopen

BASE="https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
def series(ds, filters):
    url=BASE+ds+"?"+urlencode(dict(lang="en",geo="MK",sinceTimePeriod="2012-Q1",untilTimePeriod="2025-Q4",**filters))
    with urlopen(url,timeout=25) as f:
        d=json.load(f)
    assert d["id"][-1]=="time" and all(n==1 for n in d["size"][:-1])
    times=d["dimension"]["time"]["category"]["index"]
    valid={t for t,i in times.items() if d["value"].get(str(i)) is not None}
    flags={t:d.get("status",{}).get(str(times[t])) for t in valid if str(times[t]) in d.get("status",{})}
    return valid,dict(url=url,n=len(valid),flags=flags)

def ordinal(t):
    return int(t[:4])*4+int(t[-1])
if __name__=="__main__":
    sets=[];meta={}
    for name,ds,arg in [
        ("vacancies","jvs_q_nace2",dict(sizeclas="TOTAL",nace_r2="B-S",indic_em="JOBVAC")),
        ("E_to_U","lfsi_long_q",dict(unit="THS_PER",sex="T",wstatus="EMP_UNE")),
        ("U_to_E","lfsi_long_q",dict(unit="THS_PER",sex="T",wstatus="UNE_EMP"))]:
        valid,meta[name]=series(ds,dict(s_adj="NSA",**arg))
        sets.append(valid)
    overlap=sorted(set.intersection(*sets))
    adjacent=[[a,b] for a,b in zip(overlap,overlap[1:]) if ordinal(b)==ordinal(a)+1 and
              not (a=="2020-Q4" and b=="2021-Q1")]
    print(json.dumps(dict(sources=meta,common_quarters=overlap,adjacent_pairs_excluding_break=adjacent,
                          meaning="Availability counts only, neither independent cohorts nor estimates of effort."),indent=2))
