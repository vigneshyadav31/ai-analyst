"""
Activity 17 - Your first API call
Get a model to answer from CODE, not a chat box. Print a haiku about Hyderabad with your name in
it, then change the temperature and watch the output move.
Boss mode: stream the answer token by token instead of waiting for the whole thing.
Needs a Gemini key.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm

NAME = os.getenv("SPRINT_NAME", "Dilip")

if not llm.have_key():
    print("[no key] Add a Gemini key in .env (free at aistudio.google.com), then re-run.")
    sys.exit(0)

print(f"Model: {llm.DEFAULT_MODEL}\n")
prompt = f"Write a haiku about Hyderabad and include the name '{NAME}' in it. Only the haiku."

print("=== temperature 0.2 (focused) ===")
print(llm.chat(prompt, temperature=0.2), "\n")

print("=== temperature 1.3 (wild) ===")
print(llm.chat(prompt, temperature=1.3), "\n")

# ---- BOSS MODE: stream token-by-token ----
print("=== streaming (boss mode) ===")
for chunk in llm.stream(f"Write a 4-line poem about chai and code, mentioning {NAME}."):
    print(chunk, end="", flush=True)
print(f"\n\nSHIP THIS: a working script that called the Gemini API from code, with '{NAME}' in the output.")
