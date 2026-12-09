from pathlib import Path
from html import escape
import base64
import nbformat

root = Path(__file__).resolve().parents[1]
notebook = nbformat.read(root / "AI_PoC_Loan_Renewal.ipynb", as_version=4)
sections = []
captured = []
for cell in notebook.cells:
    if cell.cell_type == "markdown":
        sections.append("<pre class='markdown'>" + escape(cell.source) + "</pre>")
    else:
        sections.append("<pre class='code'>" + escape(cell.source) + "</pre>")
        for output in cell.get("outputs", []):
            image = output.get("data", {}).get("image/png")
            if image:
                image = "".join(image) if isinstance(image, list) else image
                sections.append("<img alt='Notebook plot' style='max-width:100%' src='data:image/png;base64," + image + "'>")
            text = output.get("text", "")
            if not text:
                text = output.get("data", {}).get("text/plain", "")
            if text:
                text = "".join(text) if isinstance(text, list) else text
                captured.append(text)
                sections.append("<pre class='output'>" + escape(text) + "</pre>")
html = """<!doctype html><html><head><meta charset='utf-8'><title>AI PoC — KBTU Library Renewal</title>
<style>body{max-width:1000px;margin:36px auto;padding:0 24px;font:16px Arial,sans-serif;color:#334155}h1{color:#1e3a5f}.code{background:#f1f5f9;padding:14px;white-space:pre-wrap}.output{background:#fff;padding:12px;white-space:pre-wrap;border-left:3px solid #c2410c}.markdown{white-space:pre-wrap}</style></head><body>
<h1>AI Proof of Concept — Overdue Risk</h1><p>Executed notebook outputs. The dataset is synthetic; reported performance applies to the generated holdout set only.</p>""" + "\n".join(sections) + "</body></html>"
(root / "AI_PoC_Loan_Renewal.html").write_text("\n".join(line.rstrip() for line in html.splitlines()) + "\n")
(root / "evidence/ai").mkdir(parents=True, exist_ok=True)
summary = """# AI experiment — executed results

- Rows: 1,000 synthetic examples; 9 columns (8 input features plus target `overdue`).
- Split: 750 training / 250 test records; stratified, random_state=42.
- Model: scikit-learn `LogisticRegression(max_iter=1000, class_weight='balanced')`.
- Baseline: `DummyClassifier(strategy='most_frequent')`.
- Baseline test metrics: accuracy 0.616, precision 0.000, recall 0.000, F1 0.000, ROC-AUC 0.500.
- Logistic regression: accuracy 0.636, precision 0.523, recall 0.604, F1 0.560, ROC-AUC 0.698 (rounded in the authored report to 0.70).
- Confusion matrix (actual rows, predicted columns): [[101, 53], [38, 58]].
- Decision rule output: 84/250 test cases (33.6%) auto-approve eligible; their overdue rate is 0.214 vs 0.384 overall.

The notebook ran with a temporary working directory, preserving the repository CSV. The experiment's features and outcome labels are generated synthetically; these results do not estimate KBTU library performance. The model is not integrated into the backend. A librarian remains responsible for high-risk cases and loans with holds.
"""
(root / "evidence/ai/AI_Experiment_Results.md").write_text(summary)
