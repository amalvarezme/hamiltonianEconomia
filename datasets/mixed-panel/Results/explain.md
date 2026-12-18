
### Q1 share of |Shapley| by horizon (without 2020-21)
| input group | h=1 | h=2 | h=3 | h=4 |
|---|---|---|---|---|
| own unemployment history | 5% | 5% | 7% | 8% |
| youth and prime-age unemployment | 16% | 18% | 17% | 20% |
| participation and employment | 7% | 8% | 8% | 9% |
| long-term unemployment share | 5% | 5% | 6% | 7% |
| education composition | 7% | 6% | 7% | 7% |
| unemployment by education | 22% | 25% | 27% | 28% |
| labour-market flows | 15% | 15% | 15% | 15% |
| regime flags (break, COVID) | 1% | 1% | 1% | 1% |
| country identity | 23% | 18% | 13% | 5% |

### Q2 share by country group, h=1
| input group | Europe | Balkans | Pacific Alliance | Other Latin America |
|---|---|---|---|---|
| own unemployment history | 5% | 5% | 6% | 5% |
| youth and prime-age unemployment | 15% | 24% | 14% | 14% |
| participation and employment | 7% | 3% | 8% | 8% |
| long-term unemployment share | 4% | 5% | 4% | 20% |
| education composition | 7% | 3% | 8% | 14% |
| unemployment by education | 19% | 35% | 23% | 22% |
| labour-market flows | 20% | 11% | 0% | 0% |
| regime flags (break, COVID) | 1% | 1% | 1% | 5% |
| country identity | 24% | 14% | 35% | 13% |

### Q2 share by country group, h=4
| input group | Europe | Balkans | Pacific Alliance | Other Latin America |
|---|---|---|---|---|
| own unemployment history | 8% | 11% | 9% | 6% |
| youth and prime-age unemployment | 18% | 25% | 21% | 24% |
| participation and employment | 10% | 5% | 12% | 8% |
| long-term unemployment share | 7% | 4% | 8% | 11% |
| education composition | 7% | 2% | 11% | 13% |
| unemployment by education | 25% | 38% | 33% | 29% |
| labour-market flows | 21% | 9% | 0% | 0% |
| regime flags (break, COVID) | 0% | 0% | 2% | 4% |
| country identity | 5% | 4% | 5% | 4% |

### Q3 COVID folds against the others
| input group | other folds h=1 | 2020-21 h=1 | other folds h=4 | 2020-21 h=4 |
|---|---|---|---|---|
| own unemployment history | 5% | 4% | 8% | 9% |
| youth and prime-age unemployment | 16% | 10% | 20% | 9% |
| participation and employment | 7% | 8% | 9% | 8% |
| long-term unemployment share | 5% | 7% | 7% | 8% |
| education composition | 7% | 8% | 7% | 13% |
| unemployment by education | 22% | 16% | 28% | 22% |
| labour-market flows | 15% | 10% | 15% | 13% |
| regime flags (break, COVID) | 1% | 13% | 1% | 11% |
| country identity | 23% | 24% | 5% | 6% |

### Q4 Spearman(Shapley value, 4-quarter change of the group's own variable at the origin), without 2020-21
| input group (variable) | h=1 | h=4 | n |
|---|---|---|---|
| own unemployment history (une15) | +0.40 | +0.25 | 973 |
| youth and prime-age unemployment (une1524) | -0.13 | -0.02 | 972 |
| participation and employment (part15) | +0.19 | +0.12 | 973 |
| long-term unemployment share (ltu12) | -0.08 | -0.06 | 879 |
| unemployment by education (une_bas) | +0.21 | +0.18 | 970 |
| education composition (share_adv) | +0.13 | +0.07 | 970 |

### Q5 post-hoc country graph from attribution profiles
similarity stability, folds 2012-16 vs 2017-22: corr 0.62 (25 countries)
cluster 1: BEL (Eur), CHL (Pac), COL (Pac), DOM (Oth), MEX (Pac)
cluster 2: DEU (Eur), GRC (Eur), LTU (Eur), MKD (Bal), MNE (Bal), NOR (Eur), PER (Pac), URY (Oth)
cluster 3: AUT (Eur), CHE (Eur), CYP (Eur), CZE (Eur), FIN (Eur), HUN (Eur), ITA (Eur), NLD (Eur), POL (Eur), PRT (Eur), ROU (Eur), SRB (Bal), SVN (Eur), SWE (Eur)
cluster 4: TUR (Eur)

### Q6 what the deep part adds (post-hoc reading), without 2020-21
| h | var share skip | deep | seasonal | MAE full | MAE without deep | MAE without seasonal |
|---|---|---|---|---|---|---|
| 1 | 62% | 3% | 35% | 0.404 | 0.424 | 0.472 |
| 2 | 68% | 7% | 25% | 0.552 | 0.597 | 0.607 |
| 3 | 69% | 13% | 18% | 0.674 | 0.748 | 0.722 |
| 4 | 78% | 22% | 0% | 0.774 | 0.850 | 0.774 |
deep term helps most where (MAE without deep - full, h=4, by group): {'Europe': 0.104, 'Balkans': 0.011, 'Pacific Alliance': 0.004, 'Other Latin America': 0.036}

### Q7 post-hoc Hamiltonian reading of the flows (European origins with flows, without 2020-21)
n=169; median |affinity| 0.602; median spectral gap 0.103
Spearman with |phi_flows| h=1 -0.13, h=4 -0.09; with signed phi_flows h=1 -0.21, h=4 -0.09  [|circulation affinity|]
Spearman with |phi_flows| h=1 +0.16, h=4 +0.13; with signed phi_flows h=1 +0.24, h=4 +0.12  [circulation affinity (signed)]
Spearman with |phi_flows| h=1 -0.10, h=4 -0.13; with signed phi_flows h=1 -0.05, h=4 +0.11  [relaxation rate (spectral gap)]
