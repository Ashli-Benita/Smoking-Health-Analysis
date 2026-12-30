# Data Dictionary — Smoking & Health Analysis

## 1. Original Source Fields (`Smoking_Health_Analysis.csv`)
All 15 fields from `Dataset/Original_Dataset/Smoking_Health_Analysis.csv` (`10,000` rows):

| Original Column | Star Schema Column (`Fact_PatientHealth`) | Data Type | Unit / Domain | Description & Observed Values |
| :--- | :--- | :--- | :--- | :--- |
| `Patient_ID` | `Patient_ID` | Text (Key) | `PT00001`–`PT10000` | Unique de-identified patient identifier (`10,000` distinct values, 0 duplicates). |
| `Age` | `Age` | Whole Number (`int64`) | Years (`18`–`85`) | Patient age at record capture (mean `51.25`, median `51.0`). |
| `Gender` | `Gender` | Text | `Male`, `Female`, `Other` | Recorded gender (`Male`: 5,042; `Female`: 4,769; `Other`: 189). |
| `Region` | `Region` | Text | `North`, `West`, `South`, `East`, `Central` | Geographic region (`North`: 2,400; `West`: 2,274; `South`: 1,971; `East`: 1,746; `Central`: 1,609). |
| `Diagnosis_Date` | `Diagnosis_Date` | Date (`yyyy-mm-dd`) | `2021-01-01` to `2026-09-30` | Date of recorded assessment/diagnosis (`2026` covers Jan–Sep only). |
| `Smoking_Status` | `Smoking_Status` | Text | `Current Smoker`, `Former Smoker`, `Never Smoked` | Patient smoking category (`Never Smoked`: 4,263; `Current Smoker`: 3,015; `Former Smoker`: 2,722). |
| `Cigarettes_Per_Day` | `Cigarettes_Per_Day` | Whole Number (`int64`) | Cigarettes/day (`0`–`45`) | Current daily cigarette count (`0` for all Former & Never Smokers; `1`–`45` for Current Smokers). |
| `Years_Smoking` | `Years_Smoking` | Whole Number (`int64`) | Years (`0`–`54`) | Total years smoked (`0` for Never Smoked; `1`–`54` for Current/Former Smokers). |
| `Diagnosed_Organ` | `Diagnosed_Organ` | Text | `Lungs`, `Heart`, `Liver`, `Kidneys`, `No Recorded Organ Condition` | Organ category associated with the patient record. |
| `Health_Condition` | `Health_Condition` | Text | 16 distinct categories | Specific recorded condition (e.g., `COPD`, `Asthma`, `Coronary Artery Disease`, `Hypertension`, `No Diagnosed Condition`). |
| `Total_Cholesterol_mg_dL` | `Cholesterol` | Whole Number (`int64`) | `mg/dL` (`110`–`329`) | Total blood cholesterol reading (mean `196.89`, median `197.0`). |
| `Systolic_BP_mmHg` | `Systolic_BP` | Whole Number (`int64`) | `mmHg` (`85`–`186`) | Systolic blood pressure reading (mean `123.20`, median `123.0`). |
| `Diastolic_BP_mmHg` | `Diastolic_BP` | Whole Number (`int64`) | `mmHg` (`50`–`124`) | Diastolic blood pressure reading (mean `77.43`, median `77.0`). |
| `BMI` | `BMI` | Decimal (`double`) | `kg/m²` (`16.0`–`45.8`) | Body Mass Index rounded to 1 decimal place (mean `26.53`, median `26.5`). |
| `Resting_Heart_Rate_bpm` | `Resting_Heart_Rate` | Whole Number (`int64`) | `bpm` (`45`–`118`) | Resting heart rate (mean `74.94`, median `75.0`). |

---

## 2. Derived, Reference & Data Quality Columns (`Cleaned_Dataset` & Semantic Model)

| Column Name | Source | Data Type | Values / Logic | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `Age_Group` | Python / Power Query | Text | `18-29`, `30-39`, `40-49`, `50-59`, `60-69`, `70+` | Joins `Fact_PatientHealth` to `Dim_Age_Group` (Page 5 6-bracket specification). |
| `Age_Group_Broad` | DAX Calculated Column | Text | `18-29`, `30-44`, `45-59`, `60+` | Satisfies Sapphire IQ Objective 2.1 broad age grouping. |
| `BP_Risk_Category` | DAX Calculated Column | Text | `Lower Range` (`SBP < 120 & DBP < 80`), `Elevated` (`SBP 120-129 & DBP < 80`), `High` (`SBP >= 130 or DBP >= 80`) | Satisfies Sapphire IQ Objective 2.2 (statistical reference classification only, not a diagnosis). |
| `Smoking_Exposure_Level` | DAX Calculated Column | Text | `None (0 Years)`, `Low (1-9 Years)`, `Moderate (10-24 Years)`, `High (25+ Years)` | Satisfies Sapphire IQ Objective 4.2 using `Years_Smoking` across both Current and Former Smokers. |
| `Estimated_Current_Pack_Years` | Python / Cleaned CSV | Decimal | `(Cigarettes_Per_Day / 20.0) * Years_Smoking` | Standard current smoking pack-year index (non-zero for Current Smokers). |
| `Cigarettes_Bucket` | Python / Power Query | Text | `0 (Non-Smoking)`, `1-10 (Light)`, `11-20 (Moderate)`, `21-30 (Heavy)`, `31+ (Very Heavy)` | Clean categorical distribution bucket for Page 2 histogram/column chart. |
| `Years_Smoking_Bucket` | Python / Power Query | Text | `0 Years`, `1-9 Years`, `10-19 Years`, `20-29 Years`, `30-39 Years`, `40+ Years` | Clean duration bucket for Page 2 smoking tenure distribution. |
| `BMI_Category` | Python / Cleaned CSV | Text | `<18.5 (Underweight Ref.)`, `18.5-24.9 (Healthy Weight Ref.)`, `25.0-29.9 (Overweight Ref.)`, `30.0+ (Obesity Ref.)` | Non-diagnostic reference bands for Page 4 BMI distribution. |
| `Cholesterol_Band` | Python / Cleaned CSV | Text | `<200 mg/dL (Desirable Ref.)`, `200-239 mg/dL (Borderline High Ref.)`, `240+ mg/dL (High Ref.)` | Non-diagnostic reference bands for Page 4 Cholesterol by Age Group. |
| `Has_Recorded_Organ` | Python / Cleaned CSV | Boolean | `TRUE` when `Diagnosed_Organ <> "No Recorded Organ Condition"` | Flag for Sapphire IQ Objective 1.3 (`7,227` patients). |
| `Has_Diagnosed_Condition` | Python / Cleaned CSV | Boolean | `TRUE` when `Health_Condition <> "No Diagnosed Condition"` | Flag for Sapphire IQ Objective 1.4 (`5,772` patients). |
| `Condition_Status` | DAX Calculated Column | Text | `Diagnosed Condition` vs `No Diagnosed Condition` | Executive-friendly label for Page 1 & Page 3 visuals. |
| `BP_Consistency_Flag` | Python / Cleaned CSV | Text | `Valid (Systolic > Diastolic)` (`9,951`), `Flagged: Systolic < Diastolic` (`38`), `Flagged: Systolic = Diastolic` (`11`) | Non-destructive quality audit flag preserving original records. |
| `Age_Initiation_Gap` | Python / Cleaned CSV | Whole Number / Blank | `Age - Years_Smoking` for ever-smokers; blank for `Never Smoked` | Audit check verifying plausible smoking onset age (`min = 16` years). |
| `Vital_IQR_Outlier_Count` | Python / Cleaned CSV | Whole Number | Count of statistical IQR outliers flagged for a patient (`0`–`3`) | Non-destructive statistical outlier tracking (`410` patients have >= 1 flag). |
| `Vital_IQR_Outlier_Fields` | Python / Cleaned CSV | Text | Semicolon-delimited list of IQR-flagged fields or `None` | Enables audit filtering without altering clinical measurements. |
| `Data_Quality_Status` | Python / Cleaned CSV | Text | `Valid` (`9,544`), `Valid (Statistical Outlier Retained)` (`407`), `Review: BP Consistency Flag` (`49`) | Unified record-level governance status for Page 6 filtering. |
