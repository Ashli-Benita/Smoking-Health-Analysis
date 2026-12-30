# Smoking & Health Analysis Dashboard (Sapphire IQ)

> **Educational & Exploratory Healthcare Analytics Disclaimer**  
> This project is an educational and exploratory healthcare analytics solution developed for Sapphire IQ's management team. It does **not** establish medical diagnoses, determine individual patient risk, or prove that smoking causes specific health conditions.

---

## 1. Project Introduction
This enterprise-grade Business Intelligence project analyzes **10,000 de-identified patient records** (`PT00001`–`PT10000`) to uncover smoking patterns, organ-wise health condition distributions, cardiovascular/metabolic measurements, and demographic variations across age groups, genders, and regions in **Microsoft Power BI**.

---

## 2. Business Problem & Objectives
Sapphire IQ's leadership requires an accurate, auditable, interactive Power BI reporting platform to:
- Track overall cohort KPIs (`10,000` patients, `3,015` current smokers, `7,227` with a recorded organ category, `5,772` with a recorded health condition).
- Audit and preserve raw patient measurements without silent deletions or fabricated records.
- Compare smoking intensity (`Cigarettes_Per_Day`) and duration (`Years_Smoking`) across cohorts.
- Evaluate organ-specific health conditions (`Lungs`, `Heart`, `Liver`, `Kidneys`) alongside clinical measurements (`Total_Cholesterol_mg_dL`, `Systolic_BP_mmHg`, `Diastolic_BP_mmHg`, `BMI`, `Resting_Heart_Rate_bpm`).
- Compare demographic cohorts across 6 age brackets (`18-29`, `30-39`, `40-49`, `50-59`, `60-69`, `70+`), genders, and 5 regions while keeping interpretations strictly descriptive and non-causal.

---

## 3. Dataset Information
- **Source File**: `Dataset/Original_Dataset/Smoking_Health_Analysis.csv` (`10,000` rows, `15` columns, `2021-01-01` to `2026-09-30` — note `2026` covers Jan–Sep only).
- **Cleaned File**: `Dataset/Cleaned_Dataset/Smoking_Health_Analysis_Cleaned.csv` (`10,000` rows preserved, `39` columns with standardized types, derived buckets, and non-destructive audit flags).
- **Key Audit Finding**: Zero duplicate `Patient_ID`s and zero missing/blank cells; **49 records** where `Systolic_BP <= Diastolic_BP` and **410 records** with Tukey $1.5 \times \text{IQR}$ statistical flags were preserved verbatim and transparently flagged (`BP_Consistency_Flag`, `Data_Quality_Status`).

---

## 4. Tools & Technologies
- **Microsoft Power BI Project (`.pbip`)**: TMDL Semantic Model (`v4.2`, compatibility `1567`) + PBIR Enhanced Report Format (`v4.0`, schema-validated against official Microsoft schemas)
- **Power Query (M)**: Parameterized CSV ingestion, trimming, type enforcement, deduplication guards, and star-schema dimension queries
- **DAX**: 39 explicit measures (`DISTINCTCOUNT`, `DIVIDE`, dynamic filter scope, dynamic titles, dynamic management insights, conditional formatting colors) + 7 calculated columns (`Age_Group_Broad`, `BP_Risk_Category`, `Smoking_Exposure_Level`, `Condition_Status`)
- **Python (`pandas`, `numpy`, `scipy`, `jsonschema`)**: Automated data audit, non-destructive cleaning pipeline, independent KPI cross-verification, and Microsoft JSON schema validation

---

## 5. Dashboard Pages (6 Widescreen 16:9 Pages + Custom Tooltip)
1. **Executive Health Overview**: 8 core KPI cards, global slicers, 7 charts (Smoking Status donut, Gender bar, Age Group column, Region bar, Condition Status donut, Yearly Diagnosis line, Smoking by Gender stacked column), Sapphire IQ organ/condition cards, and 4 live DAX Executive Insight cards.
2. **Smoking Behaviour Analysis**: 5 smoking KPIs, global slicers, and 8 analytical charts covering smoking intensity buckets, tenure buckets, age/gender/region splits, and Cigarettes/Day vs. Cholesterol scatter plot.
3. **Organ-Wise Health Condition Analysis**: Interactive Smoking Status comparison, organ patient volumes, top 16 health conditions, organ-wise cholesterol & systolic BP comparisons, and health conditions across smoking exposure levels.
4. **Cholesterol & Blood Pressure Analysis**: 6 vital KPIs with clear units (`mg/dL`, `mmHg`, `kg/m²`, `bpm`), Cholesterol vs. Systolic BP scatter plot, BMI & resting heart rate comparisons, gender vitals comparison, and Cholesterol by BP Risk reference category.
5. **Age, Gender & Regional Analysis**: 6-bracket demographic distributions, regional smoking rate comparison (`Central` highest at `32.19%`), age-based cholesterol & BP trends, and gender-by-age condition breakdowns.
6. **Patient Details & Drill-Through**: Anonymized, searchable, filterable, conditionally formatted, exportable patient-level table (`PT00001`–`PT10000`) with drill-through and selected patient profile card.

---

## 6. Key Analytical Features & Verified Highlights
- **Highest Avg Cholesterol Cohort**: Current Smokers (`202.50 mg/dL`) vs. Former Smokers (`194.60 mg/dL`) and Never Smoked (`194.40 mg/dL`).
- **Regional Smoking Rate vs. Volume**: `Central` records the highest current smoking rate (`32.19%`), while `North` records the largest total patient volume (`2,400`).
- **Largest Recorded Organ Category**: `Lungs` (`2,792` patients), followed by `Heart` (`2,197`), `Liver` (`1,231`), and `Kidneys` (`1,007`).
- **Blood Pressure & Heart Rate**: Current Smokers show higher recorded mean Systolic BP (`126.02 mmHg` vs. `122.00 mmHg` Never Smoked) and Resting Heart Rate (`76.97 bpm` vs. `74.02 bpm`).
- **Top Specific Conditions**: `COPD` (`717`), `Reduced Lung Function` (`689`), `Asthma` (`550`), `Coronary Artery Disease` (`530`), `Hypertension` (`494`), `High Cholesterol` (`476`).

---

## 7. Project Structure & Documentation

```text
Smoking-Health-Analysis/
├── Dataset/
│   ├── Original_Dataset/Smoking_Health_Analysis.csv
│   └── Cleaned_Dataset/
│       ├── Smoking_Health_Analysis_Cleaned.csv
│       └── audit_metrics_summary.json
├── PowerBI/
│   ├── Smoking_Health_Analysis.pbip
│   ├── Smoking_Health_Analysis.SemanticModel/   (TMDL star schema + DAX)
│   ├── Smoking_Health_Analysis.Report/          (PBIR 6 pages + tooltip + bookmark)
│   ├── PowerQuery/                              (9 modular .pq scripts)
│   ├── DAX/                                     (Key_Measures.dax & Calculated_Columns.dax)
│   └── Theme/SapphireHealthcareTheme.json
├── Documentation/
│   ├── README.md
│   ├── Project_Overview.md
│   ├── Data_Dictionary.md
│   ├── Data_Cleaning_Report.md
│   ├── DAX_Measures.md
│   ├── Data_Model_Documentation.md
│   ├── Dashboard_User_Guide.md
│   └── Management_Insights.md
├── Scripts/
│   ├── clean_and_audit.py
│   └── build_pbip_project.py
├── Reference/Sapphire_IQ_Smoking_and_Health_Analysis.pdf
├── Screenshots/README.md
└── README.md
```

---

## 8. Screenshots (Verified in Microsoft Power BI Desktop `2.161.851.0`)
All 6 widescreen 16:9 pages were opened, refreshed with all `10,000` patient records, and captured live in Microsoft Power BI Desktop:

- **Page 1 — Executive Health Overview**: ![Executive Health Overview](Screenshots/01_Executive_Health_Overview.png)
- **Page 2 — Smoking Behaviour Analysis**: ![Smoking Behaviour Analysis](Screenshots/02_Smoking_Behaviour_Analysis.png)
- **Page 3 — Organ-Wise Health Condition Analysis**: ![Organ-Wise Health Condition Analysis](Screenshots/03_Organ_Wise_Health_Analysis.png)
- **Page 4 — Cholesterol & Blood Pressure Analysis**: ![Cholesterol & Blood Pressure Analysis](Screenshots/04_Cholesterol_BP_Analysis.png)
- **Page 5 — Age, Gender & Regional Analysis**: ![Age, Gender & Regional Analysis](Screenshots/05_Age_Gender_Regional_Analysis.png)
- **Page 6 — Patient Details & Drill-Through**: ![Patient Details & Drill-Through](Screenshots/06_Patient_Details_DrillThrough.png)

---

## 9. Installation, Usage & Future Enhancements
### Usage
1. Clone or download `Smoking-Health-Analysis/`.
2. Open `PowerBI/Smoking_Health_Analysis.pbip` in Power BI Desktop (2024+).
3. Update `pCleanedDatasetPath` in Power Query Parameters if the folder path changed, then click **Refresh**.

### Limitations & Future Enhancements
- **Limitations**: Cross-sectional design (non-causal); `2026` covers Jan–Sep only; Former Smokers record `0` current daily cigarettes without historical pack-year intake; `49` records have `Systolic_BP <= Diastolic_BP` flagged for audit review.
- **Future Enhancements**: Longitudinal follow-up dates, historical cigarette intensity capture for former smokers, Power BI Service scheduled refresh & Row-Level Security (RLS) by Region, and automated visual screenshot CI checks.
