// tools/email.js — send an email (mock: records it to logs/emails.json instead of
// actually sending, so it's safe to run). This is a "risky" action -> human-in-the-loop.
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const FILE = path.join(__dirname, "..", "logs", "emails.json");

export const schema = {
  name: "send_email",
  description: "Send an email to a recipient. This is a real-world action and requires confirmation.",
  parameters: {
    type: "object",
    properties: {
      to: { type: "string", description: "Recipient email address" },
      subject: { type: "string" },
      body: { type: "string" },
    },
    required: ["to", "subject", "body"],
  },
};

// Marks this tool as needing human approval before it runs (Phase 15 — human-in-the-loop).
export const requiresApproval = true;

export async function run({ to, subject, body }) {
  const record = { to, subject, body, sentAt: new Date().toISOString() };
  let all = [];
  try {
    all = JSON.parse(fs.readFileSync(FILE, "utf8"));
  } catch {}
  all.push(record);
  fs.mkdirSync(path.dirname(FILE), { recursive: true });
  fs.writeFileSync(FILE, JSON.stringify(all, null, 2));
  return { ok: true, message: `Email queued to ${to}`, record };
}
