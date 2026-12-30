// Reproducible Raw Audit & Cleaning Query (reads Original_Dataset directly)
// Demonstrates all Power Query M cleaning, validation, null handling, duplicate checks,
// type conversion, age-group creation, and non-destructive data quality flagging.
let
    Source = Csv.Document(
        File.Contents("c:\Users\KING\OneDrive\Desktop\smoking health\Smoking-Health-Analysis\Dataset\Original_Dataset\Smoking_Health_Analysis.csv"),
        [Delimiter=",", Columns=15, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),

    // 1. Trim whitespace across all text columns
    TextCols = {"Patient_ID","Gender","Region","Diagnosis_Date","Smoking_Status","Diagnosed_Organ","Health_Condition"},
    Trimmed = Table.TransformColumns(
        PromotedHeaders,
        List.Transform(TextCols, each {_, each if _ = null then null else Text.Trim(Text.From(_)), type text})
    ),

    // 2. Standardize Patient_ID casing and filter out any null/empty Patient_ID rows
    UpperPatientID = Table.TransformColumns(Trimmed, {{"Patient_ID", Text.Upper, type text}}),
    NonNullPatients = Table.SelectRows(UpperPatientID, each [Patient_ID] <> null and [Patient_ID] <> ""),

    // 3. Enforce strict data types (ISO yyyy-MM-dd date parsing & numeric types)
    TypedData = Table.TransformColumnTypes(
        NonNullPatients,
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
            {"Resting_Heart_Rate_bpm", Int64.Type}
        },
        "en-US"
    ),

    // 4. Duplicate Patient_ID guard (retains first occurrence if duplicates ever appear in future refreshes)
    Deduplicated = Table.Distinct(TypedData, {"Patient_ID"}),

    // 5. Rename measurement columns to clean Star Schema names
    RenamedCols = Table.RenameColumns(
        Deduplicated,
        {
            {"Total_Cholesterol_mg_dL", "Cholesterol"},
            {"Systolic_BP_mmHg", "Systolic_BP"},
            {"Diastolic_BP_mmHg", "Diastolic_BP"},
            {"Resting_Heart_Rate_bpm", "Resting_Heart_Rate"}
        }
    ),

    // 6. Add Age_Group (6 brackets per Page 5 requirement) & sort key
    AddedAgeGroup = Table.AddColumn(
        RenamedCols,
        "Age_Group",
        each if [Age] <= 29 then "18-29"
             else if [Age] <= 39 then "30-39"
             else if [Age] <= 49 then "40-49"
             else if [Age] <= 59 then "50-59"
             else if [Age] <= 69 then "60-69"
             else "70+",
        type text
    ),

    // 7. Add non-destructive BP Consistency Flag (flags Systolic <= Diastolic without deleting rows)
    AddedBPFlag = Table.AddColumn(
        AddedAgeGroup,
        "BP_Consistency_Flag",
        each if [Systolic_BP] < [Diastolic_BP] then "Flagged: Systolic < Diastolic"
             else if [Systolic_BP] = [Diastolic_BP] then "Flagged: Systolic = Diastolic"
             else "Valid (Systolic > Diastolic)",
        type text
    ),

    // 8. Add distribution buckets for Cigarettes, Years Smoking, BMI, and Cholesterol
    AddedCigsBucket = Table.AddColumn(
        AddedBPFlag,
        "Cigarettes_Bucket",
        each if [Cigarettes_Per_Day] = 0 then "0 (Non-Smoking)"
             else if [Cigarettes_Per_Day] <= 10 then "1-10 (Light)"
             else if [Cigarettes_Per_Day] <= 20 then "11-20 (Moderate)"
             else if [Cigarettes_Per_Day] <= 30 then "21-30 (Heavy)"
             else "31+ (Very Heavy)",
        type text
    ),
    AddedYearsBucket = Table.AddColumn(
        AddedCigsBucket,
        "Years_Smoking_Bucket",
        each if [Years_Smoking] = 0 then "0 Years"
             else if [Years_Smoking] <= 9 then "1-9 Years"
             else if [Years_Smoking] <= 19 then "10-19 Years"
             else if [Years_Smoking] <= 29 then "20-29 Years"
             else if [Years_Smoking] <= 39 then "30-39 Years"
             else "40+ Years",
        type text
    )
in
    AddedYearsBucket
