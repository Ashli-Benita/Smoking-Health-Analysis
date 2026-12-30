# Dashboard User Guide & Power BI Setup Instructions

## 1. Opening the Power BI Project (`.pbip`)
> **Verified Environment**: Tested and verified live in **Microsoft Power BI Desktop (`2.161.851.0`)**. All `10,000` patient records load cleanly via `pCleanedDatasetPath`, all 6 report pages render without visual or schema errors, and screenshots of all 6 pages are stored in [Screenshots/](../Screenshots/README.md).

### Step-by-Step Opening Instructions
1. Install or launch **Microsoft Power BI Desktop** (2024 or later recommended for native `.pbip`, TMDL, and PBIR support).
2. If using an older 2024 release where PBIR/TMDL are preview features, go to **File → Options and settings → Options → Preview features** and enable:
   - *Power BI Project (.pbip) save option*
   - *Store semantic model using TMDL format*
   - *Store reports using enhanced metadata format (PBIR)*
3. Open [Smoking_Health_Analysis.pbip](../PowerBI/Smoking_Health_Analysis.pbip).
4. **Verify Dataset Path Parameter**:
   - If opening on a different computer or directory, click **Transform data → Edit parameters** and update `pCleanedDatasetPath` to point to your local copy of `Dataset/Cleaned_Dataset/Smoking_Health_Analysis_Cleaned.csv`.
   - Click **Refresh** on the Home ribbon to load all `10,000` patient records into the star schema.

---

## 2. Navigating the 6 Report Pages
Every report page shares a consistent **Header Banner** (active filter scope indicator + **Reset Filters** button) and a **6-Button Top Navigation Bar**:

1. **Executive Health Overview**: High-level KPI cards, global slicers (`Region`, `Gender`, `Age Group`, `Smoking Status`), demographic/trend visuals, and dynamic management insight cards.
2. **Smoking Behaviour Analysis**: Focuses on Current & Former Smokers, daily cigarette intensity (`Cigarettes_Per_Day` & `Cigarettes_Bucket`), smoking tenure (`Years_Smoking_Bucket`), and cigarettes vs. cholesterol scatter analysis.
3. **Organ-Wise Health Conditions**: Compares patient volumes, specific health conditions, cholesterol, systolic BP, and smoking exposure across `Lungs`, `Heart`, `Liver`, `Kidneys`, and `No Recorded Organ Condition`.
4. **Cholesterol & Blood Pressure**: Displays cardiovascular/metabolic KPIs with units (`mg/dL`, `mmHg`, `kg/m²`, `bpm`), Cholesterol vs. Systolic BP scatter plot, BMI & resting heart rate comparisons, and average cholesterol across BP reference categories (`Lower Range`, `Elevated`, `High`).
5. **Age, Gender & Regional**: Analyzes demographic distributions across the 6 age brackets (`18-29`, `30-39`, `40-49`, `50-59`, `60-69`, `70+`), regional smoking rates, and age-based vital trajectories.
6. **Patient Details & Drill-Through**: Provides a searchable `Patient_ID` slicer, `Data_Quality_Status` filter (including the `49` flagged BP consistency rows), Selected Patient Profile summary card, conditional formatting on `Cholesterol`, `Systolic_BP`, and `BMI`, and an exportable table.

---

## 3. Interactive Features
- **Reset Filters**: Click the teal **Reset Filters** button in the top-right header on any page to invoke the `ResetFilters` bookmark and clear active slicer selections.
- **Cross-Filtering**: Click any bar, column, or donut slice to filter sibling visuals on the page; hold `Ctrl` to multi-select categories.
- **Custom Report-Page Tooltips**: Hover over bars, columns, or slices on Pages 1–5 to inspect the hidden `TooltipCohortSummary` page showing instant patient count, smoking rate, average cholesterol, systolic BP, and condition rate.
- **Drill-Through**: Right-click any data point involving `Diagnosed_Organ`, `Health_Condition`, or `Patient_ID` → **Drill through → Patient Details & Drill-Through**. Click **← Back** on Page 6 to return to your prior page.
- **Exporting Patient Data**: On Page 6 (`Patient-Level Health Records` table), hover over the visual header, click **More options (`...`) → Export data** to export filtered records as `.csv` or `.xlsx` (enabled via `exportDataMode: AllowSummarizedAndUnderlying`).

---

## 4. Capturing Screenshots (Post-Open Checklist)
Once opened in Power BI Desktop, export or capture widescreen 16:9 screenshots of all 6 pages (plus an example drill-through state) into `Screenshots/` using filenames:
- `01_Executive_Health_Overview.png`
- `02_Smoking_Behaviour_Analysis.png`
- `03_Organ_Wise_Health_Analysis.png`
- `04_Cholesterol_BP_Analysis.png`
- `05_Age_Gender_Regional_Analysis.png`
- `06_Patient_Details_DrillThrough.png`
