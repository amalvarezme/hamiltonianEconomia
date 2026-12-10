# Inputs from the Tesis-PHD workspace

Source: `github.com/manrriman/Tesis-PHD`, commit `b3bc4d7` (2026-12-09), copied on 2026-12-10.
These files are reference inputs for this workspace, not its own research artifacts.

| File | What it is |
|---|---|
| `thesis-proposal.tex` | Doctoral proposal: RCK, Shapiro-Stiglitz, Lucas and Aghion-Howitt Hamiltonian formulations |
| `research-concept-…-r01.md`, `…-r02.md` | Earlier papersmith proposal revisions (problem, pillars C1-C3, hypotheses H1-H3) |
| `references_depuradas.bib` | Curated bibliography |
| `country-notebook-summary.md` | Per-country notebook summary |
| `notebooks/Verificacion_Objetivos_1_2_3_Tesis.ipynb` | Panel construction from official APIs and objective-verification pipeline |
| `notebooks/Supervised_Approach_Generate_Data.ipynb` | TSCV / sliding-window benchmarks (classical and ML models) |

The cleaned panels live in `datasets/labor-panel-pa-balkans/`.

## Known issues inherited from the source

1. `L_Hamiltonian` in the verification notebook is a fixed target
   `0.65*u + 0.35*trend - 0.04*(u - 6.5)`, not derived from any Hamiltonian, and the ablation
   is audited against that same target (circular evidence). Do not reuse it as a result.
2. The monthly panel interpolates annual values, including years after a forecast origin
   (look-ahead leakage). Evaluation must rebuild inputs with information available at each origin.
3. The dataset license is not yet decided: the panel mixes ILOSTAT, WDI, WGI and IMF IFS
   sources; the earlier DANE GEIH entry was refused.
