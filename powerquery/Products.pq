let
    Source = Products_Raw,
    // Problem 10: keep one copy of exact duplicate rows
    RemovedDuplicates = Table.Distinct(Source),
    // Problem 9: remove spaces at the start and end of the name
    TrimmedName = Table.TransformColumns(RemovedDuplicates, {{"product_name", Text.Trim, type text}}),
    // Problem 8: look up the correct category. A value that is not in the list gives an error
    AddedCleanCategory = Table.AddColumn(TrimmedName, "category_clean", each
        #table(
            {"raw_value", "clean_value"},
            {
                {"Electronics", "Electronics"},
                {"Grocery", "Grocery"},
                {"Clothing", "Clothing"},
                {"Footwear", "Footwear"},
                {"Home & Kitchen", "Home & Kitchen"},
                {"Beauty & Care", "Beauty & Care"},
                {"Sports & Fitness", "Sports & Fitness"},
                {"Stationery & Toys", "Stationery & Toys"},
                {"electronics", "Electronics"},
                {"Groceries", "Grocery"},
                {"CLOTHING", "Clothing"},
                {"Foot wear", "Footwear"},
                {"Home and Kitchen", "Home & Kitchen"},
                {"beauty & care", "Beauty & Care"}
            }
        ){[raw_value = [category]]}[clean_value]),
    RemovedOldCategory = Table.RemoveColumns(AddedCleanCategory, {"category"}),
    RenamedCategory = Table.RenameColumns(RemovedOldCategory, {{"category_clean", "category"}}),
    SetTypes = Table.TransformColumnTypes(RenamedCategory, {{"product_id", type text}, {"product_name", type text}, {"category", type text}}),
    // Power BI added this step when the columns were renamed in the model
    #"Renamed Columns" = Table.RenameColumns(SetTypes, {{"product_name", "Product"}, {"category", "Category"}})
in
    #"Renamed Columns"
