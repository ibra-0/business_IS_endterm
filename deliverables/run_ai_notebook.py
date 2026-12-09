from pathlib import Path
from tempfile import TemporaryDirectory
import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter

root = Path(__file__).resolve().parents[1]
notebook_path = root / "AI_PoC_Loan_Renewal.ipynb"
notebook = nbformat.read(notebook_path, as_version=4)
with TemporaryDirectory(prefix="kbtu-ai-run-") as temp_dir:
    client = NotebookClient(notebook, timeout=180, kernel_name="python3", resources={"metadata": {"path": temp_dir}})
    executed = client.execute()
    nbformat.write(executed, notebook_path)
    html, _ = HTMLExporter().from_notebook_node(executed)
    (root / "AI_PoC_Loan_Renewal.html").write_text(html)
    text = "\n".join("".join(cell.get("source", [])) for cell in executed.cells if cell.cell_type == "code")
    outputs = []
    for cell in executed.cells:
        for output in cell.get("outputs", []):
            if output.output_type == "stream":
                outputs.append(output.text)
            elif output.output_type in ("execute_result", "display_data"):
                data = output.get("data", {})
                if "text/plain" in data:
                    outputs.append(str(data["text/plain"]))
    report = "# AI proof-of-concept execution\n\n"
    report += "Notebook executed with a temporary working directory so its generated CSV did not replace the repository dataset.\n\n"
    report += "## Captured notebook outputs\n\n```text\n" + "\n".join(outputs) + "\n```\n\n"
    report += "The experiment uses generated synthetic data. Results characterize this generated test split only and are not KBTU operational estimates.\n"
    (root / "evidence/ai").mkdir(parents=True, exist_ok=True)
    (root / "evidence/ai/AI_Experiment_Results.md").write_text(report)
