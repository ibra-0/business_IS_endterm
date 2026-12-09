from pathlib import Path
from docx import Document

root = Path(__file__).resolve().parents[1]
part1 = root / "docs/Part1_Strategy_and_Requirements.docx"
doc = Document(part1)
doc.add_page_break()
doc.add_heading("Requirements Matrix (R1–R9)", level=1)
doc.add_paragraph("Requirements are grouped by type as specified in the project acceptance criteria. Eligibility and policy rules remain subject to confirmation by KBTU Library.")
table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
for cell, text in zip(table.rows[0].cells, ["ID / Type", "Requirement", "Acceptance check"]): cell.text = text
requirements = [
    ("R1", "Functional", "Show each reader their open loans with book title and current due date."),
    ("R2", "Functional", "Accept renewal requests for open loans before the due date; explain invalid or late requests."),
    ("R3", "Functional", "Enforce at most one pending request per loan."),
    ("R4", "Functional", "Order pending staff requests by earliest due date, then oldest request."),
    ("R5", "Functional", "Approval sets a later due date; decline requires a reason and preserves the date."),
    ("R6", "Functional", "Show readers pending/approved/declined status and the new date after approval."),
    ("R7", "Non-functional — Security", "Enforce role and ownership checks server-side; deny unauthorized loan and staff actions."),
    ("R8", "Non-functional — Integrity", "Commit decision, reviewer, timestamp and date change atomically; preserve state on failure."),
    ("R9", "Non-functional — Accessibility", "No dedicated reader interface is implemented; R9 is unmet. Dashboard control focus styling is present, but it does not provide keyboard access to reader loans or renewal submission."),
]
for rid, typ, req in requirements:
    cells = table.add_row().cells
    cells[0].text = f"{rid}\n{typ}"
    cells[1].text = req
    cells[2].text = "Verify through API/unit tests and the reader/staff acceptance flow."
doc.save(part1)

part4 = root / "Part_4___AI_Component_and_Change_Management__KBTU_Library_Loan_Renewal_.docx"
doc = Document(part4)
doc.add_page_break()
doc.add_heading("4.4 Business Case — Summary Table", level=1)
doc.add_paragraph("The following figures are team assumptions for a pilot scenario, not verified KBTU operational data or financial returns.")
table = doc.add_table(rows=1, cols=2)
table.style = "Table Grid"
for cell, text in zip(table.rows[0].cells, ["Item", "Estimate / evidence status"]): cell.text = text
rows = [
    ("Renewal volume", "6,000 per semester assumed; replace with measured library volume."),
    ("Manual handling time", "2 minutes per request assumed; validate using a time study."),
    ("Potential automation", "About 2,040 requests per semester (34% assumption from reported synthetic PoC; not independently reproduced)."),
    ("Potential staff time saved", "About 68 hours per semester (2,040 × 2 minutes); excludes exceptions, oversight and maintenance."),
    ("Overdue outcome", "10% fewer overdue returns is a target hypothesis only; no observed reduction is available."),
    ("Initial cost", "Student development plus one 60-minute workshop per librarian; staff monetary cost not estimated."),
    ("Recurring cost", "Hosting, support and retraining; no institutional quote available."),
    ("Main risks", "Synthetic/poor data, bias, privacy, staff acceptance and unsafe automation; human review and shadow mode proposed."),
    ("Recommendation", "Start in shadow mode; advance only after policy, privacy and data gates, then compare measured outcomes. Retain the non-AI process if benefit is not demonstrated."),
]
for item, estimate in rows:
    cells = table.add_row().cells
    cells[0].text = item
    cells[1].text = estimate
doc.save(part4)
