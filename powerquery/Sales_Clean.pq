let
    // Choose the format from the pattern of the text. Any other pattern gives an error
    ParseDate = (value as text) as date =>
        if Text.Length(value) = 10 and Text.At(value, 4) = "-" then
            Date.FromText(value, [Format = "yyyy-MM-dd", Culture = "en-US"])
        else if Text.Length(value) = 10 and Text.At(value, 2) = "-" then
            Date.FromText(value, [Format = "dd-MM-yyyy", Culture = "en-US"])
        else
            error "Unknown date format: " & value,
    Source = Sales_Raw,
    // Problem 1: keep one copy of exact duplicate rows
    RemovedDuplicates = Table.Distinct(Source),
    // Problem 4: remove extra spaces and use upper case
    FixedProductId = Table.TransformColumns(
        RemovedDuplicates,
        {{"product_id", each Text.Upper(Text.Trim(_)), type text}}
    ),
    // Problem 2: a blank discount means that no discount was recorded (assumption)
    FilledDiscount = Table.TransformColumns(
        FixedProductId,
        {{"discount_amount", each if _ = null or _ = "" then "0" else _, type text}}
    ),
    // Problem 3: turn both date formats into real dates
    ConvertedDate = Table.TransformColumns(FilledDiscount, {{"sale_date", ParseDate, type date}}),
    // Problem 6: remove the rupee sign, #(20B9), and the thousands separators
    CleanedPrice = Table.TransformColumns(
        ConvertedDate,
        {{"unit_price", each Text.Remove(_, {"#(20B9)", ","}), type text}}
    ),
    // Problem 5: the business has no returns, so a minus sign is a mistake (assumption)
    FixedQuantity = Table.TransformColumns(
        CleanedPrice,
        {{"quantity", each Number.Abs(Number.FromText(_, "en-US")), Int64.Type}}
    ),
    // Currency.Type is the Fixed decimal number type
    SetTypes = Table.TransformColumnTypes(
        FixedQuantity,
        {
            {"bill_id", type text},
            {"sale_date", type date},
            {"store_id", type text},
            {"product_id", type text},
            {"quantity", Int64.Type},
            {"unit_price", Currency.Type},
            {"discount_amount", Currency.Type},
            {"unit_cost", Currency.Type}
        },
        "en-US"
    )
in
    SetTypes
