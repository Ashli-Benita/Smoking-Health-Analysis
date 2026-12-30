// Dim_Smoking_Status Power Query Script
let
    Source = Table.FromRows(
        {
            {"Current Smoker", 1, "#DC2626", "Active Smoking"},
            {"Former Smoker", 2, "#F59E0B", "Past Smoking History"},
            {"Never Smoked", 3, "#0D9488", "No Smoking History"}
        },
        type table [Smoking_Status = text, Smoking_Status_Sort = Int64.Type, Status_Color_Hex = text, Status_Group_Note = text]
    )
in
    Source
