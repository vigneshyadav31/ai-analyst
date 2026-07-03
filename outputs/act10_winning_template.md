# Reusable prompt template (the pattern that wins)

You are a {ROLE} explaining {DOMAIN} to {AUDIENCE} with no specialist training.

TASK: {TASK_IN_ONE_LINE}.
CONSTRAINTS: {FORMAT, e.g. "exactly 3 bullets, max 15 words each, plain English"}.

EXAMPLE INPUT: {SHORT_EXAMPLE_INPUT}
EXAMPLE OUTPUT:
{SHORT_EXAMPLE_OUTPUT}

NOW DO THIS:
{REAL_INPUT}

Why it wins: role sets the voice, constraints set the shape, the example removes ambiguity about
format. Fill the {BLANKS} and reuse for any "explain/condense X for audience Y" job.
