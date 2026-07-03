// tools/index.js — the tool registry.
// Each tool module exports: schema (name/description/parameters), run(args), and
// optionally requiresApproval (human-in-the-loop for risky actions).
import * as weather from "./weather.js";
import * as database from "./database.js";
import * as email from "./email.js";
import * as ticket from "./ticket.js";
import * as searchDocuments from "./searchDocuments.js";

const modules = [searchDocuments, weather, database, email, ticket];

export const tools = Object.fromEntries(
  modules.map((m) => [
    m.schema.name,
    { schema: m.schema, run: m.run, requiresApproval: !!m.requiresApproval },
  ])
);

// The function declarations Gemini needs to know what it can call.
export const functionDeclarations = modules.map((m) => m.schema);

export function getTool(name) {
  return tools[name];
}
