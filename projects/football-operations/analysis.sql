-- One row per team per fixture; schedule at UTC date precision.
WITH team_fixture AS (
  SELECT fixture_id, match_date, home_team AS team, away_team AS opponent,
         'Home' AS venue, home_goals AS goals_for, away_goals AS goals_against FROM fixtures
  UNION ALL
  SELECT fixture_id, match_date, away_team, home_team, 'Away', away_goals, home_goals FROM fixtures
), with_prior AS (
  SELECT *, LAG(match_date) OVER (PARTITION BY team ORDER BY match_date, fixture_id) AS prior_date
  FROM team_fixture
)
SELECT a.*, CAST(julianday(a.match_date)-julianday(a.prior_date) AS INTEGER) AS rest_days,
       (SELECT COUNT(*) FROM team_fixture b
        WHERE b.team = a.team AND b.match_date < a.match_date
          AND b.match_date >= date(a.match_date,'-14 days')) AS prior_14,
       CASE WHEN goals_for > goals_against THEN 3
            WHEN goals_for = goals_against THEN 1 ELSE 0 END AS points
FROM with_prior a
ORDER BY a.team,a.match_date,a.fixture_id;
