let
    // Choose the format from the pattern of the text. Any other pattern gives an error
    ParseMonth = (value as text) as date =>
        if Text.Length(value) = 8 and Text.At(value, 3) = "-" then
            // Jan-2024 becomes 01-Jan-2024. en-US gives fixed short month names
            Date.FromText("01-" & value, [Format = "dd-MMM-yyyy", Culture = "en-US"])
        else if Text.Length(value) = 10 and Text.At(value, 4) = "-" then
            Date.FromText(value, [Format = "yyyy-MM-dd", Culture = "en-US"])
        else
            error "Unknown month format: " & value,
    Source = Targets_Raw,
    // Problem 15: keep one copy of exact duplicate rows
    RemovedDuplicates = Table.Distinct(Source),
    // Problem 13: turn both month formats into the first day of the month
    ConvertedMonth = Table.TransformColumns(RemovedDuplicates, {{"target_month", ParseMonth, type date}}),
    // Problem 14: remove the thousands separators, such as 1,46,000.00
    RemovedCommas = Table.TransformColumns(
        ConvertedMonth,
        {{"sales_target", each Text.Remove(_, {","}), type text}}
    ),
    // Currency.Type is the Fixed decimal number type
    SetTypes = Table.TransformColumnTypes(
        RemovedCommas,
        {{"store_id", type text}, {"target_month", type date}, {"sales_target", Currency.Type}},
        "en-US"
    )
in
    SetTypes
