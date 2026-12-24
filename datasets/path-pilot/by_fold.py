"""Post hoc: path and one-quarter error by fold, and with the origins whose targets touch 2020 Q2 to 2021 Q1 left out."""
import sys
import numpy as np
sys.argv = [sys.argv[0], sys.argv[1], "none"]
exec(open(__file__.replace("by_fold", "read")).read())
P, y = load(2012, 2022)
E = errors(P, y, 4 * 2022 + 3)
names = ["psanh", "ridge-line+SARIMA", "psanh+SARIMA", "SARIMA", "Ridge", "Gradient boosting", "LSTNet"]
flag = set(range(2020 * 4 + 1, 2021 * 4 + 1))
for v, span in (("path", 4), ("one", 1)):
    ks = sorted(set.intersection(*[set(E[v][a]) for a in names]))
    print(v, "| fold | n |", " | ".join(names))
    sets = [(str(f), [k for k in ks if (k[1] + 1) // 4 == f]) for f in range(2012, 2023)]
    calm = [k for k in ks if not flag & set(range(k[1] + 1, k[1] + 1 + span))]
    sets += [("all", ks), ("no pandemic target", calm), ("2019 to 2022, no pandemic target", [k for k in calm if (k[1] + 1) // 4 >= 2019])]
    for n, s in sets:
        if s:
            print(n, len(s), " ".join(f"{np.mean([E[v][a][k] for k in s]):.3f}" for a in names))
    for base in ("psanh", "SARIMA", "LSTNet", "Ridge", "Gradient boosting"):
        for a in ("psanh", "ridge-line+SARIMA"):
            if a != base:
                r = paired({k: E[v][a][k] for k in calm}, {k: E[v][base][k] for k in calm})
                print(f"  no pandemic target: {a} - {base} {r['a'] - r['b']:+.3f} [{r['lo']:+.3f},{r['hi']:+.3f}] p {r['p']:.3f} better {r['better']}/{r['of']}")
