import pandas as pd
import numpy as np
from pathlib import Path

raw = Path("data/raw")
proc = Path("data/processed")
proc.mkdir(parents=True, exist_ok=True)

def get_season(dates):
    yr = np.where(dates.dt.month >= 9, dates.dt.year, dates.dt.year - 1)
    return pd.Series([f"{y}-{str(y + 1)[2:]}" for y in yr], index=dates.index)

games = pd.read_csv(raw / "Games.csv", low_memory=False)
games["gameDate"] = pd.to_datetime(games["gameDate"], errors="coerce")
games = games[
    (games["gameType"] == "Regular Season") &
    (games["gameDate"] >= "2015-10-27") &
    (games["homeScore"] != games["awayScore"])
].copy()
games["homeWin"] = (games["winner"] == games["hometeamId"]).astype(int)
games["season"] = get_season(games["gameDate"])
games["neutral_site"] = (
    (games["gameSubtype"] == "Global Games") |
    games["gameLabel"].fillna("").str.contains("Mexico City|Paris|London", case=False)
).astype(int)
games["nba_cup"] = games["gameSubtype"].fillna("").isin(["in-season", "in-season-knockout"]).astype(int)
games = games.sort_values("gameDate").reset_index(drop=True)

keep_display = [
    "gameId", "gameDate", "season", "hometeamId", "hometeamName", "awayteamId", "awayteamName",
    "homeScore", "awayScore", "homeWin", "neutral_site", "nba_cup", "arenaName", "attendance"
]
games[keep_display].to_csv(proc / "games_clean.csv", index=False)

team = pd.read_csv(
    raw / "TeamStatistics.csv",
    usecols=[
        "gameId", "gameDate", "teamId", "opponentTeamId", "home", "win",
        "teamScore", "opponentScore", "fieldGoalsPercentage", "threePointersAttempted",
        "reboundsTotal", "turnovers", "assists", "gameType"
    ],
    low_memory=False
)
team["gameDate"] = pd.to_datetime(team["gameDate"], errors="coerce")
team = team[
    (team["gameType"] == "Regular Season") &
    (team["gameDate"] >= "2015-10-27")
].copy()
team["season"] = get_season(team["gameDate"])
team["point_diff"] = team["teamScore"] - team["opponentScore"]
team = team.sort_values(["teamId", "gameDate"]).reset_index(drop=True)

g = team.groupby("teamId", group_keys=False)
team["rest_days"] = g["gameDate"].diff().dt.days.fillna(7).clip(0, 14)
team["win_10"] = g["win"].transform(lambda s: s.shift(1).rolling(10, min_periods=1).mean())
team["diff_10"] = g["point_diff"].transform(lambda s: s.shift(1).rolling(10, min_periods=1).mean())
team["fg_pct_10"] = g["fieldGoalsPercentage"].transform(lambda s: s.shift(1).rolling(10, min_periods=1).mean())
team["win_pct_prior"] = g["win"].transform(lambda s: s.shift(1).expanding().mean())

pair_min = np.minimum(team["teamId"], team["opponentTeamId"])
pair_max = np.maximum(team["teamId"], team["opponentTeamId"])
team["pair_key"] = pair_min.astype(str) + "_" + pair_max.astype(str)
team["min_team_won"] = np.where(team["teamId"] == pair_min, team["win"], 1 - team["win"])
team = team.sort_values(["pair_key", "gameDate"]).reset_index(drop=True)
team["h2h_min_win_pct"] = team.groupby("pair_key", group_keys=False)["min_team_won"].transform(
    lambda s: s.shift(1).expanding().mean()
)
team["h2h_home_win_pct"] = np.where(team["teamId"] == pair_min, team["h2h_min_win_pct"], 1 - team["h2h_min_win_pct"])

home = team[team["home"] == 1][[
    "gameId", "rest_days", "win_10", "diff_10", "fg_pct_10", "win_pct_prior", "h2h_home_win_pct"
]].rename(columns={
    "rest_days": "home_rest_days",
    "win_10": "home_win_10",
    "diff_10": "home_diff_10",
    "fg_pct_10": "home_fg_pct_10",
    "win_pct_prior": "home_win_pct_prior"
})

away = team[team["home"] == 0][[
    "gameId", "rest_days", "win_10", "diff_10", "fg_pct_10", "win_pct_prior"
]].rename(columns={
    "rest_days": "away_rest_days",
    "win_10": "away_win_10",
    "diff_10": "away_diff_10",
    "fg_pct_10": "away_fg_pct_10",
    "win_pct_prior": "away_win_pct_prior"
})

model_df = (
    games[["gameId", "gameDate", "season", "hometeamId", "awayteamId", "homeWin", "neutral_site", "nba_cup"]]
    .merge(home, on="gameId", how="left")
    .merge(away, on="gameId", how="left")
    .dropna()
    .sort_values("gameDate")
    .reset_index(drop=True)
)
model_df["win_pct_diff_10"] = model_df["home_win_10"] - model_df["away_win_10"]
model_df["diff_diff_10"] = model_df["home_diff_10"] - model_df["away_diff_10"]
model_df.to_csv(proc / "model_data.csv", index=False)

print("games_clean:", games.shape[0], "rows", games.shape[1], "cols")
print("model_data:", model_df.shape[0], "rows", model_df.shape[1], "cols")
print("seasons:", sorted(model_df["season"].unique()))
print("home_win_rate:", round(model_df["homeWin"].mean(), 4))
print(model_df.head(2).to_string())
