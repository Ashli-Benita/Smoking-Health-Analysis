# Documentation Index — Smoking & Health Analysis Dashboard

Welcome to the documentation suite for the **Sapphire IQ Smoking & Health Analysis Dashboard** (`Microsoft Power BI`).

| Document | Purpose |
| :--- | :--- |
| [Project Overview](Project_Overview.md) | Business problem, Sapphire IQ objectives, solution architecture, page summaries, and project limitations |
| [Data Dictionary](Data_Dictionary.md) | Full field-level specifications for the 15 raw fields and 24 derived/quality columns |
| [Data Cleaning Report](Data_Cleaning_Report.md) | Complete 10-point data quality audit, BP consistency anomalies (`49` rows), Tukey IQR outliers (`410` rows), and governance rules |
| [Data Model Documentation](Data_Model_Documentation.md) | Star schema diagram, 1:M single-direction relationships, marked `Dim_Date` table, and sorting metadata |
| [DAX Measures Reference](DAX_Measures.md) | All 39 explicit DAX measures (`Key Measures`) and 7 DAX calculated columns with baseline cohort values |
| [Management Insights](Management_Insights.md) | Verified, non-causal analytical findings computed directly from all `10,000` patient records |
| [Dashboard User Guide](Dashboard_User_Guide.md) | Step-by-step instructions to open `.pbip` in Power BI Desktop, update `pCleanedDatasetPath`, use interactivity/drill-through, and capture screenshots |

> **Main Project README**: See [../README.md](../README.md) for the complete repository introduction, folder structure, and environment setup details.
