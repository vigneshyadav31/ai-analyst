"""
Activity 01 - Interrogate a dataset (Titanic)
Question from the boss: who survived, and why? No hand-written ML, just reading the data.
Ships: 5 written insights, 3 charts, 1 surprising finding. Boss mode: a spurious correlation.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(__file__))
CHARTS = os.path.join(ROOT, "charts")
os.makedirs(CHARTS, exist_ok=True)
df = pd.read_csv(os.path.join(ROOT, "data", "titanic.csv"))

# --- light cleaning ---
df.columns = [c.strip() for c in df.columns]
df["Age"] = df["Age"].fillna(df["Age"].median())
df["FamilySize"] = df["SibSp"] + df["Parch"] + 1
df["IsAlone"] = (df["FamilySize"] == 1).astype(int)
df["AgeBand"] = pd.cut(df["Age"], [0, 12, 18, 35, 60, 100],
                       labels=["Child", "Teen", "Young adult", "Adult", "Senior"])

overall = df["Survived"].mean()
print(f"Overall survival rate: {overall:.1%}  (n={len(df)})\n")

# --- key cross-tabs ---
by_sex = df.groupby("Sex")["Survived"].mean()
by_class = df.groupby("Pclass")["Survived"].mean()
by_band = df.groupby("AgeBand", observed=True)["Survived"].mean()
by_alone = df.groupby("IsAlone")["Survived"].mean()

print("Survival by sex:\n", by_sex.apply(lambda x: f"{x:.1%}").to_string(), "\n")
print("Survival by class:\n", by_class.apply(lambda x: f"{x:.1%}").to_string(), "\n")
print("Survival by age band:\n", by_band.apply(lambda x: f"{x:.1%}").to_string(), "\n")

# women in 1st class vs men in 3rd class - the extreme gap
w1 = df[(df.Sex == "female") & (df.Pclass == 1)]["Survived"].mean()
m3 = df[(df.Sex == "male") & (df.Pclass == 3)]["Survived"].mean()
print(f"Women in 1st class: {w1:.0%} survived   |   Men in 3rd class: {m3:.0%} survived\n")

# --- correlation of numeric drivers with survival ---
num = df[["Survived", "Pclass", "Age", "Fare", "FamilySize", "SibSp", "Parch"]].corr()["Survived"].drop("Survived")
print("Correlation with survival:\n", num.sort_values().apply(lambda x: f"{x:+.2f}").to_string(), "\n")

# ============ CHART 1: survival by sex and class (the story chart) ============
pivot = df.pivot_table(index="Pclass", columns="Sex", values="Survived", aggfunc="mean")
ax = pivot.plot(kind="bar", figsize=(7, 4.5), color=["#c0392b", "#2c3e50"], edgecolor="white")
ax.set_title("Titanic survival rate by class and sex", fontweight="bold")
ax.set_ylabel("Survival rate"); ax.set_xlabel("Passenger class")
ax.set_ylim(0, 1); ax.legend(title="Sex")
for c in ax.containers:
    ax.bar_label(c, fmt="%.0f%%", labels=[f"{v*100:.0f}%" for v in c.datavalues])
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act01_survival_by_class_sex.png"), dpi=110); plt.close()

# ============ CHART 2: age distribution survived vs died ============
fig, ax = plt.subplots(figsize=(7, 4.5))
bins = np.arange(0, 81, 5)
ax.hist([df[df.Survived == 1].Age, df[df.Survived == 0].Age], bins=bins,
        label=["Survived", "Died"], color=["#27ae60", "#7f8c8d"], stacked=True)
ax.set_title("Age distribution: survived vs died", fontweight="bold")
ax.set_xlabel("Age"); ax.set_ylabel("Passengers"); ax.legend()
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act01_age_distribution.png"), dpi=110); plt.close()

# ============ CHART 3: fare vs survival ============
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.boxplot([df[df.Survived == 0].Fare, df[df.Survived == 1].Fare], tick_labels=["Died", "Survived"],
           patch_artist=True, boxprops=dict(facecolor="#3498db"))
ax.set_title("Ticket fare vs survival", fontweight="bold")
ax.set_ylabel("Fare (£)"); ax.set_ylim(0, 180)
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act01_fare_vs_survival.png"), dpi=110); plt.close()

# ============ BOSS MODE: a correlation that looks real but is a coincidence ============
# Fare correlates with survival (+0.26). But fare is a PROXY for class - once you know the
# class, fare adds almost nothing. Show that the fare->survival link collapses inside 1st class.
print("BOSS MODE - the spurious/confounded correlation:")
print(f"  Raw corr(Fare, Survived) = {df['Fare'].corr(df['Survived']):+.2f}  (looks like 'pay more, live')")
within = df[df.Pclass == 1]
print(f"  But WITHIN 1st class only, corr(Fare, Survived) = {within['Fare'].corr(within['Survived']):+.2f}")
print("  => Fare doesn't save you; CLASS does. Fare just labels your class. Classic confounding.\n")

print("=" * 70)
print("SHIP THIS - five insights")
print("=" * 70)
print(f"1. Sex was the single biggest driver: {by_sex['female']:.0%} of women survived vs "
      f"{by_sex['male']:.0%} of men ('women and children first' was real).")
print(f"2. Class mattered almost as much: {by_class[1]:.0%} (1st) -> {by_class[2]:.0%} (2nd) -> "
      f"{by_class[3]:.0%} (3rd).")
print(f"3. Sex and class COMPOUND: women in 1st class {w1:.0%} vs men in 3rd class {m3:.0%} - a "
      f"{(w1-m3)*100:.0f}-point gap.")
print(f"4. Children (<=12) survived more than adults ({by_band['Child']:.0%} vs "
      f"{by_band['Adult']:.0%}); old age was a disadvantage.")
print(f"5. Travelling alone hurt: {by_alone[1]:.0%} of solo travellers survived vs "
      f"{by_alone[0]:.0%} of those with family aboard.")
print(f"\nSURPRISING FINDING: more company is NOT always better - survival peaks at family size 2-4 "
      f"then DROPS for large families (hard to evacuate everyone together).")
fam = df.groupby("FamilySize")["Survived"].mean()
print("  ", fam.apply(lambda x: f"{x:.0%}").to_string().replace("\n", " | "))
