### R1 transferability graph (h=4, MAE increase when borrowing a donor's identity)
countries 28; mean cost of a donor 0.024 pp; of an unknown identity 0.003 pp
skew (directional) share of the off-diagonal energy 0.55; gradient (donor ranking) share of the skew part 0.68, curl (cycles) 0.32
best donors (quality = minus potential): [('DEU', 0.062), ('AUT', 0.054), ('MEX', 0.049), ('NLD', 0.035), ('NOR', 0.023)] worst: [('MNE', -0.05), ('SRB', -0.062), ('GRC', -0.083)]
symmetric cost within the same country group 0.027 vs across groups 0.022
stability early vs late folds: E corr 0.37; donor quality corr 0.49
late folds, borrowing the early-fold best donor costs 0.025 pp vs unknown identity 0.006 pp (lower is better)

### R2 Shapley interaction graph between input groups (mean, pp; without 2020-21)
h=1 most redundant: [(np.str_('unemployment by education'), np.str_('labour-market flows'), -0.0105), (np.str_('own unemployment history'), np.str_('labour-market flows'), -0.0097), (np.str_('participation and employment'), np.str_('unemployment by education'), -0.0081)]
h=1 most complementary: [(np.str_('education composition'), np.str_('regime flags (break, COVID)'), 0.0052), (np.str_('education composition'), np.str_('unemployment by education'), 0.0095), (np.str_('long-term unemployment share'), np.str_('regime flags (break, COVID)'), 0.0103)]
h=4 most redundant: [(np.str_('unemployment by education'), np.str_('labour-market flows'), -0.0371), (np.str_('own unemployment history'), np.str_('labour-market flows'), -0.0273), (np.str_('youth and prime-age unemployment'), np.str_('labour-market flows'), -0.0251)]
h=4 most complementary: [(np.str_('education composition'), np.str_('unemployment by education'), 0.0182), (np.str_('participation and employment'), np.str_('labour-market flows'), 0.0215), (np.str_('long-term unemployment share'), np.str_('regime flags (break, COVID)'), 0.0301)]

### R3 stock-flow ordered Shapley, European samples (share of total |credit|, without 2020-21)
| group | symmetric h1 | flows first h1 | stocks first h1 | symmetric h4 | flows first h4 | stocks first h4 |
|---|---|---|---|---|---|---|
| own unemployment history | 6% | 5% | 6% | 9% | 7% | 9% |
| youth and prime-age unemployment | 16% | 16% | 16% | 18% | 18% | 17% |
| participation and employment | 7% | 8% | 8% | 9% | 10% | 10% |
| long-term unemployment share | 4% | 5% | 5% | 6% | 6% | 7% |
| education composition | 6% | 7% | 7% | 8% | 9% | 9% |
| unemployment by education | 19% | 18% | 18% | 24% | 23% | 22% |
| labour-market flows | 21% | 22% | 21% | 18% | 20% | 18% |
| regime flags (break, COVID) | 5% | 5% | 5% | 3% | 3% | 3% |
| country identity | 15% | 15% | 15% | 5% | 5% | 5% |

### R4 port-Hamiltonian dynamics of the attributions over consecutive origins (pooled, within country)
h=1: n=917, R2 0.53, rotation share |J|/|A| 0.28 [0.27, 0.40], R eigenvalues min +0.05 max +1.63
   largest transfers (from -> to, J): [(np.str_('own unemployment history'), np.str_('country identity'), 0.196), (np.str_('own unemployment history'), np.str_('labour-market flows'), 0.171), (np.str_('long-term unemployment share'), np.str_('youth and prime-age unemployment'), 0.156)]
h=4: n=891, R2 0.13, rotation share |J|/|A| 0.43 [0.42, 0.57], R eigenvalues min -0.02 max +0.63
   largest transfers (from -> to, J): [(np.str_('long-term unemployment share'), np.str_('unemployment by education'), 0.183), (np.str_('own unemployment history'), np.str_('youth and prime-age unemployment'), 0.101), (np.str_('youth and prime-age unemployment'), np.str_('long-term unemployment share'), 0.085)]

### R5 unemployment / long-term-share phase plane (4-quarter averages, 2000-2022, no breaks)
countries 26, quarterly pairs 1782; A = [[0.02, -0.09], [0.133, -0.106]]
rotation w (J, >0 = u leads the long-term share: counterclockwise in the (u, ltu) plane) +0.1115 [+0.0891, +0.1356]; damping (R) +0.0427 [+0.0322, +0.0544]; |w|/damping 2.61
countries with w > 0: 24/26
lag (quarters) at which u best correlates with the later long-term share: median 4, countries with lag >= 2: 24/26
network's long-term-share credit (share of |Shapley|) by phase quadrant: {'u high, ltu high': (0.051, 0.09, 330), 'u high, ltu low': (0.056, 0.06, 106), 'u low, ltu high': (0.053, 0.092, 125), 'u low, ltu low': (0.053, 0.082, 295)} (h=1, h=4, n)
