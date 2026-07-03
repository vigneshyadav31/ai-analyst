// scripts/make-samples.js — generate sample company PDFs for testing RAG.
// Run once with: node scripts/make-samples.js   (then: npm run ingest)
import PDFDocument from "pdfkit";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const docsDir = path.join(__dirname, "..", "documents");
fs.mkdirSync(docsDir, { recursive: true });

const DOCS = {
  "Employee_Handbook.pdf": [
    "ACME CORP — EMPLOYEE HANDBOOK",
    "Leave Policy: Every full-time employee is entitled to 12 days of paid annual leave per calendar year. Unused leave of up to 5 days may be carried over to the next year. Sick leave is 10 days per year and requires a medical certificate for absences longer than 2 days.",
    "Working Hours: Standard working hours are 9:00 AM to 6:00 PM, Monday to Friday, with a one-hour lunch break. Employees may work remotely up to 2 days per week with manager approval.",
    "Probation: New employees serve a probation period of 3 months. During probation, either party may terminate employment with 1 week notice.",
    "Reimbursements: Travel expenses are reimbursed at 12 rupees per kilometer. Submit claims within 30 days with original receipts.",
  ],
  "Company_Rules.pdf": [
    "ACME CORP — CODE OF CONDUCT AND RULES",
    "Confidentiality: Employees must not share customer data, source code, or internal documents with anyone outside the company. Violations may result in immediate termination.",
    "IT Security: Passwords must be at least 12 characters and changed every 90 days. Never share your API keys or login credentials. Report any suspected security incident to security@acme.example within 1 hour.",
    "Dress Code: Business casual attire is expected on client-facing days. Casual dress is permitted on Fridays.",
    "Anti-Harassment: ACME maintains a zero-tolerance policy toward harassment of any kind. Complaints can be filed confidentially with Human Resources.",
  ],
  "Products.pdf": [
    "ACME CORP — PRODUCT CATALOG",
    "AcmeCloud: A managed hosting platform. Starter plan is 499 rupees per month for 1 project. Pro plan is 1999 rupees per month for 10 projects and priority support.",
    "AcmeAnalytics: A dashboard product for business metrics. It integrates with AcmeCloud and supports CSV and API data sources. The free tier allows up to 3 dashboards.",
    "Support: All paid plans include email support with a 24-hour response time. Pro plans include phone support during business hours.",
  ],
};

for (const [name, paragraphs] of Object.entries(DOCS)) {
  const doc = new PDFDocument({ margin: 50 });
  doc.pipe(fs.createWriteStream(path.join(docsDir, name)));
  doc.fontSize(18).text(paragraphs[0], { underline: true });
  doc.moveDown();
  doc.fontSize(12);
  for (const p of paragraphs.slice(1)) {
    doc.text(p, { align: "left" });
    doc.moveDown();
  }
  doc.end();
  console.log("created", name);
}
