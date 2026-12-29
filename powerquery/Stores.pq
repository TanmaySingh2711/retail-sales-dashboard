let
    // Every accepted city name and its correct form. The last two rows are old names
    CityMap = #table(
        {"raw_value", "clean_value"},
        {
            {"Delhi", "Delhi"},
            {"Jaipur", "Jaipur"},
            {"Lucknow", "Lucknow"},
            {"Chandigarh", "Chandigarh"},
            {"Bengaluru", "Bengaluru"},
            {"Chennai", "Chennai"},
            {"Hyderabad", "Hyderabad"},
            {"Kolkata", "Kolkata"},
            {"Bhubaneswar", "Bhubaneswar"},
            {"Mumbai", "Mumbai"},
            {"Pune", "Pune"},
            {"Ahmedabad", "Ahmedabad"},
            {"Bangalore", "Bengaluru"},
            {"Bombay", "Mumbai"}
        }
    ),
    Source = Stores_Raw,
    // No duplicates are expected here. This step protects later refreshes
    RemovedDuplicates = Table.Distinct(Source),
    // Problem 11: look up the correct city. A name that is not in the map gives an error
    FixedCity = Table.TransformColumns(
        RemovedDuplicates,
        {{"city", each CityMap{[raw_value = _]}[clean_value], type text}}
    ),
    // Problem 12: north and EAST become North and East
    FixedRegion = Table.TransformColumns(FixedCity, {{"region", Text.Proper, type text}}),
    SetTypes = Table.TransformColumnTypes(
        FixedRegion,
        {
            {"store_id", type text},
            {"store_name", type text},
            {"region", type text},
            {"state", type text},
            {"city", type text},
            {"store_type", type text}
        }
    ),
    // Power BI added this step when the columns were renamed in the model
    #"Renamed Columns" = Table.RenameColumns(SetTypes, {{"city", "City"}, {"store_name", "Store"}, {"region", "Region"}, {"state", "State"}, {"store_type", "Store Type"}})
in
    #"Renamed Columns"
