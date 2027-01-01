# HoopsIQ Project Log

## Project
NBA Game Outcome Predictor (2015-16 season onwards)

## Dataset
Kaggle NBA Dataset: Box Scores and Stats (eoinamoore), Version 590, CC0

## Step 0 - 2027-01-01
- Created project directory structure
- Moved 5 raw CSV files into data/raw/
- Added .gitignore and .env.example
- Created project log and README skeleton

## Step 1 - 2027-01-01
- Filtered Regular Season games from 2015-10-27 onward (13,601 games)
- Removed score ties, derived homeWin, neutral_site, nba_cup flags
- Engineered leak-free rolling features with shift(1) before rolling(10)
- Saved games_clean.csv (13,601 rows) and model_data.csv (12,156 rows)
- Documented schema in docs/data_dictionary.md
