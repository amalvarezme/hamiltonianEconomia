### R1 transferability graph (h=4, MAE increase when borrowing a donor's identity)
countries 28; mean cost of a donor 0.014 pp; of an unknown identity -0.003 pp
skew (directional) share of the off-diagonal energy 0.61; gradient (donor ranking) share of the skew part 0.68, curl (cycles) 0.32
best donors (quality = minus potential): [('DEU', 0.059), ('MEX', 0.045), ('TUR', 0.038), ('AUT', 0.031), ('BEL', 0.023)] worst: [('CHL', -0.046), ('GRC', -0.079), ('SRB', -0.082)]
symmetric cost within the same country group 0.021 vs across groups 0.007
stability early vs late folds: E corr 0.27; donor quality corr 0.26
late folds, borrowing the early-fold best donor costs -0.013 pp vs unknown identity -0.000 pp (lower is better)

### R2 Shapley interaction graph between input groups (mean, pp; without 2020-21)
h=1 most redundant: [(np.str_('unemployment by education'), np.str_('labour-market flows'), -0.0179), (np.str_('long-term unemployment share'), np.str_('education composition'), -0.01), (np.str_('own unemployment history'), np.str_('youth and prime-age unemployment'), -0.0063)]
h=1 most complementary: [(np.str_('youth and prime-age unemployment'), np.str_('unemployment by education'), 0.0018), (np.str_('education composition'), np.str_('unemployment by education'), 0.0019), (np.str_('long-term unemployment share'), np.str_('unemployment by education'), 0.0052)]
h=4 most redundant: [(np.str_('unemployment by education'), np.str_('labour-market flows'), -0.0496), (np.str_('long-term unemployment share'), np.str_('education composition'), -0.0261), (np.str_('youth and prime-age unemployment'), np.str_('education composition'), -0.0237)]
h=4 most complementary: [(np.str_('youth and prime-age unemployment'), np.str_('unemployment by education'), 0.0104), (np.str_('education composition'), np.str_('unemployment by education'), 0.011), (np.str_('long-term unemployment share'), np.str_('unemployment by education'), 0.0183)]

### R3 stock-flow ordered Shapley, European samples (share of total |credit|, without 2020-21)
| group | symmetric h1 | flows first h1 | stocks first h1 | symmetric h4 | flows first h4 | stocks first h4 |
|---|---|---|---|---|---|---|
| own unemployment history | 5% | 4% | 5% | 8% | 7% | 8% |
| youth and prime-age unemployment | 15% | 15% | 14% | 18% | 19% | 18% |
| participation and employment | 7% | 7% | 9% | 10% | 10% | 12% |
| long-term unemployment share | 4% | 4% | 4% | 7% | 7% | 6% |
| education composition | 7% | 8% | 8% | 7% | 8% | 8% |
| unemployment by education | 18% | 18% | 18% | 25% | 25% | 24% |
| labour-market flows | 19% | 19% | 18% | 20% | 20% | 19% |
| regime flags (break, COVID) | 1% | 1% | 1% | 0% | 0% | 0% |
| country identity | 24% | 23% | 23% | 5% | 5% | 5% |

### R4 port-Hamiltonian dynamics of the attributions over consecutive origins (pooled, within country)
h=1: n=917, R2 0.61, rotation share |J|/|A| 0.30 [0.29, 0.45], R eigenvalues min +0.02 max +1.60
   largest transfers (from -> to, J): [(np.str_('own unemployment history'), np.str_('country identity'), 0.332), (np.str_('regime flags (break, COVID)'), np.str_('labour-market flows'), 0.245), (np.str_('regime flags (break, COVID)'), np.str_('long-term unemployment share'), 0.175)]
h=4: n=891, R2 0.12, rotation share |J|/|A| 0.51 [0.46, 0.65], R eigenvalues min -0.16 max +0.56
   largest transfers (from -> to, J): [(np.str_('own unemployment history'), np.str_('unemployment by education'), 0.222), (np.str_('youth and prime-age unemployment'), np.str_('regime flags (break, COVID)'), 0.142), (np.str_('regime flags (break, COVID)'), np.str_('unemployment by education'), 0.141)]

### R5 unemployment / long-term-share phase plane (4-quarter averages, 2000-2022, no breaks)
countries 26, quarterly pairs 1782; A = [[0.02, -0.09], [0.133, -0.106]]
rotation w (J, >0 = u leads the long-term share: counterclockwise in the (u, ltu) plane) +0.1115 [+0.0891, +0.1356]; damping (R) +0.0427 [+0.0322, +0.0544]; |w|/damping 2.61
countries with w > 0: 24/26
lag (quarters) at which u best correlates with the later long-term share: median 4, countries with lag >= 2: 24/26
network's long-term-share credit (share of |Shapley|) by phase quadrant: {'u high, ltu high': (0.045, 0.094, 330), 'u high, ltu low': (0.047, 0.08, 106), 'u low, ltu high': (0.037, 0.086, 125), 'u low, ltu low': (0.046, 0.084, 295)} (h=1, h=4, n)
