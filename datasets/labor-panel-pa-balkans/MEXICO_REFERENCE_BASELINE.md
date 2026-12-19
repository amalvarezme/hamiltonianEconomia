# Mexico: first-release reference forecasts

This summary measures two fixed univariate reference rules. It is not the Hamiltonian-versus-ablation H2 comparison.

## Reproduce

The input manifest contains national, non-seasonally-adjusted headline unemployment rates from 24 original monthly INEGI ENOE bulletins, February 2024 through January 2026. Values are the published headline precision. Each record has its reference month, publication date, source URL and PDF SHA-256. The PDF files are not distributed here. Source: INEGI, Encuesta Nacional de Ocupación y Empleo (ENOE), Indicadores de Ocupación y Empleo, consulted December 10, 2026. [INEGI terms](https://www.inegi.org.mx/inegi/terminos.html).

From this directory, write new outputs rather than overwrite checked results:

```sh
python3 -B mexico_release_baseline.py predict \
  --input mexico-inegi-first-release-rates-2024-02-to-2026-01.json \
  --output mexico-forecasts-reproduction.json
python3 -B mexico_release_baseline.py score \
  --input mexico-inegi-first-release-rates-2024-02-to-2026-01.json \
  --predictions mexico-forecasts-reproduction.json \
  --output mexico-scores-reproduction.json
```

## Protocol and observed result

At the 15th of each calendar month in 2025, predict the unemployment rate for the following calendar month. **Persistence** uses the latest national release available at the origin, which in this window is two reference months behind the origin. **Seasonal naive** uses the first-published rate for the target month one year earlier, if already released. Scoring uses the target's first-published rate, not a later vintage. Both methods use exactly the same 12 origins; every input release is on or before the origin and every target release is after it. Neither rule has fitted parameters.

| Fixed rule | MAE (percentage points) | Origins with smaller absolute error |
|---|---:|---:|
| Persistence | 0.2583 | 0/12 |
| Seasonal naive | 0.0750 | 12/12 |

This is descriptive evidence from one country and one cycle of calendar months, not a generalization or a statistical significance claim. Include a seasonal benchmark in future H2 and confirm on a broader, independently specified window. Vacancy inputs and the full matched Hamiltonian comparison remain outside this run.

## Forward extension: January–September 2026 origins

We kept both rules and the 15th-day origins fixed. The latest eligible target at the December 10, 2026 audit was October 2026, published November 26; INEGI scheduled the following release for December 24. The [frozen window](mexico-reference-window-2026.json) contains all nine eligible 2026 origins. The [extension input](mexico-inegi-first-release-rates-2026-extension.json) preserves all 24 previous records and their original file hash, adding nine original bulletins. Source: [INEGI, ENOE national monthly releases](https://www.inegi.org.mx/programas/enoe/15ymas/).

| Fixed rule | 2026 paired MAE (percentage points) | Origins with smaller absolute error |
|---|---:|---:|
| Persistence | 0.2000 | 3/9 |
| Seasonal naive | 0.1556 | 5/9 |

One origin tied. The seasonal rule still had lower mean error, but its lead fell from 0.1833 percentage points in 2025 to 0.0444 in 2026. Keep both predeclared references. Do not infer a stable size of seasonal advantage or a result for H2.

The same `predict(records, origin)` and `score(records, forecasts)` functions apply. For example, from this directory:

```sh
python3 -B - <<'PY'
import json
from pathlib import Path
from decimal import Decimal
from mexico_release_baseline import predict, score

data = json.loads(Path("mexico-inegi-first-release-rates-2026-extension.json").read_text())
window = json.loads(Path("mexico-reference-window-2026.json").read_text())
records = {r["reference_month"]: (r["publication_date"],
           Decimal(r["national_nsa_unemployment_rate"])) for r in data["records"]}
print(score(records, [predict(records, o) for o in window["origin_dates"]])["mae_pp"])
PY
```
