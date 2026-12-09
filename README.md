# Endterm Group Project

## Project concept

The KBTU Library Loan Renewal Service is a working academic prototype for readers and library staff. Readers can view open loans, submit renewal requests, and track decisions. Librarians can review a prioritized queue and approve or decline requests. The project uses synthetic data and represents a proposed service; library policies and operational evidence still require validation with KBTU Library before deployment.

## Part 1

Participant 1, Project Manager and Business Analyst, prepared the business overview, a value chain diagram, the proposed competitive strategy, nine testable requirements and four source references.

- [Part 1 Word document](docs/Part1_Strategy_and_Requirements.docx)
- [Part 1 PDF](docs/Part1_Strategy_and_Requirements.pdf)
- [Value chain diagram](docs/Part1_Diagram.png)

## Backend prototype

The Django REST Framework backend implements Part 1 requirements R1–R8 on PostgreSQL. See the [backend setup and verification guide](backend/README.md) and the [API integration reference](docs/Backend_API.md).

## Other project components

- Part 2 system analysis and architecture are in `System Analyst & Architect Part 2.docx`.
- The BI dashboard is `dashboard/dashboard.html`; KPI definitions are in `dashboard/KPI_documentation.md`.
- The AI proof of concept and its documented evaluation are in `AI_PoC_Loan_Renewal.ipynb` and `Part_4___AI_Component_and_Change_Management__KBTU_Library_Loan_Renewal_.docx`.
- `loans_synthetic.csv` is synthetic modeling data. The separate demo seed creates 120 loans in PostgreSQL.

The dashboard is a static HTML client of the analytics API, not a deployed web frontend. Reported AI metrics are from the notebook and synthetic data and must not be interpreted as measured KBTU outcomes.

## Team

- Razyyev Ibrakhim — Project Manager & Business Analyst
- Uralbayev Almat — System Analyst & Architect
- Yeerhanati Bahetikailaide — Backend & Database Developer
- Tilektes Ismail — Frontend & BI Developer
- Tileuzhan Ayala — AI & Implementation Specialist
