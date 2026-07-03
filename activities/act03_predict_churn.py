"""
Activity 03 - Predict a category (Telco customer churn)
Flag who is about to cancel so the retention team calls them first.
Ships: a classifier, its confusion matrix, and a 'call these first' list with reasons.
Boss mode: cost-sensitive re-framing where missing a churner costs 10x a false alarm.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (ConfusionMatrixDisplay, classification_report,
                             confusion_matrix, recall_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = os.path.dirname(os.path.dirname(__file__))
CHARTS = os.path.join(ROOT, "charts")
df = pd.read_csv(os.path.join(ROOT, "data", "telco_churn.csv"))

# --- clean ---
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
df = df.dropna(subset=["TotalCharges"])
y = (df["Churn"] == "Yes").astype(int)
ids = df["customerID"]
X = df.drop(columns=["customerID", "Churn"])

print(f"Customers: {len(df):,}   Churn rate: {y.mean():.1%}  (imbalanced!)\n")

cat = X.select_dtypes("object").columns.tolist()
num = X.select_dtypes("number").columns.tolist()
pre = ColumnTransformer([
    ("num", StandardScaler(), num),
    ("cat", OneHotEncoder(handle_unknown="ignore"), cat),
])
clf = Pipeline([("pre", pre),
                ("rf", RandomForestClassifier(n_estimators=300, random_state=42,
                                              class_weight="balanced", n_jobs=-1))])

Xtr, Xte, ytr, yte, id_tr, id_te = train_test_split(
    X, y, ids, test_size=0.25, random_state=42, stratify=y)
clf.fit(Xtr, ytr)
proba = clf.predict_proba(Xte)[:, 1]

# --- default 0.5 threshold confusion matrix ---
pred = (proba >= 0.5).astype(int)
cm = confusion_matrix(yte, pred)
print("Confusion matrix @ threshold 0.5  (rows=actual, cols=predicted):")
print(f"               pred stay   pred churn")
print(f"  actual stay    {cm[0,0]:>6}      {cm[0,1]:>6}")
print(f"  actual churn   {cm[1,0]:>6}      {cm[1,1]:>6}")
print("\n", classification_report(yte, pred, target_names=["stay", "churn"]))

print("Is accuracy the right metric? NO.")
print("  - 73% of customers stay, so a 'predict everyone stays' model scores 73% accuracy")
print("    while catching ZERO churners. Useless to the retention team.")
print("  - RECALL on churners is what matters: of customers who WILL churn, how many do we flag?")
print(f"    Recall at 0.5 = {recall_score(yte, pred):.1%}\n")

# ============ BOSS MODE: cost-sensitive threshold ============
# Missing a churner (false negative) costs 10x a wasted retention call (false positive).
# Sweep the threshold to minimise total expected cost.
COST_FN, COST_FP = 10, 1
thresholds = np.linspace(0.05, 0.9, 86)
costs = []
for t in thresholds:
    p = (proba >= t).astype(int)
    c = confusion_matrix(yte, p)
    fn, fp = c[1, 0], c[0, 1]
    costs.append(fn * COST_FN + fp * COST_FP)
best_t = thresholds[int(np.argmin(costs))]
pred_cs = (proba >= best_t).astype(int)
cm_cs = confusion_matrix(yte, pred_cs)
print("BOSS MODE - cost-sensitive (miss a churner = 10x a false alarm):")
print(f"  Best threshold drops from 0.50 to {best_t:.2f}")
print(f"  Recall jumps {recall_score(yte, pred):.0%} -> {recall_score(yte, pred_cs):.0%} "
      f"(we now catch far more real churners)")
print(f"  Total expected cost: {min(costs):,} vs {costs[list(thresholds).index(thresholds[np.argmin(np.abs(thresholds-0.5))])]:,} at 0.5\n")

# ============ chart: confusion matrix ============
fig, ax = plt.subplots(figsize=(5, 4.5))
ConfusionMatrixDisplay(cm, display_labels=["stay", "churn"]).plot(ax=ax, cmap="Blues", colorbar=False)
ax.set_title("Churn confusion matrix (threshold 0.5)", fontweight="bold")
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act03_confusion_matrix.png"), dpi=110); plt.close()

# ============ chart: cost vs threshold ============
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(thresholds, costs, color="#8e44ad")
ax.axvline(best_t, color="red", ls="--", label=f"min-cost threshold = {best_t:.2f}")
ax.axvline(0.5, color="gray", ls=":", label="default 0.5")
ax.set_xlabel("Decision threshold"); ax.set_ylabel("Total cost (FN x10 + FP x1)")
ax.set_title("Cost-sensitive threshold tuning", fontweight="bold"); ax.legend()
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act03_cost_threshold.png"), dpi=110); plt.close()

# ============ 'CALL THESE FIRST' list with reasons ============
te = Xte.copy()
te["customerID"] = id_te.values
te["churn_prob"] = proba
te["actually_churned"] = yte.values
top20 = te.sort_values("churn_prob", ascending=False).head(20)


def reason(r):
    bits = []
    if r.get("Contract") == "Month-to-month": bits.append("month-to-month contract")
    if r.get("tenure", 99) <= 6: bits.append(f"new ({int(r['tenure'])} mo tenure)")
    if r.get("MonthlyCharges", 0) >= 80: bits.append(f"high bill (${r['MonthlyCharges']:.0f}/mo)")
    if r.get("InternetService") == "Fiber optic": bits.append("fiber (high-churn segment)")
    if r.get("TechSupport") == "No": bits.append("no tech support")
    return ", ".join(bits[:3]) or "multiple weak signals"


print("CALL THESE FIRST - top 20 churn risks:")
print(f"  {'customerID':<12} {'prob':>5}  reason")
for _, r in top20.iterrows():
    print(f"  {r['customerID']:<12} {r['churn_prob']:>4.0%}  {reason(r)}")

top20[["customerID", "churn_prob", "Contract", "tenure", "MonthlyCharges"]].to_csv(
    os.path.join(ROOT, "outputs", "act03_call_first_list.csv"), index=False)
print(f"\nSaved call-list -> outputs/act03_call_first_list.csv")
print("\nSHIP THIS: classifier + confusion matrix + a reasoned 'call these first' list. Done.")
