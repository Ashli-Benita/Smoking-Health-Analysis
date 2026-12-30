// Dim_Date Power Query Script (Dedicated Continuous Calendar 2021-01-01 to 2026-12-31)
let
    StartDate = #date(2021, 1, 1),
    EndDate = #date(2026, 12, 31),
    DayCount = Duration.Days(EndDate - StartDate) + 1,
    DateList = List.Dates(StartDate, DayCount, #duration(1, 0, 0, 0)),
    ToTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}, null, ExtraValues.Error),
    TypedDate = Table.TransformColumnTypes(ToTable, {{"Date", type date}}),
    AddYear = Table.AddColumn(TypedDate, "Year", each Date.Year([Date]), Int64.Type),
    AddQuarterNum = Table.AddColumn(AddYear, "Quarter_Number", each Date.QuarterOfYear([Date]), Int64.Type),
    AddQuarter = Table.AddColumn(AddQuarterNum, "Quarter", each "Q" & Number.ToText([Quarter_Number]), type text),
    AddMonthNum = Table.AddColumn(AddQuarter, "Month_Number", each Date.Month([Date]), Int64.Type),
    AddMonthName = Table.AddColumn(AddMonthNum, "Month_Name", each Date.MonthName([Date]), type text),
    AddMonthShort = Table.AddColumn(AddMonthName, "Month_Short", each Text.Start([Month_Name], 3), type text),
    AddYearMonth = Table.AddColumn(AddMonthShort, "Year_Month", each Number.ToText([Year]) & "-" & Text.PadStart(Number.ToText([Month_Number]), 2, "0"), type text),
    AddYearMonthSort = Table.AddColumn(AddYearMonth, "Year_Month_Sort", each [Year] * 100 + [Month_Number], Int64.Type),
    AddDay = Table.AddColumn(AddYearMonthSort, "Day", each Date.Day([Date]), Int64.Type),
    AddDayOfWeek = Table.AddColumn(AddDay, "Day_of_Week", each Date.DayOfWeek([Date], Day.Monday) + 1, Int64.Type),
    AddDayName = Table.AddColumn(AddDayOfWeek, "Day_Name", each Date.DayOfWeekName([Date]), type text),
    AddPartialYearFlag = Table.AddColumn(AddDayName, "Year_Coverage_Note", each if [Year] = 2026 then "2026 (Jan-Sep Observed)" else "Full Year", type text)
in
    AddPartialYearFlag
