"""
Activity 23 - Give your bot a memory
A bot that forgets you the moment the chat refreshes is a toy. We add short-term memory (rolling
conversation) AND long-term memory (durable facts saved to a file), then prove recall across a
topic change. Boss mode: memory persists across restarts and the user can delete it.
Needs a Gemini key.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm
from lib.memory import Memory

ROOT = os.path.dirname(os.path.dirname(__file__))
STORE = os.path.join(ROOT, "outputs", "act23_memory.json")

SYSTEM = ("You are a helpful assistant with memory. Use the KNOWN FACTS and RECENT CONVERSATION "
          "below to answer. If the user states a personal fact, acknowledge it briefly.")


def reply(mem, user_msg):
    mem.add_turn("user", user_msg)
    prompt = f"{mem.context_block()}\n\nuser: {user_msg}\nassistant:"
    out = llm.chat(prompt, system=SYSTEM, temperature=0.3).strip()
    mem.add_turn("assistant", out)
    return out


if not llm.have_key():
    print("[no key] Add a Gemini key in .env. (Memory store: outputs/act23_memory.json)")
    sys.exit(0)

# fresh start for the demo
if os.path.exists(STORE):
    os.remove(STORE)
mem = Memory(path=STORE)

print("=" * 70); print("MEMORY DEMO - tell a fact, change topic, then ask it to recall")
print("=" * 70)

# 1) user shares facts -> store as long-term memory
m1 = "Hi! My name is Dilip and I'm allergic to peanuts."
mem.remember("name", "Dilip"); mem.remember("allergy", "peanuts")
print(f"\nUser: {m1}\nBot:  {reply(mem, m1)}")

# 2) change the topic entirely
m2 = "Can you suggest a good weekend project in Python?"
print(f"\nUser: {m2}\nBot:  {reply(mem, m2)[:160]}...")

# 3) recall across the topic change
m3 = "Remind me - what am I allergic to, and what's my name?"
ans = reply(mem, m3)
print(f"\nUser: {m3}\nBot:  {ans}")
recalled = "peanut" in ans.lower() and "dilip" in ans.lower()
print(f"\nRecall across topic change: {'PASS' if recalled else 'FAIL'}")

# ---- BOSS MODE: persistence + deletion ----
print("\nBOSS MODE - persistence across restart:")
mem2 = Memory(path=STORE)  # simulate a fresh process loading from disk
print(f"  reloaded facts from disk: {mem2.recall()}")
mem2.forget("allergy")
print(f"  after deleting 'allergy': {mem2.recall()}")
print(f"\nSHIP THIS: a bot that recalls a fact across a topic change, persists to disk, and can "
      f"forget. Store -> outputs/act23_memory.json")
