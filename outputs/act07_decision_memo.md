# Decision Memo - Where to target a global health programme
**Prepared from:** Gapminder 2007 (142 countries) | **Analyst:** Build Sprint, Movement 1

## The question
With a fixed health budget, which countries should a global fund prioritise to add the
most years of life - not just the poorest, but where the biggest *fixable* gap sits?

## The evidence
Richer countries live longer, but income alone explains only **65%** of the variation
(R2=0.65). The remaining 35% is health systems, policy, disease and conflict -
the part a programme can actually move. We model expected life expectancy from income and
rank countries by how far they fall **below** that line (population > 3M only).

## The recommendation
**Target the eight countries living furthest below their income-predicted lifespan:**
- **Angola**: 43 yrs, ~23 years below what its income predicts (12M people)
- **South Africa**: 49 yrs, ~21 years below what its income predicts (44M people)
- **Zambia**: 42 yrs, ~14 years below what its income predicts (12M people)
- **Nigeria**: 47 yrs, ~13 years below what its income predicts (135M people)
- **Mozambique**: 42 yrs, ~11 years below what its income predicts (20M people)
- **Sierra Leone**: 43 yrs, ~11 years below what its income predicts (6M people)
- **Afghanistan**: 44 yrs, ~11 years below what its income predicts (32M people)
- **Cote d'Ivoire**: 48 yrs, ~10 years below what its income predicts (18M people)

These are places where extra health spend buys years that wealth-growth alone would not.
Study the over-performers (Vietnam, Nicaragua, West Bank and Gaza) for what cheap, effective
public-health looks like.

## What could make me wrong (honest caveats)
- **Correlation, not causation.** A low gap may be driven by HIV/AIDS (e.g. Southern Africa)
  or war, which a generic health budget may not fix - diagnose each country before funding.
- **2007 data.** Several of these countries have improved since; refresh before acting.
- **GDP is a blunt proxy** for what people actually have (inequality hides inside the average).
- **Small residuals are noisy.** We required pop > 3M, but rankings near the cut-off are soft.
