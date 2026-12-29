let
    Source = Sales_Clean,
    // Problem 7: keep only rows whose store_id exists in Stores
    MatchedStores = Table.NestedJoin(Source, {"store_id"}, Stores, {"store_id"}, "store_match", JoinKind.Inner),
    RemovedMatchColumn = Table.RemoveColumns(MatchedStores, {"store_match"})
in
    RemovedMatchColumn
