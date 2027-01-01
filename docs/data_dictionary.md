# Data Dictionary

## games_clean.csv (13,601 rows)
- gameId: Unique NBA game identifier
- gameDate: Tip-off date and time
- season: NBA season label (2015-16 onward, Regular Season only)
- hometeamId / hometeamName: Home team identifier and display name
- awayteamId / awayteamName: Away team identifier and display name
- homeScore / awayScore: Final points scored
- homeWin: Target label (1 = home team won, 0 = away team won)
- neutral_site: 1 if played at a neutral/global site, else 0
- nba_cup: 1 if NBA Cup / In-Season Tournament game, else 0
- arenaName: Venue name
- attendance: Reported attendance (for EDA only, not model input)

## model_data.csv (12,156 rows)
- Rolling team features use shift(1) before rolling(10) to prevent leakage
- home_rest_days / away_rest_days: Days since previous game (clipped 0-14)
- home_win_10 / away_win_10: Rolling win rate over prior 10 games
- home_diff_10 / away_diff_10: Rolling average point differential over prior 10 games
- home_fg_pct_10 / away_fg_pct_10: Rolling field-goal percentage over prior 10 games
- home_win_pct_prior / away_win_pct_prior: Prior expanding win rate in current season
- h2h_home_win_pct: Prior head-to-head home win rate for this matchup
- win_pct_diff_10: home_win_10 minus away_win_10
- diff_diff_10: home_diff_10 minus away_diff_10
