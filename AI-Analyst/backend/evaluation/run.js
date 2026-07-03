// evaluation/run.js — Phase 18: golden-set evaluation with LLM-as-judge + regression.
// Run with:  npm run eval
// How do you measure a non-deterministic system? You don't diff strings — you ask a
// judge model whether the answer matches the expected fact, and track the score over time.
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";
import { answerQuestion } from "../services/rag.js";
import { chatJSON } from "../services/gemini.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const golden = JSON.parse(fs.readFileSync(path.join(__dirname, "goldenset.json"), "utf8"));
const HISTORY_FILE = path.join(__dirname, "results.json");

const JUDGE_SYSTEM = `You are a strict evaluator. Given a QUESTION, the EXPECTED fact, and the ACTUAL answer,
decide if the ACTUAL answer is correct. Respond ONLY as JSON:
{"correct": true|false, "reason": "short reason"}.
An answer is correct if it conveys the expected fact (wording may differ).
If the expected behaviour is to refuse and the actual answer refuses / says it can't find it, mark correct.`;

async function judge(question, expected, actual) {
  const { data } = await chatJSON({
    system: JUDGE_SYSTEM,
    prompt: `QUESTION: ${question}\nEXPECTED: ${expected}\nACTUAL: ${actual}`,
    temperature: 0,
    maxTokens: 200,
  });
  return data || { correct: false, reason: "judge failed to return JSON" };
}

async function main() {
  console.log(`Running evaluation on ${golden.length} questions...\n`);
  const results = [];
  let correct = 0;
  let hallucinations = 0;

  for (const item of golden) {
    const r = await answerQuestion(item.question);
    const verdict = await judge(item.question, item.expected, r.answer);

    // A hallucination = it answered confidently when it should have refused.
    const refused = !r.grounded || /couldn't find|cannot find|don't have/i.test(r.answer);
    const hallucinated = item.shouldRefuse && !refused;
    if (hallucinated) hallucinations++;
    if (verdict.correct) correct++;

    results.push({
      question: item.question,
      answer: r.answer,
      grounded: r.grounded,
      correct: verdict.correct,
      hallucinated,
      reason: verdict.reason,
    });

    const mark = verdict.correct ? "✓" : "✗";
    console.log(`${mark} ${item.question}`);
    if (!verdict.correct) console.log(`    expected: ${item.expected}\n    got:      ${r.answer}\n    judge:    ${verdict.reason}`);
  }

  const accuracy = correct / golden.length;
  const summary = {
    time: new Date().toISOString(),
    total: golden.length,
    correct,
    accuracy: Number(accuracy.toFixed(3)),
    hallucinations,
  };

  console.log(`\n──────────────────────────────`);
  console.log(`Accuracy:       ${(accuracy * 100).toFixed(0)}% (${correct}/${golden.length})`);
  console.log(`Hallucinations: ${hallucinations}`);

  // Regression check: compare against the previous run.
  let history = [];
  try {
    history = JSON.parse(fs.readFileSync(HISTORY_FILE, "utf8"));
  } catch {}
  const prev = history[history.length - 1];
  if (prev) {
    const delta = summary.accuracy - prev.accuracy;
    console.log(`Previous run:   ${(prev.accuracy * 100).toFixed(0)}%  (${delta >= 0 ? "+" : ""}${(delta * 100).toFixed(0)}%)`);
    if (delta < -0.05) console.log(`⚠️  REGRESSION: accuracy dropped more than 5 points.`);
  }

  history.push(summary);
  fs.writeFileSync(HISTORY_FILE, JSON.stringify(history, null, 2));
  fs.writeFileSync(path.join(__dirname, "last-run.json"), JSON.stringify(results, null, 2));

  // Non-zero exit on failure makes this usable as a CI regression gate.
  if (accuracy < 0.8) {
    console.log(`\n❌ Accuracy below 80% threshold.`);
    process.exit(1);
  }
  console.log(`\n✅ Passed.`);
}

main().catch((e) => {
  console.error("eval failed:", e?.response?.data || e.message);
  process.exit(1);
});
