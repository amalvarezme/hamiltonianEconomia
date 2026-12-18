
### Q1 share of |Shapley| by horizon (without 2020-21)
| input group | h=1 | h=2 | h=3 | h=4 |
|---|---|---|---|---|
| own unemployment history | 4% | 8% | 11% | 10% |
| youth and prime-age unemployment | 8% | 7% | 5% | 7% |
| participation and employment | 9% | 10% | 10% | 11% |
| long-term unemployment share | 6% | 7% | 7% | 7% |
| education composition | 12% | 13% | 14% | 16% |
| unemployment by education | 19% | 18% | 19% | 22% |
| labour-market flows | 21% | 22% | 23% | 25% |
| regime flags (break, COVID) | 1% | 2% | 2% | 3% |
| country identity | 19% | 13% | 9% | 0% |

### Q2 share by country group, h=1
| input group | Europe | Balkans | Pacific Alliance | Other Latin America |
|---|---|---|---|---|
| own unemployment history | 4% | 6% | 5% | 3% |
| youth and prime-age unemployment | 8% | 16% | 5% | 5% |
| participation and employment | 9% | 9% | 11% | 10% |
| long-term unemployment share | 5% | 7% | 10% | 16% |
| education composition | 12% | 4% | 17% | 24% |
| unemployment by education | 16% | 29% | 24% | 19% |
| labour-market flows | 26% | 13% | 0% | 0% |
| regime flags (break, COVID) | 1% | 1% | 2% | 7% |
| country identity | 19% | 15% | 26% | 17% |

### Q2 share by country group, h=4
| input group | Europe | Balkans | Pacific Alliance | Other Latin America |
|---|---|---|---|---|
| own unemployment history | 8% | 21% | 11% | 5% |
| youth and prime-age unemployment | 7% | 10% | 5% | 4% |
| participation and employment | 10% | 11% | 15% | 16% |
| long-term unemployment share | 6% | 9% | 12% | 16% |
| education composition | 16% | 7% | 22% | 26% |
| unemployment by education | 19% | 26% | 32% | 27% |
| labour-market flows | 31% | 13% | 0% | 0% |
| regime flags (break, COVID) | 3% | 3% | 4% | 7% |
| country identity | 0% | 0% | 0% | 0% |

### Q3 COVID folds against the others
| input group | other folds h=1 | 2020-21 h=1 | other folds h=4 | 2020-21 h=4 |
|---|---|---|---|---|
| own unemployment history | 4% | 8% | 10% | 13% |
| youth and prime-age unemployment | 8% | 14% | 7% | 13% |
| participation and employment | 9% | 8% | 11% | 9% |
| long-term unemployment share | 6% | 8% | 7% | 9% |
| education composition | 12% | 14% | 16% | 22% |
| unemployment by education | 19% | 15% | 22% | 18% |
| labour-market flows | 21% | 12% | 25% | 16% |
| regime flags (break, COVID) | 1% | 1% | 3% | 0% |
| country identity | 19% | 19% | 0% | 0% |

### Q4 Spearman(Shapley value, 4-quarter change of the group's own variable at the origin), without 2020-21
| input group (variable) | h=1 | h=4 | n |
|---|---|---|---|
| own unemployment history (une15) | +0.21 | +0.17 | 973 |
| youth and prime-age unemployment (une1524) | +0.12 | +0.19 | 972 |
| participation and employment (part15) | +0.11 | +0.07 | 973 |
| long-term unemployment share (ltu12) | -0.03 | -0.00 | 879 |
| unemployment by education (une_bas) | +0.17 | +0.17 | 970 |
| education composition (share_adv) | +0.05 | +0.09 | 970 |

### Q5 post-hoc country graph from attribution profiles
similarity stability, folds 2012-16 vs 2017-22: corr 0.32 (25 countries)
cluster 1: CHL (Pac), COL (Pac), DOM (Oth), MEX (Pac), MNE (Bal), PER (Pac), SRB (Bal), URY (Oth)
cluster 2: CYP (Eur), CZE (Eur), GRC (Eur), HUN (Eur), LTU (Eur), MKD (Bal), POL (Eur), PRT (Eur), ROU (Eur), SVN (Eur)
cluster 3: BEL (Eur), DEU (Eur), NOR (Eur)
cluster 4: AUT (Eur), CHE (Eur), FIN (Eur), ITA (Eur), NLD (Eur), SWE (Eur), TUR (Eur)

### Q6 what the deep part adds (post-hoc reading), without 2020-21
| h | var share skip | deep | seasonal | MAE full | MAE without deep | MAE without seasonal |
|---|---|---|---|---|---|---|
| 1 | 2% | 36% | 62% | 0.411 | 0.470 | 0.560 |
| 2 | 1% | 57% | 41% | 0.531 | 0.629 | 0.681 |
| 3 | 7% | 71% | 22% | 0.592 | 0.757 | 0.711 |
| 4 | 1% | 99% | 0% | 0.604 | 0.998 | 0.604 |
deep term helps most where (MAE without deep - full, h=4, by group): {'Europe': 0.459, 'Balkans': 0.443, 'Pacific Alliance': 0.129, 'Other Latin America': 0.125}

### Q7 post-hoc Hamiltonian reading of the flows (European origins with flows, without 2020-21)
n=169; median |affinity| 0.602; median spectral gap 0.103
Spearman with |phi_flows| h=1 -0.12, h=4 -0.10; with signed phi_flows h=1 +0.01, h=4 -0.00  [|circulation affinity|]
Spearman with |phi_flows| h=1 +0.14, h=4 +0.11; with signed phi_flows h=1 +0.01, h=4 +0.02  [circulation affinity (signed)]
Spearman with |phi_flows| h=1 -0.39, h=4 -0.41; with signed phi_flows h=1 -0.51, h=4 -0.46  [relaxation rate (spectral gap)]
