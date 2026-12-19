"""Offline E0 audit of a frozen evidence bundle. No downloads, splits or fits."""
import calendar
import csv
import hashlib
import json
from collections import defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANEL = HERE.parent / "panel_mensual_2005_2026.csv"
ARCHIVE = HERE.parent / "mexico-inegi-first-release-rates-2026-extension.json"
CHECKS = HERE / "official_checks.json"
COUNTRIES = "ALB BIH CHL COL MEX MKD MNE PER SRB".split()
# These are recovery candidates from the notebook, never assigned as row-level IDs.
FIELDS = {
    "unemployment": ("desempleo_mensual_pct", "national unemployment rate", "percent of labor force",
                     "UNE_DEAP_SEX_AGE_RT_M or _Q; IMF LUR_PT", "mixed_frequency_and_possible_derived_denominator"),
    "inflation": ("inflacion_interanual_mensual_pct", "headline consumer prices, year on year", "percent",
                  "PCPI_PC_CP_A_PT; PCPI_IX", "reported_or_computed_from_index"),
    "fx": ("tipo_cambio_lcu_usd", "nominal USD exchange rate", "local currency per USD",
           "ENDA_XDC_USD_RATE; Yahoo fallback", "average_or_close_unresolved"),
    "rate": ("tasa_interes_politica_pct", "policy rate", "percent per year",
             "FPOLM_PA", "possible_treasury_deposit_or_lending_substitute"),
    "production": ("produccion_industrial_indice", "industrial production", "index",
                   "AIP_IX; AIP_SA_IX", "adjustment_and_base_unresolved"),
}
TRACKS = ("dated", "retrospective")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def window(period):
    year, part = period.split("-")
    y = int(year)
    if part.startswith("Q"):
        if part not in ("Q1", "Q2", "Q3", "Q4"):
            raise ValueError(period)
        last = 3*int(part[1])
        first = last-2
    else:
        first = last = int(part)
    return (date(y, first, 1).isoformat(),
            date(y, last, calendar.monthrange(y, last)[1]).isoformat())


def longest(periods):
    best = run = 0
    previous = None
    for p in sorted(set(periods)):
        start, end = window(p)
        run = run+1 if previous == date.fromisoformat(start).toordinal()-1 else 1
        best = max(best, run)
        previous = date.fromisoformat(end).toordinal()
    return best


def read_panel():
    if sha(PANEL) != "e232f98832fe858f2b0a7244a9dc65f63cb351d02bba95ac461da9437ea6fe91":
        raise ValueError("Panel changed: repeat E0 evidence review before rebuilding")
    data = defaultdict(dict)
    with PANEL.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            iso, period = row["iso3"], row["periodo"]
            if period in data[iso]:
                raise ValueError(f"Duplicate {iso} {period}")
            data[iso][period] = row
    if sorted(data) != COUNTRIES:
        raise ValueError("Country set changed")
    return data


def evidence():
    rows = json.loads(CHECKS.read_text())
    anchor = next(x for x in rows if x["iso"] == "MEX" and x["variable"] == "unemployment")
    if sha(ARCHIVE) != "141a0102e8d9b4bc8a85675603199f949f945ca3eddac327478d0139e18c8707":
        raise ValueError("INEGI archive changed: reconcile bulletins first")
    for r in json.loads(ARCHIVE.read_text())["records"]:
        p = r["reference_month"]
        if p == anchor["period"]:
            if (anchor["release_date"], anchor["value"], anchor["source_url"], anchor["source_sha256"]) != (
                    r["publication_date"], r["national_nsa_unemployment_rate"], r["source"], r["sha256"]):
                raise ValueError("INEGI anchor conflict")
            continue
        rows.append(dict(anchor, period=p, release_date=r["publication_date"],
                         value=r["national_nsa_unemployment_rate"], source_url=r["source"],
                         source_sha256=r["sha256"], note="Existing INEGI bulletin archive; not re-fetched"))
    return sorted(rows, key=lambda x: (x["iso"], x["variable"], x["period"]))


def observation(row, panel):
    iso, variable, period = row["iso"], row["variable"], row["period"]
    column, concept, unit, _, _ = FIELDS[variable]
    start, end = window(period)
    freq = "Q" if "-Q" in period else "M"
    mx = iso == "MEX" and variable == "unemployment"
    release = row["release_date"]
    lag = (date.fromisoformat(release)-date.fromisoformat(end)).days if release else None
    if lag is not None and lag < 0:
        raise ValueError("Release predates reference end")
    vals = [panel[iso][t][column] for t in sorted(panel[iso]) if start[:7] <= t <= end[:7]]
    if freq == "Q":
        comparison = "DIFFERENT_WINDOW"
    elif not vals or not vals[0]:
        comparison = "NO_PANEL_VALUE"
    else:
        value = Decimal(row["value"])
        equal = Decimal(vals[0]).quantize(value, rounding=ROUND_HALF_UP) == value
        comparison = "AGREES_AT_PRECISION" if equal else "DIFFERENT_AT_PRECISION"
    return dict(**row, concept=concept, unit=unit, geography="national",
                series_id="PN01210PM" if variable == "fx" else None,
                frequency=freq, reference_start=start, reference_end=end,
                release_precision="day" if release else "unverified_day", release_lag_days=lag,
                adjustment="NSA" if mx else "unverified",
                method="reported aggregate; no imputation", direct=True, break_status="not_cleared",
                vintage="first bulletin" if mx else "cited publication; vintage chain unverified",
                license_status="source_terms_pending_review", panel_column=column,
                panel_values="|".join(vals), comparison=comparison,
                admitted=False, disposition="evidence_only")


def build():
    panel = read_panel()
    obs = [observation(r, panel) for r in evidence()]
    ids = {(o["iso"], o["variable"], o["period"]) for o in obs}
    if len(ids) != len(obs):
        raise ValueError("Reconcile multiple vintages; do not select by file order")
    inventory, exclusions = [], []
    for iso in COUNTRIES:
        for field, (col, concept, unit, candidates, risk) in FIELDS.items():
            available = sorted(t for t, r in panel[iso].items() if r[col].strip())
            checks = [r for r in obs if r["iso"] == iso and r["variable"] == field]
            inventory.append(dict(iso=iso, variable=field, panel_column=col, concept=concept,
                                  unit=unit, candidate_only=candidates, risk=risk,
                                  nonempty=len(available), first=available[0] if available else None,
                                  last=available[-1] if available else None,
                                  legacy_grid_run=longest(available), evidence_points=len(checks),
                                  legacy_disposition="quarantine", native_frequency="not_recoverable_from_csv"))
            for freq, step, minimum, support in [("M", 1, 48, 24), ("Q", 3, 16, 8)]:
                points = [r for r in checks if r["frequency"] == freq]
                for track in TRACKS:
                    dated = track == "dated"
                    usable = [r for r in points if not dated or r["release_date"]]
                    run = longest([r["period"] for r in usable])
                    reasons = [risk, "legacy_provenance_missing"]
                    if not available:
                        reasons.append("empty_legacy_column")
                    if not usable:
                        reasons.append("no_matching_evidence_window")
                    if field == "unemployment" and run < minimum:
                        reasons.append("short_target_history")
                    if iso == "CHL" and field == "unemployment":
                        reasons.append("rolling_window_not_monthly_point")
                    if iso == "MKD" and field == "unemployment":
                        reasons.append("bulletin_heading_conflict")
                    reasons.append("release_chain_unverified" if dated else "no_verified_common_snapshot")
                    reasons.append("rights_or_source_review_pending")
                    for h in [6, 9, 12]:
                        exclusions.append(dict(iso=iso, variable=field, frequency=freq, track=track,
                                               horizon=h//step, calendar_months=h, evidence_points=len(usable),
                                               longest_evidence_run=run, target_history_required=minimum,
                                               target_origins_required=support, decision="HOLD",
                                               reason=";".join(reasons)))
    # The result is specific to this frozen bundle, not a reusable approval engine.
    if not all("short_target_history" in r["reason"] for r in exclusions if r["variable"] == "unemployment"):
        raise ValueError("A target reaches the history threshold; perform a new origin-level review")
    manifest = dict(status="HOLD", reason="No documented target history reaches the required minimum.",
                    grid="2019-01/2024-12", quorum={"M": 48, "Q": 16}, admitted=[],
                    evidence_scope="Audit only. Empty admission is not evidence of absent national data.",
                    inputs={p.name: sha(p) for p in (PANEL, ARCHIVE, CHECKS)})
    return obs, inventory, exclusions, manifest


if __name__ == "__main__":
    obs, inventory, exclusions, manifest = build()
    for name, rows in [("observations", obs), ("inventory", inventory), ("exclusions", exclusions)]:
        with (HERE / (name+".csv")).open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        manifest[name] = {"rows": len(rows), "sha256": sha(HERE / (name+".csv"))}
    (HERE / "origins.json").write_text(json.dumps(manifest, indent=2)+"\n")
    print(manifest["status"], len(obs), len(inventory), len(exclusions))
