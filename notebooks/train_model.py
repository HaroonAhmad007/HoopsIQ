import json
import pickle
import pandas as pd
from pathlib import Path
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix

df = pd.read_csv("data/processed/model_data.csv", parse_dates=["gameDate"])
features = [
    "neutral_site", "nba_cup",
    "home_rest_days", "away_rest_days",
    "home_win_10", "away_win_10",
    "home_diff_10", "away_diff_10",
    "home_fg_pct_10", "away_fg_pct_10",
    "home_win_pct_prior", "away_win_pct_prior",
    "h2h_home_win_pct",
    "win_pct_diff_10", "diff_diff_10"
]
target = "homeWin"

train = df[df["season"] <= "2024-25"].copy()
test = df[df["season"] == "2025-26"].copy()
X_train, y_train = train[features], train[target]
X_test, y_test = test[features], test[target]

scaler = StandardScaler()
X_train_sc = scaler.fit_transform(X_train)
X_test_sc = scaler.transform(X_test)

models = {
    "baseline_home": DummyClassifier(strategy="most_frequent"),
    "logistic_regression": LogisticRegression(max_iter=1000, random_state=42),
    "random_forest": RandomForestClassifier(n_estimators=200, max_depth=8, random_state=42, n_jobs=-1)
}

results = {}
fitted = {}

for name, clf in models.items():
    if name == "logistic_regression":
        clf.fit(X_train_sc, y_train)
        preds = clf.predict(X_test_sc)
        probs = clf.predict_proba(X_test_sc)[:, 1]
    else:
        clf.fit(X_train, y_train)
        preds = clf.predict(X_test)
        probs = clf.predict_proba(X_test)[:, 1]
    cm = confusion_matrix(y_test, preds).tolist()
    results[name] = {
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "accuracy": round(float(accuracy_score(y_test, preds)), 4),
        "precision": round(float(precision_score(y_test, preds)), 4),
        "recall": round(float(recall_score(y_test, preds)), 4),
        "f1": round(float(f1_score(y_test, preds)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, probs)), 4),
        "confusion_matrix": cm
    }
    fitted[name] = clf

rf = fitted["random_forest"]
fi = sorted(
    [{"feature": f, "importance": round(float(v), 4)} for f, v in zip(features, rf.feature_importances_)],
    key=lambda x: x["importance"],
    reverse=True
)
results["feature_importance"] = fi

Path("backend").mkdir(exist_ok=True)
Path("docs").mkdir(exist_ok=True)
with open("backend/model.pkl", "wb") as f:
    pickle.dump({"model": rf, "features": features, "test_season": "2025-26"}, f)
with open("docs/model_metrics.json", "w") as f:
    json.dump(results, f, indent=2)

print("Train rows:", len(train), "Test rows:", len(test))
for k in ["baseline_home", "logistic_regression", "random_forest"]:
    r = results[k]
    print(f"{k}: acc={r['accuracy']} prec={r['precision']} rec={r['recall']} f1={r['f1']} auc={r['roc_auc']} cm={r['confusion_matrix']}")
print("Top 5 features:", fi[:5])
