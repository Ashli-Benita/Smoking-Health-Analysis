// Dim_Region Power Query Script
let
    Source = Table.FromRows(
        {
            {"North", 1},
            {"West", 2},
            {"South", 3},
            {"East", 4},
            {"Central", 5}
        },
        type table [Region = text, Region_Sort = Int64.Type]
    )
in
    Source
