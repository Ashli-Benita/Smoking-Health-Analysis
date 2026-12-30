# Project Overview — Smoking & Health Analysis Dashboard

## 1. Executive Summary
This project delivers an enterprise-grade, multi-page **Smoking & Health Analysis Dashboard** designed in **Microsoft Power BI** (`.pbip` project format with TMDL semantic model and PBIR report definition) for **Sapphire IQ**'s management team.

Acting from the perspective of a Senior Power BI Developer, Healthcare Data Analyst, Data Engineer, and BI Architect, the solution transforms **10,000 anonymized patient records** (`PT00001`–`PT10000`) from `Smoking_Health_Analysis.csv` into an interactive star-schema analytics platform covering smoking behaviour, organ-level health condition distributions, cardiovascular and metabolic reference indicators, demographic breakdowns, and exportable patient-level drill-through profiles.

> **Important Educational & Clinical Disclaimer**  
> This is an educational and exploratory healthcare analytics project prepared for Sapphire IQ management review. The dashboard does **not** establish medical diagnoses, determine individual health risk, or prove that smoking causes specific health conditions. All reference categories (Blood Pressure Risk Category, Cholesterol Band, BMI Category) are descriptive statistical groupings only.

---

## 2. Business Problem & Objectives

### Business Problem
Healthcare leadership at Sapphire IQ needs an accurate, unified, and interactive analytical solution to monitor patient smoking patterns, organ-specific recorded health conditions, and key clinical measurements (cholesterol, blood pressure, BMI, resting heart rate) across age groups, genders, and regions—without manual spreadsheet reconciliation or misleading causal claims.

### Sapphire IQ Project Objectives (Brief Alignment)
1. **Objective 1 — Overall Patient Health KPIs**: Track Total Patients (`10,000`), Current Smokers (`3,015` / `30.15%`), Patients with a Recorded Organ Category (`7,227` / `72.27%`), and Patients with a Recorded Health Condition (`5,772` / `57.72%`).
2. **Objective 2 — DAX Calculated Columns**: Implement `Age_Group_Broad` (`18-29`, `30-44`, `45-59`, `60+`) and `BP_Risk_Category` (`Lower Range`, `Elevated`, `High` — reference classifications based on systolic and diastolic readings), alongside the detailed 6-bracket `Age_Group` (`18-29`, `30-39`, `40-49`, `50-59`, `60-69`, `70+`).
3. **Objective 3 — Smoking Patterns & Health Indicators**: Compare average cigarettes per day by smoking status, analyze organ-wise health condition distributions, evaluate smoking status breakdown, and compare average cholesterol across blood pressure reference categories.
4. **Objective 4 — Demographics & Health Patterns**: Analyze current smokers across age groups and examine recorded health conditions across estimated smoking exposure levels.

---

## 3. Solution Architecture Overview

| Layer | Technology / Artifact | Purpose |
| :--- | :--- | :--- |
| **Raw Ingestion & Audit** | Python (`pandas`, `numpy`, `scipy`) + `Scripts/clean_and_audit.py` | Complete 10-point data quality audit, SHA-256 verification, and non-destructive cleaning |
| **ETL / Transformation** | Power Query M (`PowerBI/PowerQuery/*.pq`) | Parameterized CSV ingestion (`pCleanedDatasetPath`), type casting, deduplication guard, and dimension generation |
| **Semantic Model** | Power BI TMDL (`PowerBI/Smoking_Health_Analysis.SemanticModel`) | 1 Fact table (`Fact_PatientHealth`), 6 Star-Schema Dimension tables (including marked `Dim_Date`), and `Key Measures` table |
| **Analytics & Logic** | DAX (`PowerBI/DAX/*.dax` + TMDL) | 39 DAX measures (`DISTINCTCOUNT`, `DIVIDE`, dynamic titles, dynamic insights, conditional formatting) + 7 DAX calculated columns |
| **Presentation Layer** | Power BI PBIR (`PowerBI/Smoking_Health_Analysis.Report`) | 6 widescreen 16:9 analytical pages + 1 hidden custom tooltip page + Sapphire Healthcare theme |

---

## 4. Dashboard Pages Summary
1. **Page 1: Executive Health Overview** — 8 executive KPI cards, global slicers, 7 demographic/status/trend visuals, Sapphire IQ organ & condition cards, and dynamic management insights.
2. **Page 2: Smoking Behaviour Analysis** — Deep dive into smoking status, daily intensity (`Cigarettes_Per_Day`), duration (`Years_Smoking`), age/gender/region splits, and cigarettes vs. cholesterol scatter analysis.
3. **Page 3: Organ-Wise Health Condition Analysis** — Organ prevalence (`Lungs`, `Heart`, `Liver`, `Kidneys`, `No Recorded Organ Condition`), top 16 health conditions, organ-level cholesterol & systolic BP comparisons, and smoking exposure analysis.
4. **Page 4: Cholesterol & Blood Pressure Analysis** — Vital indicator KPIs with explicit clinical units (`mg/dL`, `mmHg`, `kg/m²`, `bpm`), cholesterol vs. systolic BP scatter plot, BMI & resting heart rate comparisons, gender vitals comparison, and average cholesterol across BP reference categories.
5. **Page 5: Age, Gender & Regional Analysis** — 6-bracket demographic distributions (`18-29` through `70+`), regional smoking rate comparison, age-based cholesterol & BP trajectories, and gender-by-age condition breakdowns.
6. **Page 6: Patient Details & Drill-Through** — Anonymized, searchable, filterable, conditionally formatted, exportable patient-level table (`PT00001`–`PT10000`) with drill-through support and selected patient profile card.

---

## 5. Project Limitations & Environment Scope
- **Observational Scope**: The dataset represents cross-sectional/point-in-time patient records (`2021-01-01` to `2026-09-30`, with 2026 covering Jan–Sep only). Temporal patterns reflect recorded diagnosis dates rather than longitudinal cohort follow-up.
- **Former Smoker Daily Intensity**: In the source dataset, all `2,722` Former Smokers have `Cigarettes_Per_Day = 0` (reflecting current daily consumption rather than historical cigarettes/day). Therefore, cumulative exposure tiers (`Smoking_Exposure_Level`) use `Years_Smoking` rather than `Cigarettes_Per_Day * Years_Smoking` to avoid misclassifying long-term former smokers as zero-exposure.
- **Power BI Desktop Live Verification**: Opened and refreshed [Smoking_Health_Analysis.pbip](../PowerBI/Smoking_Health_Analysis.pbip) in **Microsoft Power BI Desktop (`2.161.851.0`)**. All 8 TMDL tables (`10,000` patient rows, 6 relationships, 39 DAX measures, 7 DAX calculated columns) loaded without error, all 175 PBIP/PBIR JSON files passed Microsoft's official schema validation, and screenshots of all 6 pages were captured in [Screenshots/](../Screenshots/README.md).
