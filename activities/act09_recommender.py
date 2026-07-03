
"""
Activity 09 - Recommend the next item (item-based collaborative filtering on MovieLens)
Build a tiny 'you might also like' engine from real ratings; explain every pick.
Boss mode: the cold-start problem - recommend for a brand-new user with zero history.
"""
import os

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

ROOT = os.path.dirname(os.path.dirname(__file__))
ratings = pd.read_csv(os.path.join(ROOT, "data", "ratings.csv"))
movies = pd.read_csv(os.path.join(ROOT, "data", "movies.csv")).set_index("movieId")["title"]
print(f"{len(ratings):,} ratings | {ratings.userId.nunique()} users | {ratings.movieId.nunique()} movies\n")

# keep movies with enough signal so similarity is meaningful (and the matrix stays small)
counts = ratings.movieId.value_counts()
keep = counts[counts >= 20].index
r = ratings[ratings.movieId.isin(keep)]
ui = r.pivot_table(index="userId", columns="movieId", values="rating").fillna(0)
print(f"Using {ui.shape[1]} movies x {ui.shape[0]} users for the model.\n")

# item-item cosine similarity
sim = pd.DataFrame(cosine_similarity(ui.T), index=ui.columns, columns=ui.columns)


def recommend(user_id, n=5):
    rated = ui.loc[user_id]
    liked = rated[rated >= 4]                       # movies this user rated highly
    if liked.empty:
        liked = rated[rated > 0]
    scores = sim[liked.index].mul(liked.values, axis=1).sum(axis=1)
    scores = scores.drop(rated[rated > 0].index, errors="ignore")  # drop already-seen
    top = scores.sort_values(ascending=False).head(n)
    out = []
    for mid, sc in top.items():
        # the already-liked movie most responsible for this pick = the 'reason'
        because = (sim.loc[mid, liked.index] * liked.values).idxmax()
        out.append((movies.get(mid, mid), movies.get(because, because)))
    return out, liked


def show(user_id):
    recs, liked = recommend(user_id)
    top_liked = liked.sort_values(ascending=False).head(3)
    print(f"User {user_id} loved: " + " | ".join(movies.get(m, m)[:35] for m in top_liked.index))
    for title, because in recs:
        print(f"   -> {title[:45]:<45}  (because you liked '{because[:30]}')")
    print()


# a normal user and a user with unusual taste (most niche/low-overlap ratings)
print("=" * 70); print("SHIP THIS - top-5 recs, each with a one-line reason"); print("=" * 70)
print("\n[Typical user]")
show(ui.index[0])

# pick an 'unusual taste' user: rated many movies few others rated
niche = r.merge(counts.rename("pop"), left_on="movieId", right_index=True)
odd_user = niche.groupby("userId").pop.mean().idxmin()
print(f"[Unusual-taste user {odd_user} - likes obscure films]")
show(odd_user)

# ============ BOSS MODE: cold start (no history) ============
# Can't use similarity with zero ratings -> fall back to weighted popularity (IMDB formula):
# WR = (v/(v+m))*R + (m/(v+m))*C  -- balances rating size against rating count.
stats = ratings.groupby("movieId").rating.agg(["mean", "count"])
C = stats["mean"].mean(); m = stats["count"].quantile(0.90)
stats["WR"] = (stats["count"] / (stats["count"] + m)) * stats["mean"] + (m / (stats["count"] + m)) * C
cold = stats.sort_values("WR", ascending=False).head(5)
print("[Brand-new user, zero history] -> safe, broadly-loved picks (weighted popularity):")
for mid, row in cold.iterrows():
    print(f"   -> {movies.get(mid, mid)[:45]:<45}  (avg {row['mean']:.1f} from {int(row['count'])} ratings)")
print("\nCold-start rule: no history -> recommend proven crowd-pleasers, then switch to")
print("collaborative filtering as soon as the user rates a few items.")
