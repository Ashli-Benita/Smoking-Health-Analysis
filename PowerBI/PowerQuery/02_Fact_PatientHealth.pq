// Fact_PatientHealth Power Query Script (reads Cleaned_Dataset via parameter pCleanedDatasetPath)
// Note: Omitting fixed Columns= lets Csv.Document dynamically adapt while explicit Table.SelectColumns validates schema.
let
    Source = Csv.Document(
        File.Contents(pCleanedDatasetPath),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TrimmedText = Table.TransformColumns(
        PromotedHeaders,
        {
            {"Patient_ID", each Text.Upper(Text.Trim(Text.From(_))), type text},
            {"Gender", each Text.Trim(Text.From(_)), type text},
            {"Region", each Text.Trim(Text.From(_)), type text},
            {"Smoking_Status", each Text.Trim(Text.From(_)), type text},
            {"Diagnosed_Organ", each Text.Trim(Text.From(_)), type text},
            {"Health_Condition", each Text.Trim(Text.From(_)), type text},
            {"Age_Group", each Text.Trim(Text.From(_)), type text},
            {"Cigarettes_Bucket", each Text.Trim(Text.From(_)), type text},
            {"Years_Smoking_Bucket", each Text.Trim(Text.From(_)), type text},
            {"BMI_Category", each Text.Trim(Text.From(_)), type text},
            {"Cholesterol_Band", each Text.Trim(Text.From(_)), type text},
            {"BP_Consistency_Flag", each Text.Trim(Text.From(_)), type text},
            {"Vital_IQR_Outlier_Fields", each Text.Trim(Text.From(_)), type text},
            {"Data_Quality_Status", each Text.Trim(Text.From(_)), type text}
        }
    ),
    FilteredValidIDs = Table.SelectRows(TrimmedText, each [Patient_ID] <> null and [Patient_ID] <> ""),
    DeduplicatedIDs = Table.Distinct(FilteredValidIDs, {"Patient_ID"}),
    TypedFact = Table.TransformColumnTypes(
        DeduplicatedIDs,
        {
            {"Patient_ID", type text},
            {"Age", Int64.Type},
            {"Gender", type text},
            {"Region", type text},
            {"Diagnosis_Date", type date},
            {"Smoking_Status", type text},
            {"Cigarettes_Per_Day", Int64.Type},
            {"Years_Smoking", Int64.Type},
            {"Diagnosed_Organ", type text},
            {"Health_Condition", type text},
            {"Total_Cholesterol_mg_dL", Int64.Type},
            {"Systolic_BP_mmHg", Int64.Type},
            {"Diastolic_BP_mmHg", Int64.Type},
            {"BMI", type number},
            {"Resting_Heart_Rate_bpm", Int64.Type},
            {"Age_Group", type text},
            {"Estimated_Current_Pack_Years", type number},
            {"Cigarettes_Bucket", type text},
            {"Cigarettes_Bucket_Sort", Int64.Type},
            {"Years_Smoking_Bucket", type text},
            {"Years_Smoking_Bucket_Sort", Int64.Type},
            {"BMI_Category", type text},
            {"BMI_Category_Sort", Int64.Type},
            {"Cholesterol_Band", type text},
            {"Cholesterol_Band_Sort", Int64.Type},
            {"Has_Recorded_Organ", type logical},
            {"Has_Diagnosed_Condition", type logical},
            {"BP_Consistency_Flag", type text},
            {"Age_Initiation_Gap", Int64.Type},
            {"Vital_IQR_Outlier_Count", Int64.Type},
            {"Vital_IQR_Outlier_Fields", type text},
            {"Data_Quality_Status", type text}
        },
        "en-US"
    ),
    SelectedColumns = Table.SelectColumns(
        TypedFact,
        {
            "Patient_ID", "Age", "Gender", "Region", "Diagnosis_Date",
            "Smoking_Status", "Cigarettes_Per_Day", "Years_Smoking",
            "Diagnosed_Organ", "Health_Condition",
            "Total_Cholesterol_mg_dL", "Systolic_BP_mmHg", "Diastolic_BP_mmHg",
            "BMI", "Resting_Heart_Rate_bpm", "Age_Group",
            "Estimated_Current_Pack_Years",
            "Cigarettes_Bucket", "Cigarettes_Bucket_Sort",
            "Years_Smoking_Bucket", "Years_Smoking_Bucket_Sort",
            "BMI_Category", "BMI_Category_Sort",
            "Cholesterol_Band", "Cholesterol_Band_Sort",
            "Has_Recorded_Organ", "Has_Diagnosed_Condition",
            "BP_Consistency_Flag", "Age_Initiation_Gap",
            "Vital_IQR_Outlier_Count", "Vital_IQR_Outlier_Fields", "Data_Quality_Status"
        }
    ),
    RenamedToStarSchema = Table.RenameColumns(
        SelectedColumns,
        {
            {"Total_Cholesterol_mg_dL", "Cholesterol"},
            {"Systolic_BP_mmHg", "Systolic_BP"},
            {"Diastolic_BP_mmHg", "Diastolic_BP"},
            {"Resting_Heart_Rate_bpm", "Resting_Heart_Rate"}
        }
    )
in
    RenamedToStarSchema
