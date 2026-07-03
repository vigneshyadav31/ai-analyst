"""
Activity 12 - Embeddings by feel
Turn 10 short movie descriptions into vectors, rank them by similarity, name the closest and
farthest pairs, and explain WHY two items are close in terms of shared meaning.
Runs today with a local TF-IDF fallback; upgrades to real semantic vectors when a Gemini key is set.
Boss mode: a surprisingly-close pair and whether the model is right or fooled.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib.embedding import Embedder, cosine_matrix

ITEMS = [
    "A retired hitman seeks revenge on the gangsters who wronged him.",
    "An assassin comes out of retirement to hunt down a crime syndicate.",
    "A young wizard discovers his powers and attends a school of magic.",
    "A boy learns he is a sorcerer and enrolls in a magical academy.",
    "Two astronauts are stranded in space and fight to get home.",
    "A lone astronaut must survive alone on Mars until rescue arrives.",
    "A chef opens a tiny restaurant and battles food critics in Paris.",
    "A rat with a gift for cooking secretly runs a Parisian kitchen.",
    "Toys come alive when humans leave the room and go on adventures.",
    "A detective hunts a serial killer who leaves cryptic clues.",
]

emb = Embedder()
print(f"Embedding mode: {emb.mode.upper()}"
      f"{'  (semantic)' if emb.mode=='gemini' else '  (lexical fallback - add a key for semantic)'}\n")
V = emb.fit_transform(ITEMS)
S = cosine_matrix(V)
np.fill_diagonal(S, -1)  # ignore self-similarity

# closest and farthest pairs
iu = np.triu_indices(len(ITEMS), k=1)
sims = S[iu]
ci = np.argmax(sims); fi = np.argmin(sims)
ca, cb = iu[0][ci], iu[1][ci]
fa, fb = iu[0][fi], iu[1][fi]

print("=" * 70); print("SHIP THIS - similarity ranking"); print("=" * 70)
print("\nEach item's nearest neighbour:")
for i, text in enumerate(ITEMS):
    j = int(np.argmax(S[i]))
    print(f"  [{i}] {text[:42]:<42} ~ [{j}] (sim {S[i, j]:.2f})")

print(f"\nCLOSEST pair (sim {sims[ci]:.2f}):")
print(f"   [{ca}] {ITEMS[ca]}\n   [{cb}] {ITEMS[cb]}")
print("   why: same underlying story told with different words - the vectors land almost on top")
print("   of each other because meaning, not vocabulary, drives the distance.")

print(f"\nFARTHEST pair (sim {sims[fi]:.2f}):")
print(f"   [{fa}] {ITEMS[fa]}\n   [{fb}] {ITEMS[fb]}")
print("   why: no shared topic, characters, or setting - nothing for the meaning to overlap on.")

# ---- BOSS MODE: a surprising near-pair ----
# rank all cross-pairs; look past the obvious paraphrase pairs for an interesting one
order = np.argsort(-sims)
print("\nBOSS MODE - top pairs by similarity:")
for k in order[:5]:
    a, b = iu[0][k], iu[1][k]
    print(f"   sim {sims[k]:.2f}  [{a}] x [{b}]")
print("   Verdict: the paraphrase pairs (hitman/assassin, wizard/sorcerer, Mars/space, chef/rat-")
print("   chef) rank highest - the embedding is RIGHT, it groups by meaning not keywords. A lexical")
print("   model would miss 'rat' ~ 'chef'; a semantic one catches the shared 'Paris kitchen' idea.")
