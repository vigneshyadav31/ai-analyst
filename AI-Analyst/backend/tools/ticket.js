// tools/ticket.js — file a support/IT ticket (mock: stores to logs/tickets.json).
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const FILE = path.join(__dirname, "..", "logs", "tickets.json");

export const schema = {
  name: "create_ticket",
  description: "Create a support or IT ticket. Returns a ticket id.",
  parameters: {
    type: "object",
    properties: {
      title: { type: "string" },
      description: { type: "string" },
      priority: { type: "string", enum: ["low", "medium", "high"] },
    },
    required: ["title", "description"],
  },
};

export const requiresApproval = true;

export async function run({ title, description, priority = "medium" }) {
  let all = [];
  try {
    all = JSON.parse(fs.readFileSync(FILE, "utf8"));
  } catch {}
  const ticket = {
    id: `TKT-${1000 + all.length + 1}`,
    title,
    description,
    priority,
    status: "open",
    createdAt: new Date().toISOString(),
  };
  all.push(ticket);
  fs.mkdirSync(path.dirname(FILE), { recursive: true });
  fs.writeFileSync(FILE, JSON.stringify(all, null, 2));
  return { ok: true, ticket };
}
