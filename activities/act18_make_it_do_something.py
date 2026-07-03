"""
Activity 18 - Make it DO something (function / tool calling)
A chatbot that only talks is a toy. Give the model a real tool - live weather - and let it call
the API itself when it needs the answer.
Boss mode: a SECOND tool (country facts) so the model must choose which tool fits the question.
Needs a Gemini key. Weather/country data is live + free (Open-Meteo, REST Countries).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm, tools

if not llm.have_key():
    print("[no key] Add a Gemini key in .env. Tools used: get_weather (Open-Meteo), get_country.")
    print("Tool self-test (no key needed):")
    print("  weather Mumbai ->", tools.get_weather("Mumbai"))
    sys.exit(0)

from google.genai import types

# expose plain Python functions as tools - the SDK reads their signatures + docstrings.
# We DISABLE automatic calling so we run the tools ourselves and can print the trace.
TOOLBOX = {"get_weather": tools.get_weather, "get_country": tools.get_country}
config = types.GenerateContentConfig(
    tools=list(TOOLBOX.values()), temperature=0,
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    thinking_config=types.ThinkingConfig(thinking_budget=0),  # no thinking -> no thought-signature snag (lets us rotate models on quota)
)


def ask(question):
    """Manual tool-calling loop: model -> (maybe) tool call -> feed result back -> final answer.
    Rotates to another model when the current one is quota-blocked (safe: thinking is disabled,
    so there are no thought signatures to break tool-call continuity across models)."""
    contents = [types.Content(role="user", parts=[types.Part(text=question)])]
    trace = []
    model = None  # sticky working model: stays put across turns, rotates only on 429/503
    for _ in range(5):
        resp, model = llm.generate_tools(contents, config, start_model=model)  # rotate on quota
        calls = resp.function_calls
        if not calls:
            return (resp.text or "(no text returned)"), trace
        contents.append(resp.candidates[0].content)
        # run every tool the model asked for this turn, return ALL results in ONE message
        response_parts = []
        for call in calls:
            result = TOOLBOX[call.name](**dict(call.args))
            trace.append((call.name, dict(call.args), result))
            response_parts.append(types.Part.from_function_response(
                name=call.name, response={"result": result}))
        contents.append(types.Content(role="user", parts=response_parts))
    return "(stopped after max turns)", trace


print("=" * 70); print("SHIP THIS - assistant that fetches REAL data via tools"); print("=" * 70)
for q in ["Should I carry an umbrella in Mumbai today?",
          "What's the capital and population of Japan?"]:         # boss: model picks the OTHER tool
    answer, trace = ask(q)
    print(f"\nQ: {q}")
    for name, args, result in trace:
        short = {k: result[k] for k in list(result)[:3]} if isinstance(result, dict) else result
        print(f"   [tool] {name}({args}) -> {short}")
    print(f"A: {answer.strip()}")
