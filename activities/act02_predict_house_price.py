"""
Activity 02 - Predict a number (regression on California house prices)
A property startup wants to estimate prices. Train with a proper train/test split,
report test RMSE in dollars, and name the top-5 price drivers in plain English.
Boss mode: engineer two new features and prove the gain on the held-out test set.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.datasets import fetch_california_housing
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

ROOT = os.path.dirname(os.path.dirname(__file__))
CHARTS = os.path.join(ROOT, "charts")

# Target is median house value in units of $100,000. Multiply RMSE back to dollars.
data = fetch_california_housing(as_frame=True)
df = data.frame.copy()
PRICE = "MedHouseVal"  # in $100k units

PLAIN = {
    "MedInc": "median income of the neighbourhood",
    "AveRooms": "average rooms per house",
    "AveOccup": "average people per household",
    "Latitude": "how far north (coast vs inland)",
    "Longitude": "how far west",
    "HouseAge": "median age of houses",
    "AveBedrms": "average bedrooms per house",
    "Population": "neighbourhood population",
}


def evaluate(X, y, label):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    rmse = np.sqrt(mean_squared_error(yte, pred))
    r2 = r2_score(yte, pred)
    print(f"{label:22s} test RMSE = {rmse:.4f} (${rmse*100_000:,.0f})   R2 = {r2:.3f}")
    return model, Xte, yte, pred, rmse


print("Predicting California median house value (target in $100k units)\n")
base_features = [c for c in df.columns if c != PRICE]
X, y = df[base_features], df[PRICE]
model, Xte, yte, pred, base_rmse = evaluate(X, y, "BASELINE (8 features)")

# --- top-5 drivers via permutation importance (honest, model-agnostic) ---
perm = permutation_importance(model, Xte, yte, n_repeats=10, random_state=42, n_jobs=-1)
imp = pd.Series(perm.importances_mean, index=base_features).sort_values(ascending=False)
print("\nTop-5 price drivers (plain English):")
for i, (feat, score) in enumerate(imp.head(5).items(), 1):
    print(f"  {i}. {feat:10s} - {PLAIN.get(feat, feat)}  (importance {score:.3f})")

# ============ BOSS MODE: engineer two features, prove the gain ============
df["RoomsPerPerson"] = df["AveRooms"] / df["AveOccup"].clip(lower=0.1)
# distance to the two big-money coastal hubs (LA, SF) - geography drives CA prices
la = (34.05, -118.24); sf = (37.77, -122.42)
df["DistCoastHub"] = np.minimum(
    np.hypot(df["Latitude"] - la[0], df["Longitude"] - la[1]),
    np.hypot(df["Latitude"] - sf[0], df["Longitude"] - sf[1]),
)
eng_features = base_features + ["RoomsPerPerson", "DistCoastHub"]
print()
_, _, _, _, eng_rmse = evaluate(df[eng_features], y, "ENGINEERED (+2 feats)")
gain = (base_rmse - eng_rmse) / base_rmse * 100
print(f"\nGain from 2 new features: RMSE {base_rmse:.4f} -> {eng_rmse:.4f} "
      f"({gain:+.1f}% on the held-out test set)")

# ============ chart: predicted vs actual ============
fig, ax = plt.subplots(figsize=(6, 6))
ax.scatter(yte, pred, s=8, alpha=0.3, color="#2980b9")
lims = [0, 5.2]
ax.plot(lims, lims, "r--", lw=1.5, label="perfect prediction")
ax.set_xlim(lims); ax.set_ylim(lims)
ax.set_xlabel("Actual value ($100k)"); ax.set_ylabel("Predicted value ($100k)")
ax.set_title("Predicted vs actual house value (test set)", fontweight="bold")
ax.legend()
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act02_pred_vs_actual.png"), dpi=110); plt.close()

# ============ chart: feature importance ============
fig, ax = plt.subplots(figsize=(7, 4.5))
imp.head(8).iloc[::-1].plot(kind="barh", ax=ax, color="#16a085")
ax.set_title("What moves the price (permutation importance)", fontweight="bold")
ax.set_xlabel("Drop in accuracy when shuffled")
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act02_feature_importance.png"), dpi=110); plt.close()

print("\n" + "=" * 70)
print("SHIP THIS")
print("=" * 70)
print(f"- Trained model: RandomForest, proper 80/20 train/test split")
print(f"- Test RMSE: ${base_rmse*100_000:,.0f}  (typical prediction is off by ~this much)")
print(f"- Top-5 drivers: " + ", ".join(imp.head(5).index))
print(f"- Boss mode: 2 engineered features cut RMSE by {gain:.1f}%")
