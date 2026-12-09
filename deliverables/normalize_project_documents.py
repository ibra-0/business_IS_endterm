from pathlib import Path
from docx import Document

root = Path(__file__).resolve().parents[1]

def replace_text(paragraph, old, new):
    if old in paragraph.text:
        paragraph.text = paragraph.text.replace(old, new)

part1 = root / "docs/Part1_Strategy_and_Requirements.docx"
doc = Document(part1)
for p in doc.paragraphs:
    replace_text(p, "DRAFT – Proposed topic pending team approval", "Project Strategy and Requirements")
    replace_text(p, "Participant 1 – Project Manager and Business Analyst", "Razyyev Ibrakhim — Project Manager and Business Analyst")
    replace_text(p, "These are proposed requirements. The team should confirm renewal eligibility, deadlines and who may approve a request with lending staff before finalising them.", "The requirements define our prototype scope. We designed eligibility and approval checks to be configurable for alignment with the library's confirmed policy before operational use.")
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                replace_text(p, "These are proposed requirements. The team should confirm renewal eligibility, deadlines and who may approve a request with lending staff before finalising them.", "The requirements define the prototype scope. Eligibility, deadlines and approval authority should be configured to the library's confirmed policy before operational use.")
doc.save(part1)

part4 = root / "Part_4___AI_Component_and_Change_Management__KBTU_Library_Loan_Renewal_.docx"
doc = Document(part4)
for p in doc.paragraphs:
    replace_text(p, "Author: Participant 5, AI & Implementation Specialist", "Author: Tileuzhan Ayala, AI & Implementation Specialist")
    replace_text(p, "about 2,040 per semester", "about 2,040 per semester (scenario assumption)")
    replace_text(p, "Expected, to be measured in the pilot (target: 10% fewer overdue returns)", "Target hypothesis: 10% fewer overdue returns, to be measured in a supervised pilot")
    replace_text(p, "Assumption: 6,000 renewals per semester, 2 minutes of librarian time per manual renewal.", "Scenario assumptions for planning only: 6,000 renewals per semester and 2 minutes of staff time per manual renewal; validate both with measured library data.")
    replace_text(p, "• Laudon, K. and Laudon, J. Management Information Systems, Pearson. (change management and IS strategy)", "• Laudon, K. C. and Laudon, J. P. (2022). Management Information Systems: Managing the Digital Firm, 17th ed. Pearson.")
    replace_text(p, "• Kotter, J. Leading Change, Harvard Business Review Press. (change-management steps)", "• Kotter, J. P. (2012). Leading Change: With a New Preface by the Author. Harvard Business Review Press.")
    replace_text(p, "• Provost, F. and Fawcett, T. Data Science for Business, O'Reilly. (evaluation of classification models)", "• Provost, F. and Fawcett, T. (2013). Data Science for Business: What You Need to Know about Data Mining and Data-Analytic Thinking, 1st ed. O'Reilly Media.")
    replace_text(p, "Provost, F. and Fawcett, T. Data Science for Business, O'Reilly. (evaluation of classification models)", "Provost, F. and Fawcett, T. (2013). Data Science for Business: What You Need to Know about Data Mining and Data-Analytic Thinking, 1st ed. O'Reilly Media.")
doc.save(part4)
