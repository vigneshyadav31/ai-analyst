// tools/database.js — query a (mock) company employee database.
// In a real app this would hit Postgres/Mongo; here it's an in-memory table so the
// agent has something concrete to query.
const EMPLOYEES = [
  { id: 1, name: "Asha Rao", department: "Engineering", leaveBalance: 8, manager: "Vikram Shah" },
  { id: 2, name: "Vikram Shah", department: "Engineering", leaveBalance: 11, manager: "CEO" },
  { id: 3, name: "Priya Nair", department: "Sales", leaveBalance: 4, manager: "Rahul Menon" },
  { id: 4, name: "Rahul Menon", department: "Sales", leaveBalance: 12, manager: "CEO" },
  { id: 5, name: "John Lee", department: "Support", leaveBalance: 6, manager: "Priya Nair" },
];

export const schema = {
  name: "query_database",
  description:
    "Look up an employee record by name (case-insensitive, partial match allowed). Returns department, leave balance, and manager.",
  parameters: {
    type: "object",
    properties: {
      name: { type: "string", description: "Full or partial employee name" },
    },
    required: ["name"],
  },
};

export async function run({ name }) {
  const q = String(name).toLowerCase();
  const matches = EMPLOYEES.filter((e) => e.name.toLowerCase().includes(q));
  if (matches.length === 0) return { error: `No employee matching "${name}".` };
  return { matches };
}
