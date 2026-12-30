// Dim_Age_Group Power Query Script (18-29, 30-39, 40-49, 50-59, 60-69, 70+)
let
    Source = Table.FromRows(
        {
            {"18-29", 1, 18, 29},
            {"30-39", 2, 30, 39},
            {"40-49", 3, 40, 49},
            {"50-59", 4, 50, 59},
            {"60-69", 5, 60, 69},
            {"70+", 6, 70, 120}
        },
        type table [Age_Group = text, Age_Group_Sort = Int64.Type, Min_Age = Int64.Type, Max_Age = Int64.Type]
    )
in
    Source
