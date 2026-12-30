# Data Cleaning & Quality Audit Report

## 1. Executive Audit Summary
A comprehensive 10-point data quality audit was conducted on the raw patient dataset (`Dataset/Original_Dataset/Smoking_Health_Analysis.csv`) using `Scripts/clean_and_audit.py`. The raw file remains **100% preserved and unmodified** (`SHA-256` verified), while a cleaned, standardized, and audit-annotated dataset (`Dataset/Cleaned_Dataset/Smoking_Health_Analysis_Cleaned.csv`) was generated alongside `audit_metrics_summary.json`.

| Audit Metric | Observed Result | Governance Action |
| :--- | :--- | :--- |
| **Original Record Count** | **10,000** rows (15 columns, `1,020,909` bytes) | Preserved unmodified in `Dataset/Original_Dataset/` |
| **Final Cleaned Record Count** | **10,000** rows (zero silent deletions) | Preserved all 10,000 patients (`PT00001`–`PT10000`) |
| **Duplicate `Patient_ID` Values** | **0** (100% unique contiguous IDs) | Deduplication guard retained in Power Query (`Table.Distinct`) |
| **Exact Full-Row Duplicates** | **0** | Verified clean |
| **Missing, Blank, or Null-like Strings** | **0** across all 15 columns | Whitespace trim & empty-ID guard retained in Power Query |
| **Date Parsing (`Diagnosis_Date`)** | **10,000 / 10,000** valid `YYYY-MM-DD` (`2021-01-01` to `2026-09-30`) | Cast to strict Power BI `Date` type (`en-US`) |
| **Blood Pressure Consistency (`Systolic <= Diastolic`)** | **49 records** (`38` Systolic < Diastolic; `11` Systolic = Diastolic) | **Retained without modification**; transparently flagged in `BP_Consistency_Flag` |
| **Statistical IQR Outliers (Retained)** | **410** records flagged across vitals & subgroup smoking metrics | Retained all legitimate/source records with `Vital_IQR_Outlier_Fields` |

- **Source File SHA-256**: Verified identical copy between downloaded original and `Dataset/Original_Dataset/Smoking_Health_Analysis.csv`.

---

## 2. Step-by-Step Cleaning & Validation Findings (10 Requirements)

### 2.1 Check Duplicate `Patient_ID` Values
- Checked raw, whitespace-trimmed, and uppercase-normalized `Patient_ID` values.
- Confirmed **0 duplicate `Patient_ID`s** and **0 exact duplicate rows**.
- Verified all IDs strictly match `^PT\d{5}$` sequentially from `PT00001` through `PT10000`.

### 2.2 Identify Missing and Blank Values
- Audited every field for empty strings (`""`), whitespace-only strings, leading/trailing spaces, and literal placeholders (`null`, `na`, `n/a`, `nan`, `none`, `unknown`, `-`).
- **Result**: `0` missing, `0` whitespace-only, `0` leading/trailing whitespace issues, and `0` null-like string literals across all `150,000` cell values (`10,000 × 15`).

### 2.3 Validate Data Types
- Confirmed integer-only values (`% 1 == 0`) for `Age`, `Cigarettes_Per_Day`, `Years_Smoking`, `Total_Cholesterol_mg_dL`, `Systolic_BP_mmHg`, `Diastolic_BP_mmHg`, and `Resting_Heart_Rate_bpm`.
- Confirmed `BMI` is floating-point numeric with a maximum precision of 1 decimal place (`16.0`–`45.8`).

### 2.4 Convert `Diagnosis_Date` into Proper Date Format
- Verified 100% of `Diagnosis_Date` strings follow ISO `YYYY-MM-DD` (`2021-01-01` to `2026-09-30`), with 0 unparseable dates.
- **Temporal Coverage Note**: Years `2021`–`2025` cover full 12-month periods (`1,763`, `1,705`, `1,816`, `1,742`, `1,681` records respectively), whereas `2026` covers `2026-01-01` through `2026-09-30` (`1,293` records—a 9-month partial year). `Dim_Date` includes `Year_Coverage_Note` so management interprets the 2026 drop accurately.

### 2.5 Check Invalid Numerical Values
- Checked all numerical fields for negatives (`< 0`), implausible zeros, and physiological anomalies:
  - `Age`: `18`–`85` (0 invalid)
  - `Total_Cholesterol_mg_dL`: `110`–`329` mg/dL (0 invalid)
  - `Systolic_BP_mmHg`: `85`–`186` mmHg (0 negative/zero)
  - `Diastolic_BP_mmHg`: `50`–`124` mmHg (0 negative/zero)
  - `BMI`: `16.0`–`45.8` kg/m² (0 invalid)
  - `Resting_Heart_Rate_bpm`: `45`–`118` bpm (0 invalid)
- **Cross-Field Clinical Consistency Anomaly (`Systolic_BP <= Diastolic_BP`)**:
  - Detected **49 records (`0.49%`)** where `Systolic_BP_mmHg <= Diastolic_BP_mmHg` (`38` strictly lower, e.g., `PT00387`: `85/89`, `PT00591`: `93/109`; `11` equal, e.g., `PT00045`: `97/97`, `PT00393`: `85/85`).
  - Range within flagged rows: Systolic `85`–`119` mmHg, Diastolic `85`–`124` mmHg.
  - **Justification for Retention**: Per project governance (*never silently remove records or alter actual measurements without clinical chart verification*), all 49 records were **retained verbatim** and tagged in `BP_Consistency_Flag` and `Data_Quality_Status = "Review: BP Consistency Flag"`, enabling analysts to filter or inspect them on Page 6.

### 2.6 Validate Smoking Status Categories
- Confirmed exactly 3 clean categories with zero casing or spelling variants:
  - `Never Smoked`: `4,263` (`42.63%`)
  - `Current Smoker`: `3,015` (`30.15%`)
  - `Former Smoker`: `2,722` (`27.22%`)

### 2.7 Check Gender & Region Consistency
- `Gender`: 3 consistent categories — `Male` (`5,042`), `Female` (`4,769`), `Other` (`189`).
- `Region`: 5 consistent categories — `North` (`2,400`), `West` (`2,274`), `South` (`1,971`), `East` (`1,746`), `Central` (`1,609`).

### 2.8 Identify Inconsistent Smoking-Related Values
- `Never Smoked` (`4,263`): `0` have `Cigarettes_Per_Day > 0`, `0` have `Years_Smoking > 0` (100% consistent).
- `Current Smoker` (`3,015`): `0` have `Cigarettes_Per_Day <= 0`, `0` have `Years_Smoking <= 0` (100% consistent). Note: `107` Current Smokers sit exactly at the maximum value `45` cigarettes/day, suggesting source data capping/winsorization at 45.
- `Former Smoker` (`2,722`): All `2,722` have `Cigarettes_Per_Day = 0` and `Years_Smoking > 0` (`1`–`49` years). Because `Cigarettes_Per_Day` records *current* daily consumption, former smokers' historical intensity is unrecorded; therefore `Smoking_Exposure_Level` uses `Years_Smoking`.
- `Age - Years_Smoking` plausibility: Minimum gap across all `5,737` ever-smokers is `16` years (maximum `84`), with `0` records showing smoking duration exceeding `Age - 15` (`596` records reflect initiation age `16` or `17`).

### 2.9 Identify Outliers Without Deleting Legitimate Patient Records
Using Tukey's $1.5 \times \text{IQR}$ method (cohort-wide for clinical vitals, and subgroup-aware for zero-inflated smoking metrics):

| Metric | Q1 | Q3 | IQR | Lower Bound | Upper Bound | Below | Above | Total Flagged | Action Taken |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `Total_Cholesterol_mg_dL` | 175.0 | 219.0 | 44.0 | 109.0 | 285.0 | 0 | 32 | **32** | Retained & Flagged |
| `Systolic_BP_mmHg` | 113.0 | 134.0 | 21.0 | 81.5 | 165.5 | 0 | 38 | **38** | Retained & Flagged |
| `Diastolic_BP_mmHg` | 71.0 | 84.0 | 13.0 | 51.5 | 103.5 | 53 | 44 | **97** | Retained & Flagged |
| `BMI` | 23.2 | 29.8 | 6.6 | 13.3 | 39.7 | 0 | 35 | **35** | Retained & Flagged |
| `Resting_Heart_Rate_bpm` | 68.0 | 82.0 | 14.0 | 47.0 | 103.0 | 45 | 63 | **108** | Retained & Flagged |
| `Cigarettes_Per_Day` *(Current Smokers, n=3,015)* | 9.0 | 23.0 | 14.0 | -12.0 | 44.0 | 0 | 107 | **107** | Retained & Flagged |
| `Years_Smoking` *(Ever Smokers, n=5,737)* | 6.0 | 26.0 | 20.0 | -24.0 | 56.0 | 0 | 0 | **0** | N/A |

- In total, **410** unique patient records carry at least one statistical IQR flag (`407` with valid BP consistency + `3` overlapping with the `49` BP consistency flags), while **`9,544`** records pass all checks cleanly with zero flags.
- Note on `Diagnosed_Organ` vs. `Health_Condition` relationship: `2,692` patients have a specific `Diagnosed_Organ` recorded (`Heart`: 979, `Lungs`: 836, `Liver`: 462, `Kidneys`: 415) with `Health_Condition = "No Diagnosed Condition"`, while `1,237` patients have `Diagnosed_Organ = "No Recorded Organ Condition"` alongside systemic conditions (`Hypertension`: 494, `High Cholesterol`: 476, `Type 2 Diabetes`: 267). Both fields are preserved accurately, explaining why Patients with Recorded Organ (`7,227`) differs from Patients with Diagnosed Condition (`5,772`).

### 2.10 Preserve Original & Generate Cleaned Dataset
- **Original**: [Smoking_Health_Analysis.csv](../Dataset/Original_Dataset/Smoking_Health_Analysis.csv) (`10,000` rows, `15` columns)
- **Cleaned**: [Smoking_Health_Analysis_Cleaned.csv](../Dataset/Cleaned_Dataset/Smoking_Health_Analysis_Cleaned.csv) (`10,000` rows, `39` columns including non-destructive quality flags and categorical bands)
- **Reproducible Power Query M Script**: [01_Raw_Audit_And_Clean.pq](../PowerBI/PowerQuery/01_Raw_Audit_And_Clean.pq) and [02_Fact_PatientHealth.pq](../PowerBI/PowerQuery/02_Fact_PatientHealth.pq)
