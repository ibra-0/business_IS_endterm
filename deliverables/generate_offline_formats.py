from pathlib import Path
import re

from docx import Document
from docx.shared import Inches, Pt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches as PInches, Pt as PPt

ROOT = Path(__file__).resolve().parents[1]
DELIVERABLES = ROOT / "deliverables"

def clean_tex(value):
    value = re.sub(r"\\url\{([^}]*)\}", r"\1", value)
    value = re.sub(r"\\textit\{([^}]*)\}", r"\1", value)
    value = re.sub(r"\\texttt\{([^}]*)\}", r"\1", value)
    value = value.replace("\\%", "%").replace("\\&", "&")
    return value

tex = (DELIVERABLES / "Final_Project_Report.tex").read_text()
doc = Document()
section = doc.sections[0]
section.top_margin = section.bottom_margin = Inches(0.8)
section.left_margin = section.right_margin = Inches(0.9)
doc.styles["Normal"].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(11)
doc.add_heading("KBTU Library Loan Renewal Service", 0)
doc.add_paragraph("Information Systems Group Project | December 2026")
doc.add_paragraph("Team: Razyyev Ibrakhim; Uralbayev Almat; Yeerhanati Bahetikailaide; Tilektes Ismail; Tileuzhan Ayala")
for line in tex.splitlines():
    match = re.match(r"\\section\{(.+)\}", line)
    if match:
        doc.add_heading(clean_tex(match.group(1)), level=1)
    elif line.startswith("\\item "):
        doc.add_paragraph(clean_tex(line[6:]), style="List Number")
    elif line.strip() and not line.startswith("\\") and line not in ("\\begin{document}", "\\end{document}"):
        doc.add_paragraph(clean_tex(line))
doc.save(DELIVERABLES / "Final_Project_Report.docx")

slides = [
    ("KBTU Library Loan Renewal Service", ["Information Systems Group Project", "Working Prototype · BI Analytics · AI Proof of Concept", "Razyyev Ibrakhim — Project Manager & Business Analyst", "Uralbayev Almat — System Analyst & Architect", "Yeerhanati Bahetikailaide — Backend & Database Developer", "Tilektes Ismail — Frontend & BI Developer", "Tileuzhan Ayala — AI & Implementation Specialist", "github.com/ibra-0/business_IS_endterm · December 2026"]),
    ("Business Problem & Strategy | Part 1", ["Informal renewal channels make request tracking and decision status less transparent.", "Value Chain focus: Technology Development + Service Delivery.", "Focused differentiation through clear self-service and status visibility.", "Requirements R1–R6: functional loan, request, queue and decision features.", "Requirements R7–R9: server-side security, transaction integrity and keyboard accessibility.", "Operational baselines will be measured with library staff; no KBTU statistics are assumed."]),
    ("Process Redesign & Architecture | Part 2", ["AS-IS: reader contacts the desk → staff locates loan and checks eligibility → decision and follow-up.", "TO-BE: authenticated request → eligibility/duplicate checks → staff queue → decision, due-date update and notification.", "IS mapping: TPS core; MIS/BI reporting; DSS only as a separate AI PoC.", "PostgreSQL ERD: users, books, loans, renewal_requests, decision_logs, notifications.", "Django REST + JWT + PostgreSQL in Docker Compose; Swagger/OpenAPI contract."]),
    ("Working Prototype & Live Demo | Part 3", ["Reader API: list own open loans and submit renewal requests.", "Database prevents duplicate pending requests; staff queue is prioritized by due date.", "Librarian API: approve with later date or decline with reason; transaction and audit log.", "In-app notification and reader request history expose outcomes.", "Verification: 12 Django tests passed; system check and OpenAPI validation passed.", "4-minute demo: Swagger → analyst KPIs → reader loan/request → staff decision endpoints."]),
    ("Database & BI Decision Support | Part 3", ["Seeded synthetic database: 22 users · 120 books · 120 loans · 90 requests · 60 decisions.", "Six SQL checks executed; counts and due-date exposure are in evidence/sql/.", "Six live-API KPIs: Total Requests · Pending Requests · Approval Rate · Avg Decision Time · Overdue Open Loans · Loans Due ≤7 Days.", "Operational structured decision: prioritize pending requests and due-soon loans.", "Managerial semi-structured decision: review workload and turnaround trends."]),
    ("AI Proof of Concept & Change Management | Part 4", ["Executed Logistic Regression on 1,000 synthetic rows, eight features; 750/250 stratified split.", "Holdout: ROC-AUC 0.698; accuracy 0.636; recall 0.604. Majority baseline accuracy 0.616.", "Low-risk rule selected 84/250 cases (33.6%); overdue proportion 0.214 in selected set vs 0.384 overall.", "Human in the loop: holds and higher-risk cases go to librarian; PoC is not integrated into API.", "Kotter-informed training and shadow pilot. Business case: 6,000 × 34% × 2 min ≈ 68 staff hours (assumptions to validate)."]),
    ("Summary & Rollout Roadmap", ["Built and tested a working backend, PostgreSQL schema, analytics API and six-KPI dashboard.", "Limitations: synthetic records; AI metrics depend on synthetic data; no measured KBTU service impact.", "Phase 1: shadow mode with librarian decisions and approved data.", "Phase 2: limited supervised pilot; compare service time, overdue outcomes and overrides.", "Phase 3: expand only after policy, privacy, fairness and benefit review."]),
]
prs = Presentation()
prs.slide_width = PInches(13.333)
prs.slide_height = PInches(7.5)
for i, (title, bullets) in enumerate(slides):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background.fill
    bg.solid(); bg.fore_color.rgb = RGBColor(255, 255, 255)
    box = slide.shapes.add_textbox(PInches(0.75), PInches(0.45), PInches(11.8), PInches(0.8))
    tf = box.text_frame; tf.text = title
    p = tf.paragraphs[0]; p.font.name = "Arial"; p.font.size = PPt(27); p.font.bold = True; p.font.color.rgb = RGBColor(30, 58, 95)
    body = slide.shapes.add_textbox(PInches(1.0), PInches(1.7), PInches(11.2), PInches(4.8)).text_frame
    body.word_wrap = True
    for j, bullet in enumerate(bullets):
        p = body.paragraphs[0] if j == 0 else body.add_paragraph()
        p.text = bullet; p.level = 0; p.font.name = "Arial"; p.font.size = PPt(19 if i == 0 else 18); p.font.color.rgb = RGBColor(51, 65, 85); p.space_after = PPt(14)
        pPr = p._p.get_or_add_pPr()
        from pptx.oxml import parse_xml
        from pptx.oxml.ns import nsdecls
        pPr.append(parse_xml(f'<a:buChar {nsdecls("a")} char="•"/>'))
    foot = slide.shapes.add_textbox(PInches(0.8), PInches(7.05), PInches(11.8), PInches(0.25)).text_frame
    foot.text = f"KBTU Library Loan Renewal Service  |  {i+1} / {len(slides)}"
    foot.paragraphs[0].font.size = PPt(10); foot.paragraphs[0].font.color.rgb = RGBColor(194, 65, 12)
prs.save(DELIVERABLES / "Final_Project_Presentation.pptx")
