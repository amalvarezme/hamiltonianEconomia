
### Q1 share of |Shapley| by horizon (without 2020-21)
| input group | h=1 | h=2 | h=3 | h=4 |
|---|---|---|---|---|
| own unemployment history | 6% | 6% | 8% | 9% |
| youth and prime-age unemployment | 18% | 19% | 18% | 20% |
| participation and employment | 7% | 7% | 8% | 8% |
| long-term unemployment share | 6% | 5% | 5% | 6% |
| education composition | 7% | 6% | 7% | 7% |
| unemployment by education | 22% | 25% | 27% | 27% |
| labour-market flows | 17% | 15% | 14% | 14% |
| regime flags (break, COVID) | 4% | 4% | 4% | 3% |
| country identity | 14% | 12% | 8% | 5% |

### Q2 share by country group, h=1
| input group | Europe | Balkans | Pacific Alliance | Other Latin America |
|---|---|---|---|---|
| own unemployment history | 6% | 5% | 9% | 6% |
| youth and prime-age unemployment | 16% | 24% | 18% | 16% |
| participation and employment | 7% | 4% | 9% | 7% |
| long-term unemployment share | 4% | 6% | 5% | 22% |
| education composition | 7% | 3% | 8% | 14% |
| unemployment by education | 19% | 35% | 26% | 18% |
| labour-market flows | 22% | 13% | 0% | 0% |
| regime flags (break, COVID) | 4% | 3% | 4% | 7% |
| country identity | 15% | 9% | 21% | 11% |

### Q2 share by country group, h=4
| input group | Europe | Balkans | Pacific Alliance | Other Latin America |
|---|---|---|---|---|
| own unemployment history | 9% | 12% | 11% | 8% |
| youth and prime-age unemployment | 18% | 24% | 24% | 25% |
| participation and employment | 9% | 4% | 12% | 8% |
| long-term unemployment share | 6% | 4% | 5% | 13% |
| education composition | 8% | 3% | 8% | 13% |
| unemployment by education | 24% | 38% | 32% | 25% |
| labour-market flows | 19% | 8% | 0% | 0% |
| regime flags (break, COVID) | 4% | 2% | 3% | 5% |
| country identity | 5% | 5% | 5% | 4% |

### Q3 COVID folds against the others
| input group | other folds h=1 | 2020-21 h=1 | other folds h=4 | 2020-21 h=4 |
|---|---|---|---|---|
| own unemployment history | 6% | 7% | 9% | 14% |
| youth and prime-age unemployment | 18% | 14% | 20% | 15% |
| participation and employment | 7% | 6% | 8% | 6% |
| long-term unemployment share | 6% | 6% | 6% | 4% |
| education composition | 7% | 8% | 7% | 8% |
| unemployment by education | 22% | 19% | 27% | 27% |
| labour-market flows | 17% | 23% | 14% | 21% |
| regime flags (break, COVID) | 4% | 1% | 3% | 0% |
| country identity | 14% | 14% | 5% | 5% |

### Q4 Spearman(Shapley value, 4-quarter change of the group's own variable at the origin), without 2020-21
| input group (variable) | h=1 | h=4 | n |
|---|---|---|---|
| own unemployment history (une15) | +0.17 | +0.28 | 973 |
| youth and prime-age unemployment (une1524) | -0.14 | -0.00 | 972 |
| participation and employment (part15) | +0.20 | +0.16 | 973 |
| long-term unemployment share (ltu12) | -0.07 | -0.12 | 879 |
| unemployment by education (une_bas) | +0.23 | +0.20 | 970 |
| education composition (share_adv) | +0.09 | +0.06 | 970 |

### Q5 post-hoc country graph from attribution profiles
similarity stability, folds 2012-16 vs 2017-22: corr 0.57 (25 countries)
cluster 1: BEL (Eur), DEU (Eur), DOM (Oth)
cluster 2: COL (Pac)
cluster 3: AUT (Eur), CYP (Eur), CZE (Eur), FIN (Eur), HUN (Eur), ITA (Eur), POL (Eur), PRT (Eur), ROU (Eur), SRB (Bal), SVN (Eur), SWE (Eur), TUR (Eur)
cluster 4: CHE (Eur), CHL (Pac), GRC (Eur), LTU (Eur), MEX (Pac), MKD (Bal), MNE (Bal), NLD (Eur), NOR (Eur), PER (Pac), URY (Oth)

### Q6 what the deep part adds (post-hoc reading), without 2020-21
| h | var share skip | deep | seasonal | MAE full | MAE without deep | MAE without seasonal |
|---|---|---|---|---|---|---|
| 1 | 81% | 7% | 12% | 0.431 | 0.443 | 0.466 |
| 2 | 78% | 13% | 9% | 0.565 | 0.604 | 0.602 |
| 3 | 73% | 21% | 6% | 0.675 | 0.758 | 0.703 |
| 4 | 72% | 28% | 0% | 0.752 | 0.880 | 0.752 |
deep term helps most where (MAE without deep - full, h=4, by group): {'Europe': 0.139, 'Balkans': 0.115, 'Pacific Alliance': 0.062, 'Other Latin America': 0.173}

### Q7 post-hoc Hamiltonian reading of the flows (European origins with flows, without 2020-21)
n=169; median |affinity| 0.602; median spectral gap 0.103
Spearman with |phi_flows| h=1 -0.06, h=4 -0.17; with signed phi_flows h=1 -0.09, h=4 -0.11  [|circulation affinity|]
Spearman with |phi_flows| h=1 +0.10, h=4 +0.20; with signed phi_flows h=1 +0.12, h=4 +0.12  [circulation affinity (signed)]
Spearman with |phi_flows| h=1 -0.07, h=4 -0.13; with signed phi_flows h=1 -0.04, h=4 +0.09  [dissipation (spectral gap)]
