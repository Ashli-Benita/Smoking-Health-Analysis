# Management Insights Report — Smoking & Health Analysis

> **Analytical Governance & Disclaimer**  
> All insights below are computed directly from the `10,000` patient records in [Smoking_Health_Analysis_Cleaned.csv](../Dataset/Cleaned_Dataset/Smoking_Health_Analysis_Cleaned.csv) and mirrored dynamically in the Power BI DAX measures (`Key Measures`). Every finding reflects **observed associations and descriptive comparisons** across recorded data. This report is strictly exploratory and educational—it does **not** establish medical diagnoses, assess individual patient risk, or prove causal relationships.

---

## 1. Which Smoking Group Has the Highest Average Cholesterol?
- **Observed Result**: **Current Smokers** (`n = 3,015`) exhibit the highest recorded average total cholesterol at **`202.50 mg/dL`** (median `204.0 mg/dL`), compared to **`194.60 mg/dL`** (median `194.0 mg/dL`) among **Former Smokers** (`n = 2,722`) and **`194.40 mg/dL`** (median `194.0 mg/dL`) among **Never Smoked** (`n = 4,263`).
- **Descriptive Comparison**: Current Smokers record an observed average approximately **`+8.10 mg/dL` higher** than Never Smoked patients and **`+7.90 mg/dL` higher** than Former Smokers, while Former Smokers and Never Smoked cohorts show virtually identical average cholesterol levels (`0.20 mg/dL` difference).
- **Dose-Intensity Nuance**: Across the entire cohort (`n = 10,000`), `Cigarettes_Per_Day` shows a weak positive correlation with `Cholesterol` ($r = 0.0966$), largely driven by the difference between Current Smokers and non-smoking groups; within Current Smokers alone (`n = 3,015`), the linear correlation between daily cigarette count and total cholesterol is minimal ($r = 0.0208$).
- **BP Reference Comparison**: Across Blood Pressure reference classifications, the `High` BP reference group (`n = 6,049`) records an average cholesterol of `197.81 mg/dL`, compared to `195.73 mg/dL` in `Elevated` (`n = 1,451`) and `195.35 mg/dL` in `Lower Range` (`n = 2,500`).

---

## 2. How Does Smoking Status Vary Across Age Groups?
- **Patient Volume by Age Bracket**: The `70+` cohort is the largest age group (`2,288` patients, `22.88%`), followed by `18-29` (`1,774`, `17.74%`), `30-39` (`1,525`, `15.25%`), `50-59` (`1,499`, `14.99%`), `40-49` (`1,468`, `14.68%`), and `60-69` (`1,446`, `14.46%`).
- **Current Smoking Prevalence**: Current smoker proportions remain relatively stable between `28.64%` and `31.69%` across adult age bands:

| Age Group | Total Patients | Current Smokers | Current Smoker % | Former Smoker % | Never Smoked % | Avg Systolic BP (mmHg) | Avg Cholesterol (mg/dL) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **18-29** | 1,774 | 508 | 28.64% | 28.30% | 43.07% | 119.40 | 193.14 |
| **30-39** | 1,525 | 475 | 31.15% | 28.39% | 40.46% | 118.73 | 193.83 |
| **40-49** | 1,468 | 433 | 29.50% | 26.63% | 43.87% | 119.03 | 191.98 |
| **50-59** | 1,499 | 475 | **31.69%** | 27.55% | 40.76% | 125.50 | 195.21 |
| **60-69** | 1,446 | 449 | 31.05% | 25.45% | 43.50% | 127.16 | **202.84** |
| **70+** | 2,288 | **675** | 29.50% | 26.88% | 43.62% | **127.77** | 202.35 |

- **Key Demographic Observations**:
  - The **`50-59`** age group shows the highest observed current smoking rate (`31.69%`), closely followed by `30-39` (`31.15%`) and `60-69` (`31.05%`), whereas `18-29` shows the lowest (`28.64%`).
  - By absolute headcount, **`70+`** accounts for the largest number of Current Smokers (`675` patients).
  - Average Systolic BP and Cholesterol step up noticeably from age 50 onward (`118.73–119.40 mmHg` in ages 18–49 vs. `125.50–127.77 mmHg` in ages 50+; $r = 0.2305$ between Age and Systolic BP).

---

## 3. Which Region Has the Highest Observed Smoking Rate?
- **Highest Observed Rate**: **Central** has the highest observed current smoking rate at **`32.19%`** (`518` Current Smokers out of `1,609` patients), despite having the smallest overall patient volume among the five regions.
- **Regional Comparison**:

| Region | Total Patients | Share of Cohort | Current Smokers | Current Smoker Rate (%) | Avg Cholesterol (mg/dL) | Avg Systolic BP (mmHg) | Health Condition Rate (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Central** | 1,609 | 16.09% | 518 | **32.19%** | 196.99 | 123.50 | 57.43% |
| **East** | 1,746 | 17.46% | 531 | 30.41% | 196.27 | 122.63 | 56.53% |
| **North** | **2,400** | **24.00%** | **721** | 30.04% | **198.17** | 123.26 | **59.75%** |
| **West** | 2,274 | 22.74% | 672 | 29.55% | 196.59 | 123.33 | 57.30% |
| **South** | 1,971 | 19.71% | 573 | 29.07% | 196.17 | 123.22 | 57.03% |

- **Management Takeaway**: **North** carries the largest patient volume (`2,400` patients), highest absolute Current Smoker headcount (`721`), highest regional average cholesterol (`198.17 mg/dL`), and highest recorded health condition prevalence (`59.75%`), while **Central** leads in relative smoking rate (`32.19%`).

---

## 4. Which Organ Categories Have the Largest Patient Counts?
- Overall, **`7,227` patients (`72.27%`)** have a specific organ category recorded (`Lungs`, `Heart`, `Liver`, or `Kidneys`), while **`2,773` (`27.73%`)** fall under `No Recorded Organ Condition`:
  1. **Lungs**: **`2,792` patients (`27.92%`)** — largest organ category (`853` Current Smokers / `30.55%`).
  2. **No Recorded Organ Condition**: **`2,773` patients (`27.73%`)** — includes `1,237` patients with systemic metabolic/vascular conditions (`Hypertension`, `High Cholesterol`, `Type 2 Diabetes`) and `1,536` with no diagnosed condition.
  3. **Heart**: **`2,197` patients (`21.97%`)** — shows the highest organ-group average total cholesterol (`198.00 mg/dL`) and average systolic BP (`123.57 mmHg`).
  4. **Liver**: **`1,231` patients (`12.31%`)** — `45.74%` are Never Smoked (highest Never Smoked share among organ groups).
  5. **Kidneys**: **`1,007` patients (`10.07%`)**.

---

## 5. How Do Average Blood Pressure & Vital Readings Differ Across Smoking Groups?
- **Systolic BP**: **Current Smokers** record an observed average Systolic BP of **`126.02 mmHg`** (median `126.0`), which is **`+4.02 mmHg` higher** than **Never Smoked** (`122.00 mmHg`, median `122.0`) and **`+4.08 mmHg` higher** than **Former Smokers** (`121.94 mmHg`, median `122.0`).
- **Diastolic BP**: Differences across smoking cohorts are narrow—Current Smokers average **`77.63 mmHg`**, Never Smoked **`77.51 mmHg`**, and Former Smokers **`77.07 mmHg`**.
- **Resting Heart Rate**: Current Smokers show a higher recorded average resting heart rate of **`76.97 bpm`** compared to **`74.16 bpm`** (Former Smokers) and **`74.02 bpm`** (Never Smoked)—an observed difference of nearly **`+3.0 bpm`**.
- **BMI**: Averages remain closely clustered across groups (`26.60 kg/m²` Current, `26.55 kg/m²` Former, `26.46 kg/m²` Never Smoked).

---

## 6. Which Health Conditions Are Most Frequently Recorded?
- Out of `10,000` patients, **`5,772` (`57.72%`)** have a specific recorded health condition and **`4,228` (`42.28%`)** have `No Diagnosed Condition`.
- **Top Recorded Specific Conditions**:
  1. **COPD**: `717` (`7.17%` of all patients)
  2. **Reduced Lung Function**: `689` (`6.89%`)
  3. **Asthma**: `550` (`5.50%`)
  4. **Coronary Artery Disease**: `530` (`5.30%`)
  5. **Hypertension**: `494` (`4.94%`)
  6. **High Cholesterol**: `476` (`4.76%`)
  7. **Fatty Liver**: `409` (`4.09%`)
  8. **Arrhythmia**: `403` (`4.03%`)
  9. **Heart Failure**: `285` (`2.85%`)
  10. **Type 2 Diabetes**: `267` (`2.67%`)
- **Smoking Exposure Comparison**: Across `Smoking_Exposure_Level` (`Years_Smoking` tiers), recorded condition prevalence is relatively uniform—`58.41%` (`None / 0 Years`), `58.43%` (`Low / 1-9 Years`), `57.78%` (`Moderate / 10-24 Years`), and `54.76%` (`High / 25+ Years`). Notably, while respiratory conditions (`COPD`, `Reduced Lung Function`, `Asthma`) represent the three largest specific diagnoses overall, condition prevalence in this dataset does **not** monotonically increase with years of smoking alone, reinforcing why causal claims cannot be inferred from cross-sectional counts.

---

## 7. What Differences Appear Between Gender Groups?
- **Cohort Composition**: `Male` (`5,042`, `50.42%`), `Female` (`4,769`, `47.69%`), and `Other` (`189`, `1.89%` — smaller subgroup size should be considered when interpreting percentages).
- **Smoking Rates**: `Female` (`30.30%`) and `Male` (`30.23%`) exhibit virtually identical observed current smoking rates, whereas `Other` records a lower observed current smoking rate (`24.34%`) and higher Never Smoked share (`51.32%`).
- **Clinical Measurements**: Mean cholesterol (`196.85` Male vs. `196.92` Female vs. `197.25` Other mg/dL) and mean Systolic BP (`123.28` vs. `123.10` vs. `123.48` mmHg) are closely aligned across all gender groups. Mean cigarettes/day across all group members is `5.27` (Male), `5.08` (Female), and `4.20` (Other).
- **Condition Prevalence**: Recorded health condition rates are `57.30%` (Male), `58.08%` (Female), and `59.79%` (Other). Within Female patients, peak recorded condition prevalence appears in the `30-39` age bracket (`63.66%`), while Male patients peak in `60-69` (`58.90%`) and `18-29` (`58.29%`).
