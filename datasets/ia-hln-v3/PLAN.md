# IA-HLN v3 · design before training

Separate local quarterly prototype. The information available for target q
is three clean linked tables q−4,…,q−2 and a complete, partial or absent
release into q−1. Unknown cells are not zero; no exact current totals,
unpublished answers or future data may enter the model. Keep C2 as the
conditional exact-margin reference, not a matched comparator.

Freeze the same 20 historical peers and splits. Use eligible masks before
2015, retaining multiplicity. Each training and validation window occurs
three times: full, a cycling historical pattern, and wholly unknown. Test
every eligible historical mask on every clean test window; then stress
later dates without retraining. Report true partial windows individually
as a distinct retrospective diagnostic; published labels are available for
the next quarter only. There is no clean-table ground truth for their gaps.
No output identifying unpublished survey counts is required.

Freeze the uncertainty box in settings.json, plus sensitivity to zero and
double slack. This is a scenario, not a statistical confidence statement.
Require nonnegative mass. For a partial release use the last clean destination
E and U counts as origin proxies; leave the I row unconstrained except by
the total. If infeasible, abstain from structural explanation and use the
statistical fallback. With no release, the observable history can forecast
but the port must abstain. Complete releases need no proxy restriction.

Train with the same fitted OLS anchor and information for all arms. Evaluate
unemployment MAE (pp), triplet coherence, actual vs masked flow sensitivity,
fallback and admissible-score width. The primary comparison is V3 vs OLS
on simulated partial 2023–25. Average over masks, countries and seeds inside
each date, never treat mask copies as independent. Prior 0.020 pp exploratory
margin and four-quarter paired bootstrap only on the 12-date evaluation.
Three later dates and five natural cases are descriptive. Compare constant
damping, diagonal-only, free dynamics, unpenalized and no-flow controls.
Do not claim the model estimates causal flows, provides error intervals for
future targets, or outperforms all controls. Retain Colombia's separate
national forecast with its existing feature set: no pseudo-linked labels.
