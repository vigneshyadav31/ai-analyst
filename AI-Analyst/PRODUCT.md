# Product

## Register

product

## Users

Knowledge workers inside a company — HR, ops, support, and analysts — who need answers
that live buried in internal PDFs (handbooks, policies, product sheets, rulebooks). They
are mid-task, want a trustworthy answer fast, and must be able to check where it came from.
Secondary users are the builders/reviewers demoing the system's grounding, agent, and
observability guarantees.

## Product Purpose

An AI that answers questions over *your own* company documents — grounded in real sources
with citations, never hallucinated. Three modes: **Ask** (RAG over indexed PDFs with
citations, refuses when nothing relevant is found), **Agent** (plans and acts through real
tools with human-in-the-loop for risky actions), and **Chat** (plain model). Production
concerns — guardrails, caching, tracing, and live usage stats — are first-class, not hidden.
Success is a user trusting an answer because they can see its sources, and never being
misled by a confident guess.

## Brand Personality

Reference-grade, calm, exact. Three words: **trustworthy, editorial, precise.** The voice is
that of a careful analyst who cites their work and says "I don't know" when they should.
It should feel like a well-made reference tool, not a chatbot toy — closer to a law library
or a financial terminal than a consumer AI gadget.

## Anti-references

- The generic dark "SaaS + electric-blue accent" developer-tool look (what this used to be).
- Emoji-as-iconography.
- Cream / sand / parchment "warm editorial" AI defaults.
- Hero-metric dashboards, gradient text, glassmorphism, decorative motion.
- Chatbot cutesiness (bouncy avatars, playful gradients, oversized send buttons).

## Design Principles

1. **Show your sources.** Every grounded answer makes its citations and, for the agent, its
   tool trace visible and legible. Trust is earned by transparency, not asserted.
2. **The tool disappears into the task.** Earned familiarity over novelty — standard
   affordances, consistent vocabulary, no invented controls.
3. **Reserve the accent.** Oxblood carries meaning (primary action, current selection,
   state), never decoration. Content and type do the work.
4. **Honest states.** Loading, empty, offline, refusal, and error are designed, not
   afterthoughts. The system says what it can and can't do.
5. **Legible density.** Enough information to work (docs, usage, traces) without clutter.

## Accessibility & Inclusion

WCAG 2.1 AA. Body text ≥ 4.5:1, large/secondary text ≥ 3:1, placeholders ≥ 4.5:1.
Full keyboard operability, visible focus rings, ARIA roles on the mode switcher and live
regions for streamed answers. Every animation has a `prefers-reduced-motion` fallback.
Icon-only controls carry accessible labels.
