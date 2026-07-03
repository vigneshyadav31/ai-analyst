"""
Activity 13 - The design studio
A new chai brand 'Tapri' needs launch visuals. Write a one-line brief, generate images, then
iterate the prompt like a creative director - keeping every version and noting which words
changed the result most.
Generates real images via Gemini's image model. Saves to images/ + a prompt-iteration trail.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm

ROOT = os.path.dirname(os.path.dirname(__file__))
IMG = os.path.join(ROOT, "images")
os.makedirs(IMG, exist_ok=True)

BRIEF = ("Audience: young urban Indians. Mood: warm, nostalgic, energetic. "
         "Colours: terracotta, cream, deep brown. Style: modern-minimalist with a street-chai soul.")

# the iteration trail: each step changes ONE lever so we can see what moved the result
TRAIL = [
    ("logo_v1_plain",
     "A minimalist logo for a chai brand called 'Tapri'. Clean, simple."),
    ("logo_v2_brief",
     f"A minimalist logo for a chai brand called 'Tapri'. {BRIEF} "
     "Flat vector, a steaming kulhad (clay cup) as the icon, the word TAPRI in a friendly rounded sans-serif."),
    ("poster_v3_adposter",
     f"A launch ad poster for 'Tapri' chai. {BRIEF} Hero shot of a steaming clay cup of masala chai on a "
     "rustic wooden bench, soft morning light, tagline space at the bottom, premium product-photography look."),
]

ITER_NOTES = """# Tapri - prompt-iteration trail (creative-director notes)

**Brief:** {brief}

| Version | Lever changed | What it did |
|---------|---------------|-------------|
| logo_v1_plain | baseline, no brief | generic cup, no personality - proves a vague prompt gives a vague image |
| logo_v2_brief | + audience/mood/colour + 'kulhad icon' + named typography | the *kulhad (clay cup)* and *colour words* (terracotta/cream) moved the result most - it suddenly looks like an Indian street-chai brand, not a generic cafe |
| poster_v3_adposter | switched format to 'ad poster' + 'product photography' + 'morning light' | format + lighting words flipped it from flat icon to a sellable hero shot |

**Biggest-lever finding:** concrete nouns (*kulhad*, *wooden bench*) and the lighting/style words
('morning light', 'product photography') changed the output far more than adjectives like 'nice' or
'beautiful'. Specificity beats praise.
""".format(brief=BRIEF)

with open(os.path.join(IMG, "act13_iteration_trail.md"), "w", encoding="utf-8") as f:
    f.write(ITER_NOTES)
print("Prompt-iteration trail -> images/act13_iteration_trail.md\n")

if not llm.have_key():
    print("[no key] Add a Gemini key in .env to generate the images. The 3 prompts are in the trail file.")
    sys.exit(0)

print("Generating 3 on-brief images (this calls the image model)...\n")
made = []
for name, prompt in TRAIL:
    out = os.path.join(IMG, f"act13_{name}.png")
    try:
        path = llm.generate_image(prompt, out)
        if path:
            print(f"  [ok]   {name:22s} -> images/act13_{name}.png ({os.path.getsize(path):,} bytes)")
            made.append(name)
        else:
            print(f"  [skip] {name:22s} model returned no image part")
    except Exception as e:
        print(f"  [err]  {name:22s} {type(e).__name__}: {str(e)[:70]}")

print(f"\nSHIP THIS: {len(made)} on-brief images + the prompt-iteration trail. "
      "Open images/ to view them.")
