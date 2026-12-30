// Dim_Organ Power Query Script
let
    Source = Table.FromRows(
        {
            {"Lungs", 1, true, "Respiratory"},
            {"Heart", 2, true, "Cardiovascular"},
            {"Liver", 3, true, "Hepatic"},
            {"Kidneys", 4, true, "Renal"},
            {"No Recorded Organ Condition", 5, false, "None / Systemic Only"}
        },
        type table [Diagnosed_Organ = text, Organ_Sort = Int64.Type, Has_Recorded_Organ_Flag = logical, Organ_System = text]
    )
in
    Source
