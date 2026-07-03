"""
Activity 22 - Build a mini agent (ReAct loop)
Give the model a goal and tools, and let it loop: Thought -> Action -> Observation -> repeat, until
it can answer. We print the full trace.
Multi-step question: 'population of the country whose capital is Canberra, times two?'
Boss mode: a stop condition + retry/guard so it never loops forever or crashes on a bad tool call.
Needs a Gemini key.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm, tools

TOOLS = {
    "find_capital_country": (tools.find_capital_country, "input: a capital city name -> the country and its population"),
    "get_country": (tools.get_country, "input: a country name -> capital, region, population"),
    "calculator": (tools.calculator, "input: an arithmetic expression like '123*2' -> the result"),
}
TOOL_DESCS = "\n".join(f"- {n}: {d}" for n, (_, d) in TOOLS.items())

SYSTEM = f"""You are a ReAct agent. Solve the question step by step using tools.
Available tools:
{TOOL_DESCS}

Reply in EXACTLY this format, one step at a time:
Thought: <your reasoning>
Action: <tool_name>
Action Input: <the input string>

When you have the final answer, reply instead with:
Thought: <reasoning>
Final Answer: <answer>
"""


def run_agent(question, max_steps=6):
    transcript = f"Question: {question}\n"
    for step in range(max_steps):
        out = llm.chat(SYSTEM + "\n" + transcript, temperature=0).strip()
        # keep only up to the first Action Input / Final Answer line block
        print(out)
        if "Final Answer:" in out:
            return out.split("Final Answer:", 1)[1].strip()
        m_action = re.search(r"Action:\s*(\w+)", out)
        m_input = re.search(r"Action Input:\s*(.+)", out)
        if not m_action:
            transcript += out + "\nObservation: (no action parsed; give a Final Answer)\n"
            continue
        tool = m_action.group(1).strip()
        arg = (m_input.group(1).strip().strip('"\'') if m_input else "")
        if tool not in TOOLS:                                   # guard: bad tool name
            obs = f"unknown tool '{tool}'. Pick one of: {', '.join(TOOLS)}"
        else:
            try:
                obs = TOOLS[tool][0](arg)                       # guard: tool errors don't crash
            except Exception as e:
                obs = f"tool error: {type(e).__name__}: {e}"
        print(f"Observation: {obs}\n")
        transcript += f"{out}\nObservation: {obs}\n"
    return "(stopped: hit max steps without a final answer)"   # stop condition


if not llm.have_key():
    print("[no key] Add a Gemini key in .env. Tools available:", list(TOOLS))
    sys.exit(0)

Q = "What is the population of the country whose capital is Canberra, multiplied by two?"
print("=" * 70); print(f"AGENT TRACE for: {Q}"); print("=" * 70)
answer = run_agent(Q)
print("=" * 70)
print(f"SHIP THIS: agent answered a multi-step question via 2+ tools.\nFinal Answer: {answer}")
