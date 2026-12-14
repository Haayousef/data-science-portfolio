// Create a text parameter named TeamFixturesCsvPath pointing to team_fixtures.csv.
let
    Source = Csv.Document(File.Contents(TeamFixturesCsvPath), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    NullRest = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"prior_date", "rest_days"}),
    Typed = Table.TransformColumnTypes(NullRest, {
        {"fixture_id", Int64.Type}, {"match_date", type date}, {"team", type text},
        {"opponent", type text}, {"venue", type text}, {"goals_for", Int64.Type},
        {"goals_against", Int64.Type}, {"prior_date", type date}, {"rest_days", Int64.Type},
        {"prior_14", Int64.Type}, {"points", Int64.Type}
    }, "en-GB")
in
    Typed
