# DAX Measures & Calculated Columns Reference

All measures live in the dedicated **`Key Measures`** table (`PowerBI/DAX/Key_Measures.dax` and `definition/tables/Key Measures.tmdl`). Every ratio uses `DIVIDE(..., ..., 0)` for zero-division safety, and patient counts use `DISTINCTCOUNT('Fact_PatientHealth'[Patient_ID])` to prevent duplicate overcounting.

---

## 1. Core Patient & Smoking Cohort KPIs

| Measure Name | DAX Formula Summary | Format | Baseline Cohort Value |
| :--- | :--- | :--- | ---: |
| `Total Patients` | `DISTINCTCOUNT('Fact_PatientHealth'[Patient_ID])` | `#,##0` | `10,000` |
| `Current Smokers` | `CALCULATE([Total Patients], 'Dim_Smoking_Status'[Smoking_Status] = "Current Smoker")` | `#,##0` | `3,015` |
| `Former Smokers` | `CALCULATE([Total Patients], 'Dim_Smoking_Status'[Smoking_Status] = "Former Smoker")` | `#,##0` | `2,722` |
| `Never Smokers` | `CALCULATE([Total Patients], 'Dim_Smoking_Status'[Smoking_Status] = "Never Smoked")` | `#,##0` | `4,263` |
| `Smoking Rate` | `DIVIDE([Current Smokers], [Total Patients], 0)` | `0.00%` | `30.15%` |
| `Former Smoker Rate` | `DIVIDE([Former Smokers], [Total Patients], 0)` | `0.00%` | `27.22%` |
| `Never Smoker Rate` | `DIVIDE([Never Smokers], [Total Patients], 0)` | `0.00%` | `42.63%` |

---

## 2. Demographic & Smoking Behaviour Measures

| Measure Name | DAX Formula Summary | Format | Baseline Value |
| :--- | :--- | :--- | ---: |
| `Average Age` | `AVERAGE('Fact_PatientHealth'[Age])` | `0.0` | `51.3` (`51.25` yrs) |
| `Average Cigarettes Per Day` | `AVERAGE('Fact_PatientHealth'[Cigarettes_Per_Day])` | `0.00` | `5.16` |
| `Average Cigarettes Per Day (Current Smokers)` | `CALCULATE(AVERAGE('Fact_PatientHealth'[Cigarettes_Per_Day]), 'Dim_Smoking_Status'[Smoking_Status] = "Current Smoker")` | `0.00` | `17.11` |
| `Highest Cigarettes Per Day` | `MAX('Fact_PatientHealth'[Cigarettes_Per_Day])` | `#,##0` | `45` |
| `Average Smoking Years` | `AVERAGE('Fact_PatientHealth'[Years_Smoking])` | `0.00` | `9.73` |
| `Average Smoking Years (Ever Smokers)` | `CALCULATE(AVERAGE('Fact_PatientHealth'[Years_Smoking]), 'Dim_Smoking_Status'[Smoking_Status] IN {"Current Smoker", "Former Smoker"})` | `0.00` | `16.96` |

---

## 3. Clinical & Vital Indicator Measures

| Measure Name | DAX Formula Summary | Format | Baseline Value |
| :--- | :--- | :--- | ---: |
| `Average Cholesterol` | `AVERAGE('Fact_PatientHealth'[Cholesterol])` | `0.0` | `196.9` (`196.89` mg/dL) |
| `Maximum Cholesterol` | `MAX('Fact_PatientHealth'[Cholesterol])` | `#,##0` | `329` mg/dL |
| `Minimum Cholesterol` | `MIN('Fact_PatientHealth'[Cholesterol])` | `#,##0` | `110` mg/dL |
| `Average Systolic BP` | `AVERAGE('Fact_PatientHealth'[Systolic_BP])` | `0.0` | `123.2` (`123.20` mmHg) |
| `Average Diastolic BP` | `AVERAGE('Fact_PatientHealth'[Diastolic_BP])` | `0.0` | `77.4` (`77.43` mmHg) |
| `Average BMI` | `AVERAGE('Fact_PatientHealth'[BMI])` | `0.00` | `26.53` kg/m² |
| `Average Resting Heart Rate` | `AVERAGE('Fact_PatientHealth'[Resting_Heart_Rate])` | `0.0` | `74.9` (`74.94` bpm) |

---

## 4. Organ, Health Condition & Regional Measures

| Measure Name | DAX Formula Summary | Format | Baseline Value |
| :--- | :--- | :--- | ---: |
| `Patients With Diagnosed Conditions` | `CALCULATE([Total Patients], 'Fact_PatientHealth'[Health_Condition] <> "No Diagnosed Condition")` | `#,##0` | `5,772` |
| `Patients Without Diagnosed Conditions` | `CALCULATE([Total Patients], 'Fact_PatientHealth'[Health_Condition] = "No Diagnosed Condition")` | `#,##0` | `4,228` |
| `Health Condition Percentage` | `DIVIDE([Patients With Diagnosed Conditions], [Total Patients], 0)` | `0.00%` | `57.72%` |
| `Patients With Recorded Organ` | `CALCULATE([Total Patients], 'Dim_Organ'[Diagnosed_Organ] <> "No Recorded Organ Condition")` | `#,##0` | `7,227` |
| `Organ-wise Patient Count` | `IF(ISINSCOPE('Dim_Organ'[Diagnosed_Organ]), [Total Patients], [Patients With Recorded Organ])` | `#,##0` | `7,227` (or slice count) |
| `Regional Patient Count` | `CALCULATE([Total Patients], KEEPFILTERS(VALUES('Dim_Region'[Region])))` | `#,##0` | `10,000` (total across regions) |
| `Regional Share Percentage` | `DIVIDE([Total Patients], CALCULATE([Total Patients], ALLSELECTED('Dim_Region'[Region])), 0)` | `0.00%` | `100.00%` |
| `Current Smoker Percentage by Region` | `DIVIDE(CALCULATE([Current Smokers], KEEPFILTERS(VALUES('Dim_Region'[Region]))), CALCULATE([Total Patients], KEEPFILTERS(VALUES('Dim_Region'[Region]))), 0)` | `0.00%` | `29.07%`–`32.19%` |

---

## 5. Data Quality, Conditional Formatting & Dynamic UX Measures

- `Flagged BP Records Count` (`49` baseline): Counts records where `BP_Consistency_Flag <> "Valid (Systolic > Diastolic)"`.
- `Cholesterol Alert Color`, `Systolic BP Alert Color`, `BMI Alert Color`: Return healthcare palette hex strings (`#0D9488`, `#F59E0B`, `#DC2626`, `#2563EB`) for dynamic conditional formatting on reference thresholds.
- `Dynamic Filter Indicator`: Summarizes currently active `Region`, `Gender`, `Age Group`, and `Smoking Status` slicer selections across all pages.
- `Dynamic Title - Smoking Overview`: Dynamically reflects filtered `[Total Patients]` in visual subtitle headers.
- `Executive Insight - Cholesterol Comparison`, `Executive Insight - Regional Smoking Rate`, `Executive Insight - Organ & Condition Summary`, `Executive Insight - BP & Age Summary`: Calculate insights dynamically using `ADDCOLUMNS`, `TOPN(1, ...)`, `MAXX`, and `CALCULATE` rather than hardcoded text.
- `Selected Patient Profile Card`: Displays full non-PII clinical summary when one `Patient_ID` is selected or drilled through on Page 6.

---

## 6. DAX Calculated Columns (`Fact_PatientHealth`)
Defined in `PowerBI/DAX/Calculated_Columns.dax` and embedded in `Fact_PatientHealth.tmdl`:
1. `Age_Group_Broad` & `Age_Group_Broad_Sort`: `18-29`, `30-44`, `45-59`, `60+` (Sapphire IQ Objective 2.1).
2. `BP_Risk_Category` & `BP_Risk_Sort`: `Lower Range` (`SBP < 120 && DBP < 80`), `Elevated` (`SBP <= 129 && DBP < 80`), `High` (all others) — non-diagnostic reference classification (Sapphire IQ Objective 2.2).
3. `Smoking_Exposure_Level` & `Smoking_Exposure_Sort`: `None (0 Years)`, `Low (1-9 Years)`, `Moderate (10-24 Years)`, `High (25+ Years)` based on `Years_Smoking` (Sapphire IQ Objective 4.2).
4. `Condition_Status`: `"Diagnosed Condition"` vs `"No Diagnosed Condition"` for clean legend readability.
