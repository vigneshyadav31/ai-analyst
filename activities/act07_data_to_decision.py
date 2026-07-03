"""
Activity 07 - From data to decision (Gapminder, 2007)
Real question for a global health fund: money is limited - where do we get the most
life-expectancy years for the spend?

Idea: wealth buys health, but imperfectly. Fit life expectancy from income, then find the
countries living FAR BELOW what their income predicts. That gap is a health-SYSTEM problem
(not just poverty) - exactly the kind a targeted programme can close. Ships a one-page memo.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

ROOT = os.path.dirname(os.path.dirname(__file__))
CHARTS = os.path.join(ROOT, "charts")
OUT = os.path.join(ROOT, "outputs")
df = pd.read_csv(os.path.join(ROOT, "data", "gapminder.csv"))
d = df[df.year == 2007].copy()
d["log_gdp"] = np.log10(d["gdpPercap"])

# fit life expectancy ~ log(income)
X, y = d[["log_gdp"]], d["lifeExp"]
reg = LinearRegression().fit(X, y)
d["expected"] = reg.predict(X)
d["gap"] = d["lifeExp"] - d["expected"]          # negative = dying younger than wealth predicts
r2 = reg.score(X, y)
print(f"Model: lifeExp = {reg.coef_[0]:.1f} * log10(gdp) + {reg.intercept_:.1f}   R2={r2:.2f}")
print(f"=> income alone explains {r2:.0%} of the gap in how long people live.\n")

# only countries with a real population get programme priority (avoid micro-state noise)
big = d[d["pop"] > 3_000_000].copy()
under = big.sort_values("gap").head(8)
over = big.sort_values("gap", ascending=False).head(5)

print("MOST UNDER-PERFORMING (dying younger than their income predicts) - the priority list:")
for _, r in under.iterrows():
    print(f"  {r['country']:<22} lifeExp {r['lifeExp']:.0f}  vs expected {r['expected']:.0f}  "
          f"(gap {r['gap']:+.1f} yrs)  pop {r['pop']/1e6:.0f}M")
print("\nOVER-PERFORMING (more health than their income 'should' buy) - models to learn from:")
for _, r in over.iterrows():
    print(f"  {r['country']:<22} lifeExp {r['lifeExp']:.0f}  vs expected {r['expected']:.0f}  (gap {r['gap']:+.1f} yrs)")

# ============ chart: the line + the gaps ============
fig, ax = plt.subplots(figsize=(9, 5.5))
colors = {"Africa": "#e74c3c", "Asia": "#f39c12", "Europe": "#2980b9",
          "Americas": "#27ae60", "Oceania": "#8e44ad"}
for cont, g in d.groupby("continent"):
    ax.scatter(g["gdpPercap"], g["lifeExp"], s=g["pop"]/1e6 * 2 + 10,
               color=colors.get(cont, "gray"), alpha=0.55, label=cont, edgecolor="white", lw=0.5)
xs = np.linspace(d["gdpPercap"].min(), d["gdpPercap"].max(), 200)
ax.plot(xs, reg.predict(np.log10(xs).reshape(-1, 1)), "k--", lw=1.5, label="income-predicted")
for _, r in under.head(5).iterrows():
    ax.annotate(r["country"], (r["gdpPercap"], r["lifeExp"]), fontsize=8,
                xytext=(5, -8), textcoords="offset points")
ax.set_xscale("log"); ax.set_xlabel("GDP per capita (log scale, $)"); ax.set_ylabel("Life expectancy (yrs)")
ax.set_title("Wealth vs health (2007) - who lives below the line?", fontweight="bold")
ax.legend(fontsize=8)
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act07_decision.png"), dpi=110); plt.close()

# ============ THE ONE-PAGE MEMO ============
memo = f"""# Decision Memo - Where to target a global health programme
**Prepared from:** Gapminder 2007 (142 countries) | **Analyst:** Build Sprint, Movement 1

## The question
With a fixed health budget, which countries should a global fund prioritise to add the
most years of life - not just the poorest, but where the biggest *fixable* gap sits?

## The evidence
Richer countries live longer, but income alone explains only **{r2:.0%}** of the variation
(R2={r2:.2f}). The remaining {1-r2:.0%} is health systems, policy, disease and conflict -
the part a programme can actually move. We model expected life expectancy from income and
rank countries by how far they fall **below** that line (population > 3M only).

## The recommendation
**Target the eight countries living furthest below their income-predicted lifespan:**
{chr(10).join(f"- **{r['country']}**: {r['lifeExp']:.0f} yrs, ~{abs(r['gap']):.0f} years below "
              f"what its income predicts ({r['pop']/1e6:.0f}M people)" for _, r in under.iterrows())}

These are places where extra health spend buys years that wealth-growth alone would not.
Study the over-performers ({', '.join(over['country'].head(3))}) for what cheap, effective
public-health looks like.

## What could make me wrong (honest caveats)
- **Correlation, not causation.** A low gap may be driven by HIV/AIDS (e.g. Southern Africa)
  or war, which a generic health budget may not fix - diagnose each country before funding.
- **2007 data.** Several of these countries have improved since; refresh before acting.
- **GDP is a blunt proxy** for what people actually have (inequality hides inside the average).
- **Small residuals are noisy.** We required pop > 3M, but rankings near the cut-off are soft.
"""
with open(os.path.join(OUT, "act07_decision_memo.md"), "w", encoding="utf-8") as f:
    f.write(memo)
print("\nSHIP THIS -> outputs/act07_decision_memo.md  (one-page memo + chart act07_decision.png)")
