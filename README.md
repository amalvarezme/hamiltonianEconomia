# Explainable Pooled Hybrid Forecasting of Unemployment

Article, LaTeX sources and research workspace of *Explainable Pooled Hybrid Forecasting of Unemployment with Shapley Attributions and Phase-Plane Cycles* ([arXiv:2612.42420](https://arxiv.org/abs/2612.42420)).

**PSANH** (pooled seasonal autoregressive-neural hybrid) forecasts unemployment one to four quarters ahead for 28 economies. It averages one network trained on all the economies with a seasonal autoregressive model of each one. Each forecast is divided exactly among nine groups of inputs, carries intervals by horizon and region, and is read beside the phase planes of observed labor-market cycles.

## Article and sources

| Version | PDF | LaTeX sources |
|---|---|---|
| Article (arXiv layout) | [`paper/main.pdf`](paper/main.pdf) | [`paper/main.tex`](paper/main.tex), `paper/refs.bib`, `paper/Figures/`; upload package in [`paper/arxiv/`](paper/arxiv/) |
| Version for a journal, two columns | [`paper/journal/article.pdf`](paper/journal/article.pdf) | [`paper/journal/article.tex`](paper/journal/article.tex) |
| Its online appendix | [`paper/journal/online-appendix.pdf`](paper/journal/online-appendix.pdf) | [`paper/journal/online-appendix.tex`](paper/journal/online-appendix.tex) |

To compile any of them, run `latexmk -pdf` on its `.tex` file inside its folder. The article here was revised on 2 January 2027 and is newer than version 1 on arXiv.

## Code and tests

The forecaster, the comparison methods, the stored results and the tests are in [unemployment-forecast](https://github.com/amalvarezme/unemployment-forecast), linked here as a submodule:

```
git clone --recursive https://github.com/amalvarezme/hamiltonianEconomia.git
cd hamiltonianEconomia/implementations/unemployment-forecast
```

Its README says how to install it and how to read or repeat each result. The pilots that preceded the article are in `datasets/`.

## Workspace

The study is managed with [papersmith](https://github.com/LIAUNAL/papersmith-ai) (`smith`, 0.94.0). [Its dashboard](https://amalvarezme.github.io/hamiltonianEconomia/) is a dated, read-only snapshot of the complete workspace. After cloning, run `npm install` once, then `smith status .` checks the workspace and `smith ui .` opens it.

| Path | Content |
|---|---|
| `proposals/`, `experiments/` | Current proposal (r29) and experiment protocol (v22) |
| `sota-pool/` | Pool of references behind the citations |
| `datasets/` | Dataset cards, and pilots with their designs and results |
| `odd/tasks/`, `docs/` | Specifications and records of the work |
| `papersmith.yaml`, `.papersmith/`, `skills/`, `sections/` | Workspace configuration and tooling |

Earlier proposals, the files of the journal submission and the reference PDFs stay in the local workspace.

## License

The code is released under the Apache License 2.0 (`LICENSE`). The text and figures of the article belong to their authors, and the data keep the terms of ILOSTAT, Eurostat and the other sources named in `datasets/`.
