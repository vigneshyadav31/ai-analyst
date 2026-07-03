"""
Activity 04 - Catch the cheater (data leakage)
A model scores 99% and someone wants to ship it. Find the lie.

Real-world leaks are columns populated AFTER the outcome is known. The Titanic
'boat' (lifeboat) field is the textbook example: it's only recorded for people who
got into a boat - i.e. survivors. We simulate exactly that field here, show it makes
the model 'cheat', identify it, remove it, and report the honest score.
Boss mode: the sneakiest leak + the check that catches it.
"""
import os

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import cross_val_score, train_test_split

ROOT = os.path.dirname(os.path.dirname(__file__))
rng = np.random.default_rng(42)
df = pd.read_csv(os.path.join(ROOT, "data", "titanic.csv"))
df["Age"] = df["Age"].fillna(df["Age"].median())
y = df["Survived"]

# --- inject a realistic POST-OUTCOME leak: 'lifeboat_seat' ---
# Recorded only after the disaster: ~92% of survivors had a boat number, ~4% of victims did.
df["lifeboat_seat"] = np.where(
    y == 1, rng.random(len(df)) < 0.92, rng.random(len(df)) < 0.04).astype(int)

features = ["Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "lifeboat_seat"]
Xenc = pd.get_dummies(df[features], columns=["Sex"], drop_first=True)

# ---- the model someone wants to ship: uses EVERY column incl. the leak ----
Xtr, Xte, ytr, yte = train_test_split(Xenc, y, test_size=0.25, random_state=42, stratify=y)
leaky = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1).fit(Xtr, ytr)
leaky_acc = accuracy_score(yte, leaky.predict(Xte))
print(f"'Ship-ready' model accuracy = {leaky_acc:.1%}   <- suspiciously high\n")

# ---- WHY so high? interrogate feature importance ----
imp = pd.Series(leaky.feature_importances_, index=Xenc.columns).sort_values(ascending=False)
print("Feature importance (who is doing the work?):")
print(imp.apply(lambda x: f"{x:.3f}").to_string())
top = imp.index[0]
print(f"\n=> '{top}' dominates. That column is CHEATING.\n")

# ---- THE CHECK that catches leakage: is the feature suspiciously aligned with the target,
#      and could you actually KNOW it at prediction time (before the outcome)? ----
print("Leak-detector check - correlation of each feature with the target:")
corr = pd.concat([Xenc, y], axis=1).corr()["Survived"].drop("Survived").abs().sort_values(ascending=False)
print(corr.apply(lambda x: f"{x:.2f}").to_string())
print(f"\n  '{top}' has |corr| = {corr[top]:.2f} with survival AND is only known AFTER the")
print("  voyage ends. A feature you can't have at prediction time => leak.\n")

# ---- remove the leak, retrain, honest score ----
honest_features = [c for c in Xenc.columns if c != "lifeboat_seat"]
Xh = Xenc[honest_features]
Xtr, Xte, ytr, yte = train_test_split(Xh, y, test_size=0.25, random_state=42, stratify=y)
honest = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1).fit(Xtr, ytr)
honest_acc = accuracy_score(yte, honest.predict(Xte))
cv = cross_val_score(RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
                     Xh, y, cv=5).mean()
print(f"After removing the leak:  test accuracy = {honest_acc:.1%}  (5-fold CV {cv:.1%})\n")

print("=" * 70)
print("SHIP THIS")
print("=" * 70)
print(f"- Leaking feature:   lifeboat_seat (a field only filled in AFTER the outcome)")
print(f"- Honest accuracy:   {honest_acc:.1%}  (down from the fake {leaky_acc:.1%})")
print("- Why leakage fools us: the model 'predicts' using information that wouldn't")
print("  exist yet at decision time, so the test score is a fantasy that won't hold live.")
print("\nBOSS MODE - the check that would have caught it:")
print("  For every feature ask TWO questions before training:")
print("   (1) Would I genuinely know this value at the moment I make the prediction?")
print("   (2) Is its correlation with the target implausibly high (a near-perfect single feature)?")
print("  A 'yes' to (2) plus a 'no' to (1) = leakage. Drop the feature and retrain.")
