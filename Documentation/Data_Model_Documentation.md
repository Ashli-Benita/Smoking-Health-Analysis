# Data Model Documentation — Star Schema Architecture

## 1. Model Overview
The semantic model (`Smoking_Health_Analysis.SemanticModel`, TMDL compatibility level `1567`) uses a clean **Star Schema** pattern optimized for VertiPaq compression, single-direction filter propagation, and unambiguous DAX evaluation.

- **Central Fact Table**: `Fact_PatientHealth` (`10,000` patient rows; grain = 1 unique `Patient_ID` per row)
- **Dimension Tables (6)**: `Dim_Date`, `Dim_Gender`, `Dim_Region`, `Dim_Smoking_Status`, `Dim_Organ`, `Dim_Age_Group`
- **Dedicated Measures Table**: `Key Measures` (holds all 39 explicit DAX measures organized into 7 display folders; its single placeholder column `MeasuresPlaceholder` is hidden)

---

## 2. Star Schema Diagram

```text
                    +--------------------+
                    |    Key Measures    |
                    |   (39 DAX KPIs)    |
                    +--------------------+

+----------------+     1 : *     +------------------------+     * : 1     +--------------------+
|    Dim_Date    |-------------->|   Fact_PatientHealth   |<--------------| Dim_Smoking_Status |
| (Marked Date)  |               |  (10,000 Patients)     |               | (3 Status Groups)  |
+----------------+               |                        |               +--------------------+
                                 |  Patient_ID (Key)      |
+----------------+     1 : *     |  Age, Cholesterol,     |     * : 1     +--------------------+
|   Dim_Gender   |-------------->|  Systolic_BP,          |<--------------|     Dim_Organ      |
| (3 Categories) |               |  Diastolic_BP, BMI,    |               | (5 Organ Values)   |
+----------------+               |  Resting_Heart_Rate,   |               +--------------------+
                                 |  Cigarettes_Per_Day,   |
+----------------+     1 : *     |  Years_Smoking,        |     * : 1     +--------------------+
|   Dim_Region   |-------------->|  Health_Condition,     |<--------------|   Dim_Age_Group    |
|  (5 Regions)   |               |  DAX Calc Columns,     |               | (6 Age Brackets)   |
+----------------+               |  Data Quality Flags    |               +--------------------+
                                 +------------------------+
```

---

## 3. Relationship Specifications (`relationships.tmdl`)

| Relationship ID / Purpose | From Table & Column (Many Side) | To Table & Column (One Side) | Cardinality | Cross-Filter Direction | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Date Relationship** | `Fact_PatientHealth[Diagnosis_Date]` | `Dim_Date[Date]` | Many-to-One (`*:1`) | Single (`Dim_Date` → `Fact`) | Active |
| **Gender Relationship** | `Fact_PatientHealth[Gender]` | `Dim_Gender[Gender]` | Many-to-One (`*:1`) | Single (`Dim_Gender` → `Fact`) | Active |
| **Region Relationship** | `Fact_PatientHealth[Region]` | `Dim_Region[Region]` | Many-to-One (`*:1`) | Single (`Dim_Region` → `Fact`) | Active |
| **Smoking Status Relationship** | `Fact_PatientHealth[Smoking_Status]` | `Dim_Smoking_Status[Smoking_Status]` | Many-to-One (`*:1`) | Single (`Dim_Smoking_Status` → `Fact`) | Active |
| **Organ Relationship** | `Fact_PatientHealth[Diagnosed_Organ]` | `Dim_Organ[Diagnosed_Organ]` | Many-to-One (`*:1`) | Single (`Dim_Organ` → `Fact`) | Active |
| **Age Group Relationship** | `Fact_PatientHealth[Age_Group]` | `Dim_Age_Group[Age_Group]` | Many-to-One (`*:1`) | Single (`Dim_Age_Group` → `Fact`) | Active |

### Design Guardrails Enforced
1. **No Many-to-Many Relationships**: Every dimension table contains strictly unique keys (`isKey` marked in TMDL).
2. **No Bi-Directional Filtering**: All 6 relationships filter strictly from Dimension (`1`) to Fact (`*`), preventing ambiguous filter paths and circular dependency issues.
3. **Dedicated Date Table**: `Dim_Date` spans full contiguous calendar years (`2021-01-01` through `2026-12-31`, `2,191` days), is marked with `dataCategory: Time` in `Dim_Date.tmdl`, and designates `Date` as `isKey`. Auto Date/Time hierarchy bloat is avoided.
4. **Custom Sort Orders (`sortByColumn`)**: All ordinal categories (`Dim_Age_Group[Age_Group]`, `Dim_Smoking_Status[Smoking_Status]`, `Dim_Organ[Diagnosed_Organ]`, `Dim_Region[Region]`, `Dim_Gender[Gender]`, `Dim_Date[Month_Name]`, `Dim_Date[Year_Month]`, `Fact_PatientHealth[Cigarettes_Bucket]`, `Fact_PatientHealth[Years_Smoking_Bucket]`, `Fact_PatientHealth[BMI_Category]`, `Fact_PatientHealth[Cholesterol_Band]`, `Fact_PatientHealth[BP_Risk_Category]`, `Fact_PatientHealth[Smoking_Exposure_Level]`) use hidden integer sort columns so charts never sort alphabetically out of order.
5. **Fact Summarization Hygiene**: Numeric fact columns use `summarizeBy: none` in TMDL, encouraging report visuals to consume explicit DAX measures from `Key Measures` rather than implicit aggregations.
