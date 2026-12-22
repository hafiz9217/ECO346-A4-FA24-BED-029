# ECO346 Assignment 4: food insecurity in Pakistan's districts

FA24-BED-029, Hafiz Zohaib Arshad. Language: Python. Run python code/analysis.py from the repository root.

A household is food insecure if fies_raw >= 4. Households with missing fies_raw are left out of shares. Weights: hhweight. Maps use UTM zone 42N (EPSG:32642).

## 1. District shares and the join
Map units with a value: 126 of 133. Districts with fewer than 50 households: 7. The script writes all 126 shares and counts to figures/district_results.csv.

## 2. Two classifications
![Two classifications](figures/q2_two_classifications.svg)

| Scheme | Minimum | Upper breaks (%) |
|---|---|---|
| Quantile | 0.66 | 6.37, 9.72, 14.33, 21.06, 58.78 |
| Fisher-Jenks | 0.66 | 7.49, 14.80, 23.03, 31.97, 58.78 |

## 3. Province against district
![Provinces and districts](figures/q3_province_district.svg)

| Province | Share (%) |
|---|---|
| Khyber Pakhtunkhwa | 9.0 |
| Punjab (with Islamabad) | 12.7 |
| Sindh | 13.8 |
| Balochistan | 20.9 |

## 4. Focus district: Swat (k = 29, code 129)
Share 11.8%, 132 households (131 with a FIES score). Class 3 under quantile breaks, class 2 under Fisher-Jenks.

## 5. Redesign
![Redesign](figures/q5_redesign.svg)
