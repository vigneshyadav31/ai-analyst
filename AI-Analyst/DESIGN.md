# Design

## Theme

Light only. A calm, editorial, document-first interface. The physical scene: a knowledge
worker at an office desk in daytime, reading and querying company documents, needing to
trust what they read. Light beats dark for long-form reading and matches the reference-tool
identity. Color strategy: **Restrained** — tinted near-neutral surfaces plus one accent.

## Color

OKLCH throughout. Surfaces are warm-tinted but *low-chroma* neutrals — deliberately not
cream/sand. The accent is **oxblood** (deep claret), used only for primary actions, current
selection, focus, links, and state.

| Role | Token | Value |
|---|---|---|
| App canvas | `--paper` | `oklch(98.6% 0.004 60)` |
| Content surface | `--surface` | `oklch(99.6% 0.002 60)` |
| Panel / sidebar | `--surface-2` | `oklch(97.2% 0.005 55)` |
| Inset / hover | `--surface-3` | `oklch(95.2% 0.006 55)` |
| Primary text | `--ink` | `oklch(24% 0.012 45)` |
| Secondary text | `--ink-2` | `oklch(38% 0.012 45)` |
| Muted / meta (≥4.5:1) | `--ink-3` | `oklch(47% 0.012 45)` |
| Hairline | `--line` | `oklch(90.5% 0.005 55)` |
| Border strong | `--line-2` | `oklch(85% 0.006 50)` |
| **Accent (oxblood)** | `--accent` | `oklch(43% 0.13 25)` |
| Accent hover / press | `--accent-hover` / `--accent-press` | `oklch(38% .135 25)` / `oklch(34% .13 25)` |
| Accent wash | `--accent-tint` / `--accent-tint-2` | `oklch(96.5% .02 30)` / `oklch(93% .035 30)` |
| Accent line | `--accent-line` | `oklch(85% 0.05 30)` |
| On accent | `--on-accent` | `oklch(98% 0.01 60)` |
| User bubble | `--user-bg` / `--user-ink` | `oklch(27% .015 45)` / `oklch(96% .004 60)` |
| Success | `--ok` | `oklch(52% 0.11 150)` |
| Danger | `--danger` | `oklch(55% 0.19 28)` |
| Warning | `--warn` | `oklch(66% 0.13 70)` |

Contrast verified: ink 24% ≈ 13:1, ink-2 38% ≈ 7:1, ink-3 47% ≈ 4.7:1, white-on-accent ≈ 5.8:1.

## Typography

Three families on distinct axes, each with one job (identity / UI / data):

- **Spectral** (serif) — brand wordmark and empty-state display headings only. Carries the
  editorial identity. Never used in UI labels, buttons, or data.
- **Inter** (sans) — the workhorse: nav, labels, body, chat prose, inputs, buttons.
- **IBM Plex Mono** (mono) — numeric/technical data: usage stats, citation scores, page
  numbers, latency/tokens/cost, model name, chunk counts, tool names.

Fixed rem-ish px scale (product UI, not fluid): 12 / 13 / 15(base) / 17 / 20 / 28 / 40.
Scale ratio ~1.2. Body line length capped ~68ch for answers.

## Components

Every interactive element ships default / hover / focus / active / disabled / loading. Key
patterns: sliding **segmented control** for the three modes; **document panel** with
drag-and-drop upload; **message thread** with markdown-rendered answers, copy action,
citation chips, and an agent tool trace; auto-growing **composer**; **toasts** for feedback;
**skeleton/typing** indicators; teaching **empty states** (per-mode examples + agent tool
list); slim **offline banner**; mobile **drawer** for the sidebar.

## Motion

150–250 ms, `--ease: cubic-bezier(0.22,1,0.36,1)` (ease-out). Motion conveys state only:
message fade-up on arrival, segmented-thumb slide, typing dots, toast slide, drawer slide,
button/hover transitions. Full `prefers-reduced-motion: reduce` fallbacks (crossfade/instant).

## Layout & Responsive

Two-column app shell: ~300px sidebar (brand + status, documents, usage) and a chat column
(header with mode switch + actions, thread, composer). Structural responsiveness: below
900px the sidebar becomes an off-canvas drawer with a menu button; the thread and composer
stay centered with a comfortable max-width. Native scrollbars (thinned), semantic z-scale.

## Icons

Custom inline SVG set, Lucide-derived, 1.75 stroke, `currentColor`, round caps — one
consistent family. No emoji anywhere. Brand mark: a magnifier lens containing a rising trend
line (search + analysis).
