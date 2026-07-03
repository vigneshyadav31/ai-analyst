// services/agent.js — the agent loop (Phase 15).
// PLAN (model decides) -> ACT (run a tool) -> OBSERVE (feed result back) -> REPEAT,
// until the model returns a final text answer or we hit the step limit.
import { generate } from "./gemini.js";
import { functionDeclarations, getTool } from "../tools/index.js";

const MAX_STEPS = 6; // stop condition — an agent loop must never run forever.

const SYSTEM = `You are "AI Analyst", an agent for ACME Corp employees.
You can answer questions and take actions using tools.
- For company policy / HR / product questions, ALWAYS use search_documents and ground your answer in it.
- Use query_database for employee records, get_weather for weather.
- Use send_email or create_ticket only when the user clearly asks to.
- When you have enough information, give a clear final answer. Cite document sources as [source, page N].
- If you cannot find or do something, say so honestly.`;

/**
 * Run the agent.
 * @param {string} userMessage
 * @param {object} [opts]
 * @param {Array}  [opts.history]   prior turns [{role:'user'|'model', text}]
 * @param {(call)=>Promise<boolean>} [opts.approve]  async gate for risky tools (human-in-the-loop)
 * @returns {Promise<{answer, steps, usage}>}
 */
export async function runAgent(userMessage, { history = [], approve } = {}) {
  const contents = [
    ...history.map((m) => ({
      role: m.role === "model" ? "model" : "user",
      parts: [{ text: m.text }],
    })),
    { role: "user", parts: [{ text: userMessage }] },
  ];

  const steps = [];
  let totalTokens = 0;

  for (let i = 0; i < MAX_STEPS; i++) {
    const { parts, functionCalls, text, usage } = await generate({
      system: SYSTEM,
      contents,
      tools: functionDeclarations,
      temperature: 0.2,
    });
    totalTokens += usage.totalTokenCount || 0;

    // No tool requested -> the model is done. Final answer.
    if (functionCalls.length === 0) {
      return { answer: text.trim(), steps, usage: { totalTokenCount: totalTokens } };
    }

    // Record the model's tool request turn so the conversation stays valid.
    contents.push({ role: "model", parts });

    // ACT: run each requested tool, OBSERVE: append the result.
    const responseParts = [];
    for (const call of functionCalls) {
      const tool = getTool(call.name);
      let result;

      if (!tool) {
        result = { error: `Unknown tool: ${call.name}` };
      } else if (tool.requiresApproval && approve && !(await approve(call))) {
        result = { declined: true, message: "User declined this action." };
      } else {
        try {
          result = await tool.run(call.args || {});
        } catch (e) {
          result = { error: e.message };
        }
      }

      steps.push({ step: i + 1, tool: call.name, args: call.args, result });
      responseParts.push({
        functionResponse: { name: call.name, response: { result } },
      });
    }

    contents.push({ role: "user", parts: responseParts });
  }

  // Hit the step limit — return whatever we can rather than looping forever.
  return {
    answer: "I reached my step limit before finishing. Here's what I gathered: " +
      JSON.stringify(steps.map((s) => ({ tool: s.tool, result: s.result }))),
    steps,
    usage: { totalTokenCount: totalTokens },
    stoppedAtLimit: true,
  };
}
