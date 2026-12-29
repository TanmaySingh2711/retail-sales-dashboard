let
    // Read the CSV as UTF-8 (65001), so that the rupee sign is correct
    Source = Csv.Document(
        File.Contents(pDataFolder & "products.csv"),
        [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    // Use the first row as column names. No types are set, so every column stays text
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true])
in
    PromotedHeaders
