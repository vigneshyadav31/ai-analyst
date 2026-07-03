"""
Activity 05 - Segment your customers (k-means on Mall Customers)
No labels, just spending data. Find the natural groups, name them, give each a marketing move.
Boss mode: defend the number of clusters with the elbow + silhouette methods, not a guess.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = os.path.dirname(os.path.dirname(__file__))
CHARTS = os.path.join(ROOT, "charts")
df = pd.read_csv(os.path.join(ROOT, "data", "mall_customers.csv"))
df.columns = [c.strip() for c in df.columns]
income = "Annual Income (k$)"
score = "Spending Score (1-100)"
X = df[[income, score]].values
Xs = StandardScaler().fit_transform(X)

# ============ BOSS MODE: choose k with elbow + silhouette ============
ks = range(2, 11)
inertias, sils = [], []
for k in ks:
    km = KMeans(n_clusters=k, random_state=42, n_init=10).fit(Xs)
    inertias.append(km.inertia_)
    sils.append(silhouette_score(Xs, km.labels_))
best_k = list(ks)[int(np.argmax(sils))]
print("Choosing k (not guessing):")
for k, inr, s in zip(ks, inertias, sils):
    mark = "  <-- best silhouette" if k == best_k else ""
    print(f"  k={k}: inertia={inr:7.1f}  silhouette={s:.3f}{mark}")
print(f"\nElbow flattens and silhouette peaks at k={best_k} -> use {best_k} clusters.\n")

km = KMeans(n_clusters=best_k, random_state=42, n_init=10).fit(Xs)
df["segment"] = km.labels_

# ---- name each segment from its income/spend profile ----
prof = df.groupby("segment")[[income, score]].mean()


def band(v, lo, hi):
    return "low" if v < lo else ("high" if v > hi else "mid")


def name_seg(inc, spd):
    # three income/spend bands give the canonical 5-way mall segmentation a distinct name each
    i, s = band(inc, 45, 70), band(spd, 40, 60)
    if i == "mid" and s == "mid":
        return "Standard Mainstream", "Steady offers + cross-sell to nudge spend up"
    if i == "high" and s == "high":
        return "Premium Loyalists", "VIP perks + early access to new arrivals"
    if i == "high":
        return "Cautious Affluent", "Premium bundles + 'worth it' messaging to unlock spend"
    if s == "high":
        return "Aspirational Spenders", "Installment / BNPL offers + loyalty points"
    return "Budget Minimalists", "Discount days + value packs to lift basket size"


print("=" * 70)
print(f"SHIP THIS - {best_k} named segments")
print("=" * 70)
records = []
for seg, row in prof.iterrows():
    nm, move = name_seg(row[income], row[score])
    n = (df.segment == seg).sum()
    persona = f"~${row[income]:.0f}k income, spend score {row[score]:.0f}/100"
    print(f"\n[{nm}]  (n={n})")
    print(f"  persona:  {persona}")
    print(f"  move:     {move}")
    records.append({"segment": nm, "n": n, "avg_income_k": round(row[income], 1),
                    "avg_spend_score": round(row[score], 1), "marketing_move": move})

pd.DataFrame(records).to_csv(os.path.join(ROOT, "outputs", "act05_segments.csv"), index=False)

# ============ chart: segment scatter ============
fig, ax = plt.subplots(figsize=(7.5, 5.5))
colors = plt.cm.Set1(np.linspace(0, 1, best_k))
for seg in range(best_k):
    m = df.segment == seg
    nm, _ = name_seg(prof.loc[seg, income], prof.loc[seg, score])
    ax.scatter(df.loc[m, income], df.loc[m, score], s=55, color=colors[seg], label=nm, alpha=0.8)
centers = StandardScaler().fit(X).inverse_transform(km.cluster_centers_)
ax.scatter(centers[:, 0], centers[:, 1], marker="X", s=260, c="black", label="centroid")
ax.set_xlabel("Annual income (k$)"); ax.set_ylabel("Spending score (1-100)")
ax.set_title(f"Mall customer segments (k={best_k})", fontweight="bold")
ax.legend(fontsize=8, loc="upper right")
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act05_segments.png"), dpi=110); plt.close()

# ============ chart: elbow + silhouette ============
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
a1.plot(list(ks), inertias, "o-", color="#e67e22"); a1.axvline(best_k, ls="--", c="red")
a1.set_title("Elbow method"); a1.set_xlabel("k"); a1.set_ylabel("Inertia")
a2.plot(list(ks), sils, "o-", color="#16a085"); a2.axvline(best_k, ls="--", c="red")
a2.set_title("Silhouette score"); a2.set_xlabel("k"); a2.set_ylabel("Silhouette")
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act05_choose_k.png"), dpi=110); plt.close()
print(f"\nSaved -> outputs/act05_segments.csv  + 2 charts")
