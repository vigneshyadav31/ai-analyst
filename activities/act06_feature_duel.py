"""
Activity 06 - Feature-engineering duel (on Telco churn)
Same model, same data - a better analyst wins by feeding it better features.
Holds the model FIXED (Logistic Regression) and shows engineered features lift test AUC.
Punchline: a simple model + good features beats a fancy model on raw features.
Ships: a before/after metric table + the single feature that moved the needle most.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = os.path.dirname(os.path.dirname(__file__))
CHARTS = os.path.join(ROOT, "charts")
df = pd.read_csv(os.path.join(ROOT, "data", "telco_churn.csv"))
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
df = df.dropna(subset=["TotalCharges"]).reset_index(drop=True)
y = (df["Churn"] == "Yes").astype(int)
df = df.drop(columns=["customerID", "Churn"])

FIXED_MODEL = lambda: LogisticRegression(max_iter=2000)


def auc_for(frame, model_factory=FIXED_MODEL, seed=42):
    cat = frame.select_dtypes(include="object").columns.tolist()
    num = frame.select_dtypes(include="number").columns.tolist()
    pre = ColumnTransformer([("num", StandardScaler(), num),
                             ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
    pipe = Pipeline([("pre", pre), ("clf", model_factory())])
    Xtr, Xte, ytr, yte = train_test_split(frame, y, test_size=0.25, random_state=seed, stratify=y)
    pipe.fit(Xtr, ytr)
    return roc_auc_score(yte, pipe.predict_proba(Xte)[:, 1])


# ---- baseline: raw features, fixed model ----
base_auc = auc_for(df)

# ---- engineer features ----
SERVICES = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport",
            "StreamingTV", "StreamingMovies"]
eng = df.copy()
eng["num_services"] = (eng[SERVICES] == "Yes").sum(axis=1)              # how invested they are
eng["charge_per_tenure"] = eng["TotalCharges"] / eng["tenure"].clip(lower=1)
eng["monthly_to_total_ratio"] = eng["MonthlyCharges"] / eng["TotalCharges"].clip(lower=1)  # newness
eng["tenure_bucket"] = pd.cut(eng["tenure"], [-1, 6, 12, 24, 48, 100],
                              labels=["0-6m", "6-12m", "1-2y", "2-4y", "4y+"]).astype(str)
eng["is_new_highbill"] = ((eng["tenure"] <= 6) & (eng["MonthlyCharges"] >= 70)).astype(int)
new_feats = ["num_services", "charge_per_tenure", "monthly_to_total_ratio",
             "tenure_bucket", "is_new_highbill"]
eng_auc = auc_for(eng)

# ---- which single engineered feature helped most? add them one at a time ----
print("Adding engineered features one at a time (fixed Logistic Regression):")
print(f"  baseline (raw)                 AUC = {base_auc:.4f}")
single_gains = {}
for f in new_feats:
    a = auc_for(df.assign(**{f: eng[f]}))
    single_gains[f] = a - base_auc
    print(f"  + {f:24s} AUC = {a:.4f}  ({a-base_auc:+.4f})")
best_feat = max(single_gains, key=single_gains.get)

# ---- punchline: simple+features vs fancy+raw ----
fancy_raw_auc = auc_for(df, lambda: RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1))

print("\n" + "=" * 70)
print("SHIP THIS - before / after table")
print("=" * 70)
rows = [
    ("Logistic Regression", "raw features", base_auc),
    ("Logistic Regression", "+ engineered features", eng_auc),
    ("Random Forest (fancy)", "raw features", fancy_raw_auc),
]
print(f"  {'model':<24}{'features':<26}{'test AUC':>9}")
for m, f, a in rows:
    print(f"  {m:<24}{f:<26}{a:>9.4f}")
print(f"\n  Engineering lifted the SAME model by {(eng_auc-base_auc):+.4f} AUC "
      f"({(eng_auc-base_auc)/base_auc*100:+.1f}%).")
verdict = "BEATS" if eng_auc >= fancy_raw_auc else "rivals"
print(f"  Simple model + good features ({eng_auc:.4f}) {verdict} the fancy model on raw data ({fancy_raw_auc:.4f}).")
print(f"  Single most valuable feature: '{best_feat}' ({single_gains[best_feat]:+.4f} AUC on its own).")

# ============ chart ============
fig, ax = plt.subplots(figsize=(7.5, 4.5))
labels = ["LogReg\nraw", "LogReg\n+features", "RandomForest\nraw"]
vals = [base_auc, eng_auc, fancy_raw_auc]
bars = ax.bar(labels, vals, color=["#95a5a6", "#27ae60", "#2980b9"])
ax.set_ylim(0.78, max(vals) + 0.01); ax.set_ylabel("Test AUC")
ax.set_title("Features beat fancy models", fontweight="bold")
ax.bar_label(bars, fmt="%.4f")
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act06_feature_duel.png"), dpi=110); plt.close()
print("\nSaved chart -> charts/act06_feature_duel.png")
