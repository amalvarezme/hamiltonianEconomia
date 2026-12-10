# Country-wise notebook adaptation — exploratory results

Source SHA-256: `e232f98832fe858f2b0a7244a9dc65f63cb351d02bba95ac461da9437ea6fe91`. 9 independent monthly country series,
observed unemployment (%) as the target; publication vintages unverified.
This is **not a numerical replication** of the original Colombia workbook or
a historical real-time backtest, causal estimate or approved experiment.

## Coverage

| Country | Observed target months | Missing target months | Panel period (including missing labels) |
| --- | ---: | ---: | --- |
| ALB — Albania | 228 | 15 | 2005-01–2025-03 |
| BIH — Bosnia y Herzegovina | 78 | 165 | 2005-01–2025-03 |
| CHL — Chile | 241 | 2 | 2005-01–2025-03 |
| COL — Colombia | 235 | 8 | 2005-01–2025-03 |
| MEX — México | 243 | 0 | 2005-01–2025-03 |
| MKD — Macedonia del Norte | 240 | 3 | 2005-01–2025-03 |
| MNE — Montenegro | 168 | 75 | 2005-01–2025-03 |
| PER — Perú | 240 | 3 | 2005-01–2025-03 |
| SRB — Serbia | 168 | 75 | 2005-01–2025-03 |

## Held-out predictions

Each row uses its own country's past observed training targets and train-only scaling.
Metrics are unemployment percentage points except MAPE (%) and dimensionless R².
Values from countries, time windows or horizons are not pooled or ranked.

| Country | Window | Model | Folds | MAE | MSE | RMSE | MAPE (%) | R² |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ALB | 3_expanding | persistence | 15 | 0.2866 | 0.1415 | 0.3762 | 2.1671 | 0.9662 |
| ALB | 3_expanding | ridge | 15 | 0.5371 | 0.7016 | 0.8376 | 4.0808 | 0.8324 |
| ALB | 3_expanding | gp | 15 | 0.6421 | 1.2311 | 1.1096 | 4.5059 | 0.7059 |
| ALB | 3_sliding | persistence | 15 | 0.2866 | 0.1415 | 0.3762 | 2.1671 | 0.9662 |
| ALB | 3_sliding | ridge | 15 | 0.5698 | 0.7250 | 0.8515 | 4.3604 | 0.8268 |
| ALB | 3_sliding | gp | 15 | 0.8904 | 1.7479 | 1.3221 | 6.7327 | 0.5825 |
| ALB | 12_expanding | persistence | 13 | 1.0088 | 2.3871 | 1.5450 | 7.1413 | 0.4765 |
| ALB | 12_expanding | ridge | 13 | 1.9437 | 5.9795 | 2.4453 | 14.1344 | -0.3112 |
| ALB | 12_expanding | gp | 13 | 1.8151 | 4.6089 | 2.1468 | 13.8719 | -0.0107 |
| ALB | 12_sliding | persistence | 13 | 1.0088 | 2.3871 | 1.5450 | 7.1413 | 0.4765 |
| ALB | 12_sliding | ridge | 13 | 1.8685 | 5.4465 | 2.3338 | 13.5165 | -0.1944 |
| ALB | 12_sliding | gp | 13 | 1.9936 | 5.4619 | 2.3371 | 15.4193 | -0.1977 |
| BIH | 3_expanding | persistence | 2 | 0.1190 | 0.0148 | 0.1216 | 1.0641 | 0.9513 |
| BIH | 3_expanding | ridge | 2 | 12.0540 | 159.1334 | 12.6148 | 105.0969 | -523.1530 |
| BIH | 3_expanding | gp | 2 | 17.9451 | 324.8226 | 18.0228 | 158.1253 | -1068.8997 |
| BIH | 3_sliding | persistence | 2 | 0.1190 | 0.0148 | 0.1216 | 1.0641 | 0.9513 |
| BIH | 3_sliding | ridge | 2 | 12.0540 | 159.1334 | 12.6148 | 105.0969 | -523.1530 |
| BIH | 3_sliding | gp | 2 | 17.9451 | 324.8226 | 18.0228 | 158.1253 | -1068.8997 |
| BIH | 12_expanding | persistence | 1 | 0.6780 | 0.4597 | 0.6780 | 6.2356 | n/a |
| BIH | 12_expanding | ridge | 1 | 5.2209 | 27.2578 | 5.2209 | 48.0172 | n/a |
| BIH | 12_expanding | gp | 1 | 16.2872 | 265.2730 | 16.2872 | 149.7949 | n/a |
| BIH | 12_sliding | persistence | 1 | 0.6780 | 0.4597 | 0.6780 | 6.2356 | n/a |
| BIH | 12_sliding | ridge | 1 | 5.2209 | 27.2578 | 5.2209 | 48.0172 | n/a |
| BIH | 12_sliding | gp | 1 | 16.2872 | 265.2730 | 16.2872 | 149.7949 | n/a |
| CHL | 3_expanding | persistence | 16 | 0.6780 | 0.7066 | 0.8406 | 8.6804 | 0.4903 |
| CHL | 3_expanding | ridge | 16 | 0.6577 | 0.6144 | 0.7839 | 8.6986 | 0.5568 |
| CHL | 3_expanding | gp | 16 | 0.6840 | 0.9953 | 0.9977 | 9.0053 | 0.2821 |
| CHL | 3_sliding | persistence | 16 | 0.6780 | 0.7066 | 0.8406 | 8.6804 | 0.4903 |
| CHL | 3_sliding | ridge | 16 | 0.7562 | 1.1359 | 1.0658 | 9.5892 | 0.1807 |
| CHL | 3_sliding | gp | 16 | 0.7391 | 1.1313 | 1.0636 | 9.5985 | 0.1840 |
| CHL | 12_expanding | persistence | 14 | 0.9919 | 2.6393 | 1.6246 | 10.7193 | -0.1743 |
| CHL | 12_expanding | ridge | 14 | 2.0873 | 11.2008 | 3.3468 | 26.5791 | -3.9837 |
| CHL | 12_expanding | gp | 14 | 1.0785 | 2.5563 | 1.5988 | 12.2372 | -0.1374 |
| CHL | 12_sliding | persistence | 14 | 0.9919 | 2.6393 | 1.6246 | 10.7193 | -0.1743 |
| CHL | 12_sliding | ridge | 14 | 3.6241 | 23.3451 | 4.8317 | 44.2031 | -9.3872 |
| CHL | 12_sliding | gp | 14 | 1.0921 | 2.7841 | 1.6686 | 12.3161 | -0.2388 |
| COL | 3_expanding | persistence | 15 | 1.1274 | 1.8146 | 1.3471 | 12.6408 | 0.4035 |
| COL | 3_expanding | ridge | 15 | 1.2969 | 2.5172 | 1.5866 | 14.5708 | 0.1725 |
| COL | 3_expanding | gp | 15 | 1.7227 | 3.3091 | 1.8191 | 19.8421 | -0.0878 |
| COL | 3_sliding | persistence | 15 | 1.1274 | 1.8146 | 1.3471 | 12.6408 | 0.4035 |
| COL | 3_sliding | ridge | 15 | 1.4388 | 2.5710 | 1.6034 | 16.5474 | 0.1548 |
| COL | 3_sliding | gp | 15 | 1.7241 | 3.4729 | 1.8636 | 19.6785 | -0.1417 |
| COL | 12_expanding | persistence | 12 | 1.9739 | 12.0613 | 3.4729 | 14.6165 | -0.1632 |
| COL | 12_expanding | ridge | 12 | 2.7953 | 22.4445 | 4.7376 | 21.8123 | -1.1646 |
| COL | 12_expanding | gp | 12 | 2.0904 | 11.6283 | 3.4100 | 16.3180 | -0.1214 |
| COL | 12_sliding | persistence | 12 | 1.9739 | 12.0613 | 3.4729 | 14.6165 | -0.1632 |
| COL | 12_sliding | ridge | 12 | 3.6891 | 31.7904 | 5.6383 | 30.5642 | -2.0659 |
| COL | 12_sliding | gp | 12 | 2.2174 | 13.1166 | 3.6217 | 17.2023 | -0.2650 |
| MEX | 3_expanding | persistence | 16 | 0.5056 | 0.3178 | 0.5637 | 12.9651 | 0.5680 |
| MEX | 3_expanding | ridge | 16 | 0.5340 | 0.4182 | 0.6467 | 13.8736 | 0.4316 |
| MEX | 3_expanding | gp | 16 | 0.5389 | 0.4198 | 0.6479 | 14.8490 | 0.4293 |
| MEX | 3_sliding | persistence | 16 | 0.5056 | 0.3178 | 0.5637 | 12.9651 | 0.5680 |
| MEX | 3_sliding | ridge | 16 | 0.5792 | 0.6779 | 0.8234 | 14.4116 | 0.0785 |
| MEX | 3_sliding | gp | 16 | 0.5719 | 0.4414 | 0.6644 | 15.5454 | 0.4000 |
| MEX | 12_expanding | persistence | 14 | 0.4359 | 0.3109 | 0.5576 | 11.2556 | 0.5355 |
| MEX | 12_expanding | ridge | 14 | 0.8125 | 1.2099 | 1.1000 | 20.5258 | -0.8076 |
| MEX | 12_expanding | gp | 14 | 0.7527 | 0.7490 | 0.8654 | 21.8195 | -0.1190 |
| MEX | 12_sliding | persistence | 14 | 0.4359 | 0.3109 | 0.5576 | 11.2556 | 0.5355 |
| MEX | 12_sliding | ridge | 14 | 0.8619 | 1.3140 | 1.1463 | 22.0766 | -0.9631 |
| MEX | 12_sliding | gp | 14 | 0.7272 | 0.6812 | 0.8253 | 20.5066 | -0.0177 |
| MKD | 3_expanding | persistence | 16 | 0.5634 | 0.5007 | 0.7076 | 2.4273 | 0.9905 |
| MKD | 3_expanding | ridge | 16 | 0.5782 | 0.5731 | 0.7570 | 2.3803 | 0.9892 |
| MKD | 3_expanding | gp | 16 | 2.4410 | 7.5723 | 2.7518 | 12.7603 | 0.8569 |
| MKD | 3_sliding | persistence | 16 | 0.5634 | 0.5007 | 0.7076 | 2.4273 | 0.9905 |
| MKD | 3_sliding | ridge | 16 | 0.8178 | 0.8642 | 0.9296 | 3.8058 | 0.9837 |
| MKD | 3_sliding | gp | 16 | 2.4426 | 7.7074 | 2.7762 | 12.9252 | 0.8543 |
| MKD | 12_expanding | persistence | 14 | 1.4287 | 2.8818 | 1.6976 | 7.2216 | 0.9341 |
| MKD | 12_expanding | ridge | 14 | 1.6736 | 8.1756 | 2.8593 | 7.1398 | 0.8130 |
| MKD | 12_expanding | gp | 14 | 7.5931 | 68.7324 | 8.2905 | 42.1277 | -0.5721 |
| MKD | 12_sliding | persistence | 14 | 1.4287 | 2.8818 | 1.6976 | 7.2216 | 0.9341 |
| MKD | 12_sliding | ridge | 14 | 2.0675 | 9.4854 | 3.0798 | 9.6982 | 0.7830 |
| MKD | 12_sliding | gp | 14 | 6.3384 | 44.7894 | 6.6925 | 34.1829 | -0.0245 |
| MNE | 3_expanding | persistence | 9 | 1.1871 | 1.8679 | 1.3667 | 6.8783 | 0.6090 |
| MNE | 3_expanding | ridge | 9 | 1.0046 | 1.3527 | 1.1630 | 6.1241 | 0.7168 |
| MNE | 3_expanding | gp | 9 | 1.7869 | 3.8655 | 1.9661 | 10.7857 | 0.1908 |
| MNE | 3_sliding | persistence | 9 | 1.1871 | 1.8679 | 1.3667 | 6.8783 | 0.6090 |
| MNE | 3_sliding | ridge | 9 | 1.1046 | 1.5376 | 1.2400 | 6.8694 | 0.6781 |
| MNE | 3_sliding | gp | 9 | 1.6339 | 3.3997 | 1.8438 | 9.6470 | 0.2883 |
| MNE | 12_expanding | persistence | 8 | 1.2555 | 2.3497 | 1.5329 | 8.3854 | -0.2800 |
| MNE | 12_expanding | ridge | 8 | 2.2240 | 10.6737 | 3.2671 | 15.6079 | -4.8145 |
| MNE | 12_expanding | gp | 8 | 2.9996 | 10.6371 | 3.2615 | 20.5846 | -4.7946 |
| MNE | 12_sliding | persistence | 8 | 1.2555 | 2.3497 | 1.5329 | 8.3854 | -0.2800 |
| MNE | 12_sliding | ridge | 8 | 2.4794 | 13.6388 | 3.6931 | 17.2849 | -6.4297 |
| MNE | 12_sliding | gp | 8 | 2.8923 | 9.8470 | 3.1380 | 19.8011 | -4.3641 |
| PER | 3_expanding | persistence | 14 | 0.4389 | 0.3491 | 0.5908 | 7.9876 | 0.5759 |
| PER | 3_expanding | ridge | 14 | 0.7626 | 1.0954 | 1.0466 | 14.1766 | -0.3308 |
| PER | 3_expanding | gp | 14 | 1.3271 | 2.5504 | 1.5970 | 26.0278 | -2.0986 |
| PER | 3_sliding | persistence | 14 | 0.4389 | 0.3491 | 0.5908 | 7.9876 | 0.5759 |
| PER | 3_sliding | ridge | 14 | 0.9930 | 1.7005 | 1.3040 | 19.1666 | -1.0659 |
| PER | 3_sliding | gp | 14 | 1.0880 | 1.7972 | 1.3406 | 21.2173 | -1.1835 |
| PER | 12_expanding | persistence | 13 | 0.9011 | 1.7719 | 1.3311 | 17.0551 | -0.3702 |
| PER | 12_expanding | ridge | 13 | 1.3085 | 2.8857 | 1.6987 | 24.1423 | -1.2314 |
| PER | 12_expanding | gp | 13 | 1.4412 | 2.9565 | 1.7195 | 28.1705 | -1.2862 |
| PER | 12_sliding | persistence | 13 | 0.9011 | 1.7719 | 1.3311 | 17.0551 | -0.3702 |
| PER | 12_sliding | ridge | 13 | 1.1407 | 2.0997 | 1.4490 | 20.9963 | -0.6237 |
| PER | 12_sliding | gp | 13 | 1.2226 | 2.3120 | 1.5205 | 23.7245 | -0.7878 |
| SRB | 3_expanding | persistence | 7 | 0.6449 | 0.6336 | 0.7960 | 6.5675 | 0.7720 |
| SRB | 3_expanding | ridge | 7 | 0.9675 | 1.2681 | 1.1261 | 10.5353 | 0.5437 |
| SRB | 3_expanding | gp | 7 | 2.4279 | 6.5579 | 2.5608 | 26.0964 | -1.3598 |
| SRB | 3_sliding | persistence | 7 | 0.6449 | 0.6336 | 0.7960 | 6.5675 | 0.7720 |
| SRB | 3_sliding | ridge | 7 | 1.0645 | 1.4659 | 1.2107 | 11.8266 | 0.4725 |
| SRB | 3_sliding | gp | 7 | 2.4645 | 6.7003 | 2.5885 | 26.5520 | -1.4110 |
| SRB | 12_expanding | persistence | 5 | 1.8726 | 4.3398 | 2.0832 | 23.8878 | -2.9437 |
| SRB | 12_expanding | ridge | 5 | 3.7059 | 16.1898 | 4.0237 | 47.9159 | -13.7124 |
| SRB | 12_expanding | gp | 5 | 5.0131 | 26.6048 | 5.1580 | 65.5105 | -23.1769 |
| SRB | 12_sliding | persistence | 5 | 1.8726 | 4.3398 | 2.0832 | 23.8878 | -2.9437 |
| SRB | 12_sliding | ridge | 5 | 3.8031 | 17.3600 | 4.1665 | 49.3734 | -14.7758 |
| SRB | 12_sliding | gp | 5 | 4.9607 | 26.0728 | 5.1062 | 64.7237 | -22.6934 |

MAPE excludes zero-valued observed targets; per-model `mape_n` is stored in the
local JSON report. R² is unavailable with fewer than two held-out predictions.
BIH has few test folds; one-fold 12-month R² is not estimable.

## Unsupervised diagnostic

Where computed, SVD and UMAP embeddings fit only complete rows through the first eligible
forecast origin of each country. Their silhouette scores and neighborhood
feature relevance are descriptive, not predictive model metrics or causal effects.
The original affine local biplot and its historical labels are not reproduced.

## Differences from the three source notebooks

- `Supervised_Approach_Generate_Data.ipynb`: only persistence, ridge and a
  fixed-RBF GP are run; ARIMA/SARIMA, KRR, KNN, tuned GP, linear/Lasso/
  Elastic/SGD/Bayesian ridge, RF and SVR grids are **not** run here.
- `Supervised_Approach_Generate_Plots.ipynb`: its Google Drive `datos.xlsx`,
  `/content` Excel prediction/parameter files, non-temporal 5/10-fold GP
  grid and parameter PDFs are absent; the new figures use measured local JSON.
- `Unsupervised_Approach.ipynb`: local affine biplots, old `Terms` groups
  and published cluster labels are not transferable to these country series.
- The original seven covariates lack full equivalents (real tax receipts, VAT,
  economic-monitoring index). Missing targets are omitted, not invented.
  Data vintages and redistribution rights are unverified; do not publish the CSV.
