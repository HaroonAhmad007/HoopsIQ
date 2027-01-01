# HoopsIQ Project Log

## Project
NBA Game Outcome Predictor (2015-16 season onwards)

## Dataset
Kaggle NBA Dataset: Box Scores and Stats (eoinamoore), Version 590, CC0

## Step 0 - 2027-01-01
- Created project directory structure and initialized Git
- Moved 5 raw CSV files into data/raw/
- Added .gitignore, .env.example, README.md, and docs skeletons

## Step 1 - 2027-01-01
- Filtered Regular Season games from 2015-10-27 onward (13,601 games)
- Derived homeWin, neutral_site, nba_cup and leak-free rolling features (shift before rolling)
- Saved games_clean.csv (13,601 rows) and model_data.csv (12,156 rows)
- Documented schema in docs/data_dictionary.md

## Step 2 - 2027-01-01
- Generated 10 EDA charts in docs/charts/
- Trained baseline, Logistic Regression, and Random Forest on chronological split (test 2025-26)
- Saved model.pkl (pickle) and docs/model_metrics.json

## Step 3 - 2027-01-01
- Created 6 NBA domain knowledge files in backend/knowledge/
- Built LangChain + sentence-transformers + FAISS retrieval pipeline in backend/rag.py (10 chunks indexed)
- Verified grounded retrieval and source snippets

## Step 4 - 2027-01-01
- Implemented FastAPI endpoints in backend/main.py (summary, games, teams, players, predict, ask)
- Added backend Dockerfile, requirements.txt, and processed data for deployment
