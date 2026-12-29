let
    Source = Sales_Clean,
    // Problem 7: keep only rows whose store_id does not exist in Stores
    UnmatchedStores = Table.NestedJoin(Source, {"store_id"}, Stores, {"store_id"}, "store_match", JoinKind.LeftAnti),
    RemovedMatchColumn = Table.RemoveColumns(UnmatchedStores, {"store_match"})
in
    RemovedMatchColumn
