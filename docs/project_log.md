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

## Step 3 - 2027-01-01
- Created 6 NBA domain knowledge files in backend/knowledge/
- Built LangChain + sentence-transformers + FAISS retrieval pipeline in backend/rag.py (10 chunks indexed)
- Verified grounded retrieval and source snippets
