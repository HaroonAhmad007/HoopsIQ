import json
import pickle
from pathlib import Path
import pandas as pd
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sys
sys.path.append(str(Path(__file__).resolve().parent))
from rag import ask_question

BASE = Path(__file__).resolve().parent.parent
games = pd.read_csv(BASE / "data/processed/games_clean.csv")
model_df = pd.read_csv(BASE / "data/processed/model_data.csv")
players = pd.read_csv(BASE / "data/processed/players_clean.csv", low_memory=False)
with open(BASE / "backend/model.pkl", "rb") as f:
    bundle = pickle.load(f)
with open(BASE / "docs/model_metrics.json") as f:
    metrics = json.load(f)

model = bundle["model"]
features = bundle["features"]

app = FastAPI(title="HoopsIQ API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PredictInput(BaseModel):
    hometeamId: int
    awayteamId: int
    neutral_site: int = 0
    nba_cup: int = 0
    home_rest_days: float = 2.0
    away_rest_days: float = 2.0

class AskInput(BaseModel):
    question: str

@app.get("/summary")
def get_summary():
    return {
        "total_games": int(len(games)),
        "seasons": sorted(games["season"].dropna().unique().tolist()),
        "home_win_rate": round(float(games["homeWin"].mean()), 4),
        "avg_home_score": round(float(games["homeScore"].mean()), 2),
        "avg_away_score": round(float(games["awayScore"].mean()), 2),
        "model_accuracy": metrics["random_forest"]["accuracy"],
        "baseline_accuracy": metrics["baseline_home"]["accuracy"],
        "feature_importance": metrics["feature_importance"][:5],
        "metrics": metrics
    }

@app.get("/games")
def get_games(season: str = None, team: str = None, limit: int = Query(50, le=500)):
    df = games.copy()
    if season and season != "All":
        df = df[df["season"] == season]
    if team and team != "All":
        df = df[(df["hometeamName"] == team) | (df["awayteamName"] == team)]
    df = df.sort_values("gameDate", ascending=False).head(limit)
    return df[["gameId", "gameDate", "season", "hometeamName", "awayteamName", "homeScore", "awayScore", "homeWin"]].to_dict(orient="records")

@app.get("/teams")
def get_teams():
    home = games.groupby(["hometeamId", "hometeamName"])["homeWin"].agg(["mean", "count"]).reset_index()
    rows = []
    for _, row in home.sort_values("mean", ascending=False).iterrows():
        rows.append({"teamId": int(row["hometeamId"]), "team": row["hometeamName"], "home_win_rate": round(float(row["mean"]), 4), "games": int(row["count"])})
    return rows

@app.get("/players")
def get_players(limit: int = 50):
    df = players[players["nbaFlag"] == 1].drop_duplicates(subset=["personId"]).head(limit)
    df = df.fillna("")
    return df[["personId", "firstName", "lastName", "country", "heightInches", "bodyWeightLbs", "fromYear", "toYear"]].to_dict(orient="records")

@app.post("/predict")
def predict(payload: PredictInput):
    hist = model_df[
        (model_df["hometeamId"] == payload.hometeamId) &
        (model_df["awayteamId"] == payload.awayteamId)
    ].sort_values("gameDate")
    if len(hist) > 0:
        last = hist.iloc[-1]
    else:
        h_rows = model_df[model_df["hometeamId"] == payload.hometeamId].sort_values("gameDate")
        a_rows = model_df[model_df["awayteamId"] == payload.awayteamId].sort_values("gameDate")
        h_last = h_rows.iloc[-1] if len(h_rows) else None
        a_last = a_rows.iloc[-1] if len(a_rows) else None
        vals = {f: 0.5 if "fg_pct" in f else 0.0 for f in features}
        if h_last is not None:
            vals["home_win_10"] = float(h_last["home_win_10"])
            vals["home_diff_10"] = float(h_last["home_diff_10"])
            vals["home_fg_pct_10"] = float(h_last["home_fg_pct_10"])
            vals["home_win_pct_prior"] = float(h_last["home_win_pct_prior"])
        if a_last is not None:
            vals["away_win_10"] = float(a_last["away_win_10"])
            vals["away_diff_10"] = float(a_last["away_diff_10"])
            vals["away_fg_pct_10"] = float(a_last["away_fg_pct_10"])
            vals["away_win_pct_prior"] = float(a_last["away_win_pct_prior"])
        vals["h2h_home_win_pct"] = 0.5
        vals["win_pct_diff_10"] = vals["home_win_10"] - vals["away_win_10"]
        vals["diff_diff_10"] = vals["home_diff_10"] - vals["away_diff_10"]
        row = pd.Series(vals)
    row = row.copy()
    row["neutral_site"] = payload.neutral_site
    row["nba_cup"] = payload.nba_cup
    row["home_rest_days"] = payload.home_rest_days
    row["away_rest_days"] = payload.away_rest_days
    X = pd.DataFrame([row[features].astype(float).values], columns=features)
    prob = float(model.predict_proba(X)[0][1])
    imp = metrics["feature_importance"][:5]
    return {
        "home_win_probability": round(prob, 4),
        "away_win_probability": round(1 - prob, 4),
        "prediction": "Home Win" if prob >= 0.5 else "Away Win",
        "top_factors": imp
    }

@app.post("/ask")
def ask(payload: AskInput):
    return ask_question(payload.question)
