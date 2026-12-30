// Dim_Gender Power Query Script
let
    Source = Table.FromRows(
        {
            {"Male", 1},
            {"Female", 2},
            {"Other", 3}
        },
        type table [Gender = text, Gender_Sort = Int64.Type]
    )
in
    Source
