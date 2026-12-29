let
    // ---------- Helper functions ----------
    // Precision.Decimal keeps exact paise. The normal precision can add tiny errors
    Multiply = (a, b) => Value.Multiply(a, b, Precision.Decimal),
    Subtract = (a, b) => Value.Subtract(a, b, Precision.Decimal),
    Total = (values as list) => List.Sum(values, Precision.Decimal),

    // Count the rows of a table that pass a test
    CountRows = (rows as table, test as function) as number => Table.RowCount(Table.SelectRows(rows, test)),

    // Count exact duplicate rows
    CountDuplicates = (rows as table) as number => Table.RowCount(rows) - Table.RowCount(Table.Distinct(rows)),

    // Count different values in one column
    CountDistinct = (rows as table, column as text) as number =>
        Table.RowCount(Table.Distinct(Table.SelectColumns(rows, {column}))),

    // Count the raw rows whose value was changed by the cleaning.
    // The clean column can have a new name, such as Category for category
    CountChanged = (raw as table, clean as table, key as text, rawColumn as text, cleanColumn as text) as number =>
        let
            Joined = Table.NestedJoin(Table.Distinct(raw), {key}, clean, {key}, "clean_row", JoinKind.LeftOuter),
            Changed = Table.SelectRows(
                Joined,
                each Record.Field(_, rawColumn) <> Record.Field([clean_row]{0}, cleanColumn)
            )
        in
            Table.RowCount(Changed),

    // Count empty cells in all columns of a table
    CountEmpty = (rows as table) as number =>
        List.Sum(
            List.Transform(
                Table.ColumnNames(rows),
                (column) => List.Count(List.Select(Table.Column(rows, column), each _ = null or _ = ""))
            )
        ),

    // Count values of the first list that do not exist in the second list
    CountMissing = (values as list, allowed as list) as number =>
        List.Count(List.Difference(List.Distinct(values), allowed)),

    // Add net sales and cost to each sales row
    AddAmounts = (rows as table) as table =>
        let
            WithNet = Table.AddColumn(
                rows,
                "net_sales",
                each Subtract(Multiply([quantity], [unit_price]), [discount_amount])
            ),
            WithCost = Table.AddColumn(WithNet, "total_cost", each Multiply([quantity], [unit_cost]))
        in
            WithCost,

    // ---------- Data, kept in memory so that it is calculated once ----------
    RawSales = Table.Buffer(Sales_Raw),
    UniqueRawSales = Table.Buffer(Table.Distinct(RawSales)),
    UniqueRawTargets = Table.Distinct(Targets_Raw),
    CleanSales = Table.Buffer(AddAmounts(Sales)),
    RejectedSales = Table.Buffer(AddAmounts(Sales_Rejected)),
    StoreIds = List.Buffer(Stores[store_id]),
    NetSales = Total(CleanSales[net_sales]),
    TotalCost = Total(CleanSales[total_cost]),

    // ---------- Checks: number, name, expected, actual ----------
    Checks = {
        {"1.01", "Raw sales: exact duplicates", 150, CountDuplicates(RawSales)},
        {"1.02", "Raw sales: blank discount", 200, CountRows(UniqueRawSales, each [discount_amount] = null or [discount_amount] = "")},
        {"1.03", "Raw sales: DD-MM-YYYY dates", 2000, CountRows(UniqueRawSales, each Text.At([sale_date], 2) = "-")},
        {"1.04", "Raw sales: untidy product_id", 100, CountRows(UniqueRawSales, each [product_id] <> Text.Upper(Text.Trim([product_id])))},
        {"1.05", "Raw sales: negative quantity", 50, CountRows(UniqueRawSales, each Text.StartsWith([quantity], "-"))},
        {"1.06", "Raw sales: price as text", 150, CountRows(UniqueRawSales, each Text.StartsWith([unit_price], "#(20B9)"))},
        {"1.07", "Raw sales: unknown store_id", 40, CountRows(UniqueRawSales, each not List.Contains(StoreIds, [store_id]))},
        {"1.08", "Raw products: category spelling", 6, CountChanged(Products_Raw, Products, "product_id", "category", "Category")},
        {"1.09", "Raw products: spaces in name", 5, CountChanged(Products_Raw, Products, "product_id", "product_name", "Product")},
        {"1.10", "Raw products: exact duplicates", 2, CountDuplicates(Products_Raw)},
        {"1.11", "Raw stores: old city name", 2, CountChanged(Stores_Raw, Stores, "store_id", "city", "City")},
        {"1.12", "Raw stores: region letter case", 2, CountChanged(Stores_Raw, Stores, "store_id", "region", "Region")},
        {"1.13", "Raw targets: month like Jan-2024", 48, CountRows(UniqueRawTargets, each Text.Length([target_month]) = 8)},
        {"1.14", "Raw targets: thousands separators", 20, CountRows(UniqueRawTargets, each Text.Contains([sales_target], ","))},
        {"1.15", "Raw targets: exact duplicates", 4, CountDuplicates(Targets_Raw)},

        {"2.1", "Raw rows: sales", 66396, Table.RowCount(RawSales)},
        {"2.2", "Raw rows: products", 102, Table.RowCount(Products_Raw)},
        {"2.3", "Raw rows: stores", 20, Table.RowCount(Stores_Raw)},
        {"2.4", "Raw rows: targets", 484, Table.RowCount(Targets_Raw)},

        {"3.1", "Clean rows: Sales", 66206, Table.RowCount(CleanSales)},
        {"3.2", "Clean rows: Sales_Rejected", 40, Table.RowCount(RejectedSales)},
        {"3.3", "Clean rows: Products", 100, Table.RowCount(Products)},
        {"3.4", "Clean rows: Stores", 20, Table.RowCount(Stores)},
        {"3.5", "Clean rows: Targets", 480, Table.RowCount(Targets)},

        {"4", "Net Sales", 60828227.05, NetSales},
        {"5", "Total Cost", 43180135.93, TotalCost},
        {"6", "Gross Profit", 17648091.12, Subtract(NetSales, TotalCost)},
        {"7", "Units Sold", 107618, List.Sum(CleanSales[quantity])},
        {"8", "Total Discount", 4413594.95, Total(CleanSales[discount_amount])},
        {"9", "Total Bills", 30388, CountDistinct(CleanSales, "bill_id")},
        {"10", "Sales Target", 61012500.00, Total(Targets[sales_target])},
        {"11.1", "Net Sales 2024", 29455764.55, Total(Table.SelectRows(CleanSales, each Date.Year([sale_date]) = 2024)[net_sales])},
        {"11.2", "Net Sales 2025", 31372462.50, Total(Table.SelectRows(CleanSales, each Date.Year([sale_date]) = 2025)[net_sales])},
        {"12", "Net Sales of Sales_Rejected", 33171.20, Total(RejectedSales[net_sales])},

        {"13.1", "Sales: repeated bill_id + product_id", 0, CountDuplicates(Table.SelectColumns(CleanSales, {"bill_id", "product_id"}))},
        {"13.2", "Targets: repeated store_id + target_month", 0, CountDuplicates(Table.SelectColumns(Targets, {"store_id", "target_month"}))},
        {"14.1", "Sales: product_id not in Products", 0, CountMissing(CleanSales[product_id], Products[product_id])},
        {"14.2", "Targets: store_id not in Stores", 0, CountMissing(Targets[store_id], StoreIds)},
        {"15.1", "First sale date", #date(2024, 1, 1), List.Min(CleanSales[sale_date])},
        {"15.2", "Last sale date", #date(2025, 12, 31), List.Max(CleanSales[sale_date])},
        {"16.1", "Sales: empty cells", 0, CountEmpty(CleanSales)},
        {"16.2", "Products: empty cells", 0, CountEmpty(Products)},
        {"16.3", "Stores: empty cells", 0, CountEmpty(Stores)},
        {"16.4", "Targets: empty cells", 0, CountEmpty(Targets)},
        {"17.1", "Number of categories", 8, CountDistinct(Products, "Category")},
        {"17.2", "Number of regions", 4, CountDistinct(Stores, "Region")},
        {"17.3", "Number of cities", 12, CountDistinct(Stores, "City")}
    },

    // ---------- Result ----------
    // Show a value as text without rounding it
    Show = (value) as text =>
        if value = null then
            "null"
        else if value is date then
            Date.ToText(value, [Format = "yyyy-MM-dd", Culture = "en-US"])
        else
            Text.From(value, "en-US"),

    // Numbers must match exactly. An error in a query is shown and counts as FAIL
    ToRecord = (item as list) as record =>
        let
            Attempt = try item{3},
            IsEqual =
                if Attempt[HasError] then
                    false
                else if Attempt[Value] is number and item{2} is number then
                    Subtract(Attempt[Value], item{2}) = 0
                else
                    Attempt[Value] = item{2}
        in
            [
                check_no = item{0},
                check_name = item{1},
                expected = Show(item{2}),
                actual = if Attempt[HasError] then "Error: " & Attempt[Error][Message] else Show(Attempt[Value]),
                result = if IsEqual then "PASS" else "FAIL"
            ],
    Result = Table.FromRecords(
        List.Transform(Checks, ToRecord),
        type table [check_no = text, check_name = text, expected = text, actual = text, result = text]
    )
in
    Result
