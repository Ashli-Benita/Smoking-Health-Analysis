"""
Smoking & Health Analysis - Reproducible Data Audit & Non-Destructive Cleaning Pipeline
Sapphire IQ Healthcare Analytics Project

Strict Integrity Rules:
1. Never invent missing patient information.
2. Never silently remove records.
3. Never change actual patient measurements without justification.
4. Preserve Original_Dataset unmodified and write Cleaned_Dataset separately.
"""

import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
ORIG_CSV = ROOT / "Dataset" / "Original_Dataset" / "Smoking_Health_Analysis.csv"
CLEAN_CSV = ROOT / "Dataset" / "Cleaned_Dataset" / "Smoking_Health_Analysis_Cleaned.csv"
AUDIT_JSON = ROOT / "Dataset" / "Cleaned_Dataset" / "audit_metrics_summary.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def assign_age_group_6(age: int) -> tuple[str, int]:
    if age <= 29:
        return "18-29", 1
    elif age <= 39:
        return "30-39", 2
    elif age <= 49:
        return "40-49", 3
    elif age <= 59:
        return "50-59", 4
    elif age <= 69:
        return "60-69", 5
    else:
        return "70+", 6


def assign_age_group_4(age: int) -> tuple[str, int]:
    if age <= 29:
        return "18-29", 1
    elif age <= 44:
        return "30-44", 2
    elif age <= 59:
        return "45-59", 3
    else:
        return "60+", 4


def assign_bp_risk_reference(systolic: int, diastolic: int) -> tuple[str, int]:
    """
    Non-diagnostic blood pressure reference classification aligned with AHA/ACC thresholds
    and Sapphire IQ's requested categories (Lower Range, Elevated, High).
    """
    if systolic < 120 and diastolic < 80:
        return "Lower Range", 1
    elif 120 <= systolic <= 129 and diastolic < 80:
        return "Elevated", 2
    else:
        return "High", 3


def assign_smoking_exposure(status: str, years: int) -> tuple[str, int]:
    """
    Duration-based smoking exposure classification so both Current Smokers and Former Smokers
    (who have Cigarettes_Per_Day = 0 in the source dataset) are consistently categorized.
    """
    if status == "Never Smoked" or years == 0:
        return "None (0 Years)", 1
    elif years <= 9:
        return "Low (1-9 Years)", 2
    elif years <= 24:
        return "Moderate (10-24 Years)", 3
    else:
        return "High (25+ Years)", 4


def assign_cigs_bucket(cigs: int) -> tuple[str, int]:
    if cigs == 0:
        return "0 (Non-Smoking)", 1
    elif cigs <= 10:
        return "1-10 (Light)", 2
    elif cigs <= 20:
        return "11-20 (Moderate)", 3
    elif cigs <= 30:
        return "21-30 (Heavy)", 4
    else:
        return "31+ (Very Heavy)", 5


def assign_years_bucket(years: int) -> tuple[str, int]:
    if years == 0:
        return "0 Years", 1
    elif years <= 9:
        return "1-9 Years", 2
    elif years <= 19:
        return "10-19 Years", 3
    elif years <= 29:
        return "20-29 Years", 4
    elif years <= 39:
        return "30-39 Years", 5
    else:
        return "40+ Years", 6


def assign_bmi_category(bmi: float) -> tuple[str, int]:
    if bmi < 18.5:
        return "<18.5 (Underweight Ref.)", 1
    elif bmi < 25.0:
        return "18.5-24.9 (Healthy Weight Ref.)", 2
    elif bmi < 30.0:
        return "25.0-29.9 (Overweight Ref.)", 3
    else:
        return "30.0+ (Obesity Ref.)", 4


def assign_cholesterol_band(chol: int) -> tuple[str, int]:
    if chol < 200:
        return "<200 mg/dL (Desirable Ref.)", 1
    elif chol < 240:
        return "200-239 mg/dL (Borderline High Ref.)", 2
    else:
        return "240+ mg/dL (High Ref.)", 3


def main() -> None:
    df_raw = pd.read_csv(ORIG_CSV, dtype=str, keep_default_na=False)
    orig_sha = sha256_file(ORIG_CSV)

    # 1. Trim whitespace cleanly across all text fields (non-destructive)
    df = df_raw.copy()
    for col in df.columns:
        df[col] = df[col].str.strip()

    # 2. Enforce strict data types
    df["Patient_ID"] = df["Patient_ID"].str.upper()
    df["Diagnosis_Date"] = pd.to_datetime(df["Diagnosis_Date"], format="%Y-%m-%d", errors="raise")

    int_cols = [
        "Age",
        "Cigarettes_Per_Day",
        "Years_Smoking",
        "Total_Cholesterol_mg_dL",
        "Systolic_BP_mmHg",
        "Diastolic_BP_mmHg",
        "Resting_Heart_Rate_bpm",
    ]
    for col in int_cols:
        df[col] = pd.to_numeric(df[col], errors="raise").astype(int)
    df["BMI"] = pd.to_numeric(df["BMI"], errors="raise").round(1)

    # 3. Validate domain categories and consistency
    valid_gender = {"Male", "Female", "Other"}
    valid_region = {"North", "South", "East", "West", "Central"}
    valid_smoking = {"Current Smoker", "Former Smoker", "Never Smoked"}
    valid_organ = {"Heart", "Lungs", "Liver", "Kidneys", "No Recorded Organ Condition"}

    assert set(df["Gender"]).issubset(valid_gender)
    assert set(df["Region"]).issubset(valid_region)
    assert set(df["Smoking_Status"]).issubset(valid_smoking)
    assert set(df["Diagnosed_Organ"]).issubset(valid_organ)
    assert df["Patient_ID"].is_unique, "Duplicate Patient_ID detected!"

    # 4. Derived analytical attributes (keeping all 15 original measurements intact)
    age6 = df["Age"].apply(assign_age_group_6)
    df["Age_Group"] = [x[0] for x in age6]
    df["Age_Group_Sort"] = [x[1] for x in age6]

    age4 = df["Age"].apply(assign_age_group_4)
    df["Age_Group_Broad"] = [x[0] for x in age4]
    df["Age_Group_Broad_Sort"] = [x[1] for x in age4]

    bp_ref = [assign_bp_risk_reference(s, d) for s, d in zip(df["Systolic_BP_mmHg"], df["Diastolic_BP_mmHg"])]
    df["BP_Risk_Category"] = [x[0] for x in bp_ref]
    df["BP_Risk_Sort"] = [x[1] for x in bp_ref]

    exp = [assign_smoking_exposure(st, yr) for st, yr in zip(df["Smoking_Status"], df["Years_Smoking"])]
    df["Smoking_Exposure_Level"] = [x[0] for x in exp]
    df["Smoking_Exposure_Sort"] = [x[1] for x in exp]

    # Current estimated daily pack-years (only meaningful for Current Smokers where Cigarettes_Per_Day > 0)
    df["Estimated_Current_Pack_Years"] = ((df["Cigarettes_Per_Day"] / 20.0) * df["Years_Smoking"]).round(2)

    cigs_b = df["Cigarettes_Per_Day"].apply(assign_cigs_bucket)
    df["Cigarettes_Bucket"] = [x[0] for x in cigs_b]
    df["Cigarettes_Bucket_Sort"] = [x[1] for x in cigs_b]

    yrs_b = df["Years_Smoking"].apply(assign_years_bucket)
    df["Years_Smoking_Bucket"] = [x[0] for x in yrs_b]
    df["Years_Smoking_Bucket_Sort"] = [x[1] for x in yrs_b]

    bmi_c = df["BMI"].apply(assign_bmi_category)
    df["BMI_Category"] = [x[0] for x in bmi_c]
    df["BMI_Category_Sort"] = [x[1] for x in bmi_c]

    chol_b = df["Total_Cholesterol_mg_dL"].apply(assign_cholesterol_band)
    df["Cholesterol_Band"] = [x[0] for x in chol_b]
    df["Cholesterol_Band_Sort"] = [x[1] for x in chol_b]

    df["Has_Recorded_Organ"] = df["Diagnosed_Organ"] != "No Recorded Organ Condition"
    df["Has_Diagnosed_Condition"] = df["Health_Condition"] != "No Diagnosed Condition"

    # 5. Non-destructive Data Quality & Outlier Flags
    df["BP_Consistency_Flag"] = np.where(
        df["Systolic_BP_mmHg"] < df["Diastolic_BP_mmHg"],
        "Flagged: Systolic < Diastolic",
        np.where(
            df["Systolic_BP_mmHg"] == df["Diastolic_BP_mmHg"],
            "Flagged: Systolic = Diastolic",
            "Valid (Systolic > Diastolic)",
        ),
    )

    df["Age_Initiation_Gap"] = np.where(
        df["Smoking_Status"] == "Never Smoked",
        np.nan,
        df["Age"] - df["Years_Smoking"],
    )

    # Cohort-wide IQR flags on vital signs / measurements (plus subgroup-aware smoking flags)
    vital_cols = [
        "Total_Cholesterol_mg_dL",
        "Systolic_BP_mmHg",
        "Diastolic_BP_mmHg",
        "BMI",
        "Resting_Heart_Rate_bpm",
    ]
    outlier_lists = [[] for _ in range(len(df))]
    iqr_stats = {}

    for col in vital_cols:
        q1 = float(df[col].quantile(0.25))
        q3 = float(df[col].quantile(0.75))
        iqr = q3 - q1
        lo = q1 - 1.5 * iqr
        hi = q3 + 1.5 * iqr
        mask = (df[col] < lo) | (df[col] > hi)
        for idx in df.index[mask]:
            outlier_lists[idx].append(col)
        iqr_stats[col] = {
            "q1": q1,
            "q3": q3,
            "iqr": iqr,
            "lower_bound": round(lo, 2),
            "upper_bound": round(hi, 2),
            "below_count": int((df[col] < lo).sum()),
            "above_count": int((df[col] > hi).sum()),
            "total_outliers": int(mask.sum()),
        }

    # Subgroup IQR for Current Smoker Cigarettes_Per_Day & Ever Smoker Years_Smoking
    curr_mask = df["Smoking_Status"] == "Current Smoker"
    cigs_curr = df.loc[curr_mask, "Cigarettes_Per_Day"]
    q1_c, q3_c = float(cigs_curr.quantile(0.25)), float(cigs_curr.quantile(0.75))
    iqr_c = q3_c - q1_c
    lo_c, hi_c = q1_c - 1.5 * iqr_c, q3_c + 1.5 * iqr_c
    cigs_out_mask = curr_mask & ((df["Cigarettes_Per_Day"] < lo_c) | (df["Cigarettes_Per_Day"] > hi_c))
    for idx in df.index[cigs_out_mask]:
        outlier_lists[idx].append("Cigarettes_Per_Day(CurrentSmokerSubgroup)")
    iqr_stats["Cigarettes_Per_Day_Current_Smokers"] = {
        "q1": q1_c,
        "q3": q3_c,
        "iqr": iqr_c,
        "lower_bound": round(lo_c, 2),
        "upper_bound": round(hi_c, 2),
        "total_outliers": int(cigs_out_mask.sum()),
    }

    ever_mask = df["Smoking_Status"] != "Never Smoked"
    yrs_ever = df.loc[ever_mask, "Years_Smoking"]
    q1_y, q3_y = float(yrs_ever.quantile(0.25)), float(yrs_ever.quantile(0.75))
    iqr_y = q3_y - q1_y
    lo_y, hi_y = q1_y - 1.5 * iqr_y, q3_y + 1.5 * iqr_y
    yrs_out_mask = ever_mask & ((df["Years_Smoking"] < lo_y) | (df["Years_Smoking"] > hi_y))
    for idx in df.index[yrs_out_mask]:
        outlier_lists[idx].append("Years_Smoking(EverSmokerSubgroup)")
    iqr_stats["Years_Smoking_Ever_Smokers"] = {
        "q1": q1_y,
        "q3": q3_y,
        "iqr": iqr_y,
        "lower_bound": round(lo_y, 2),
        "upper_bound": round(hi_y, 2),
        "total_outliers": int(yrs_out_mask.sum()),
    }

    df["Vital_IQR_Outlier_Count"] = [len(lst) for lst in outlier_lists]
    df["Vital_IQR_Outlier_Fields"] = ["; ".join(lst) if lst else "None" for lst in outlier_lists]
    df["Data_Quality_Status"] = np.where(
        df["BP_Consistency_Flag"] != "Valid (Systolic > Diastolic)",
        "Review: BP Consistency Flag",
        np.where(
            df["Vital_IQR_Outlier_Count"] > 0,
            "Valid (Statistical Outlier Retained)",
            "Valid",
        ),
    )

    # Save cleaned CSV with ISO dates
    df_out = df.copy()
    df_out["Diagnosis_Date"] = df_out["Diagnosis_Date"].dt.strftime("%Y-%m-%d")
    df_out["Age_Initiation_Gap"] = df_out["Age_Initiation_Gap"].apply(
        lambda x: "" if pd.isna(x) else str(int(x))
    )
    df_out.to_csv(CLEAN_CSV, index=False, encoding="utf-8")

    # Build comprehensive verification metrics dictionary
    summary = {
        "source_file": str(ORIG_CSV),
        "source_sha256": orig_sha,
        "cleaned_file": str(CLEAN_CSV),
        "cleaned_sha256": sha256_file(CLEAN_CSV),
        "record_counts": {
            "raw_rows": int(len(df_raw)),
            "cleaned_rows": int(len(df)),
            "duplicate_patient_ids": int(df_raw["Patient_ID"].str.strip().str.upper().duplicated().sum()),
            "exact_duplicate_rows": int(df_raw.duplicated().sum()),
            "bp_consistency_valid": int((df["BP_Consistency_Flag"] == "Valid (Systolic > Diastolic)").sum()),
            "bp_systolic_lt_diastolic": int((df["Systolic_BP_mmHg"] < df["Diastolic_BP_mmHg"]).sum()),
            "bp_systolic_eq_diastolic": int((df["Systolic_BP_mmHg"] == df["Diastolic_BP_mmHg"]).sum()),
            "records_with_any_vital_iqr_outlier": int((df["Vital_IQR_Outlier_Count"] > 0).sum()),
        },
        "iqr_stats": iqr_stats,
        "kpis": {
            "total_patients": int(len(df)),
            "current_smokers": int((df["Smoking_Status"] == "Current Smoker").sum()),
            "former_smokers": int((df["Smoking_Status"] == "Former Smoker").sum()),
            "never_smokers": int((df["Smoking_Status"] == "Never Smoked").sum()),
            "smoking_rate_pct": round(float((df["Smoking_Status"] == "Current Smoker").mean() * 100), 2),
            "former_smoker_rate_pct": round(float((df["Smoking_Status"] == "Former Smoker").mean() * 100), 2),
            "never_smoker_rate_pct": round(float((df["Smoking_Status"] == "Never Smoked").mean() * 100), 2),
            "avg_age": round(float(df["Age"].mean()), 2),
            "avg_cholesterol": round(float(df["Total_Cholesterol_mg_dL"].mean()), 2),
            "max_cholesterol": int(df["Total_Cholesterol_mg_dL"].max()),
            "min_cholesterol": int(df["Total_Cholesterol_mg_dL"].min()),
            "avg_systolic_bp": round(float(df["Systolic_BP_mmHg"].mean()), 2),
            "avg_diastolic_bp": round(float(df["Diastolic_BP_mmHg"].mean()), 2),
            "avg_bmi": round(float(df["BMI"].mean()), 2),
            "avg_resting_hr": round(float(df["Resting_Heart_Rate_bpm"].mean()), 2),
            "avg_cigs_per_day_all": round(float(df["Cigarettes_Per_Day"].mean()), 2),
            "avg_cigs_per_day_current_smokers": round(float(df.loc[curr_mask, "Cigarettes_Per_Day"].mean()), 2),
            "highest_cigs_per_day": int(df["Cigarettes_Per_Day"].max()),
            "avg_years_smoking_all": round(float(df["Years_Smoking"].mean()), 2),
            "avg_years_smoking_ever_smokers": round(float(df.loc[ever_mask, "Years_Smoking"].mean()), 2),
            "patients_with_diagnosed_conditions": int(df["Has_Diagnosed_Condition"].sum()),
            "patients_without_diagnosed_conditions": int((~df["Has_Diagnosed_Condition"]).sum()),
            "health_condition_pct": round(float(df["Has_Diagnosed_Condition"].mean() * 100), 2),
            "patients_with_recorded_organ": int(df["Has_Recorded_Organ"].sum()),
            "patients_without_recorded_organ": int((~df["Has_Recorded_Organ"]).sum()),
        },
    }

    with open(AUDIT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("CLEANED CSV WRITTEN:", CLEAN_CSV)
    print("AUDIT JSON WRITTEN:", AUDIT_JSON)
    print(json.dumps(summary["record_counts"], indent=2))
    print(json.dumps(summary["iqr_stats"], indent=2))
    print(json.dumps(summary["kpis"], indent=2))


if __name__ == "__main__":
    main()
