# EduSphere — AI-Powered Smart Education Platform

An integrated educational platform combining academic analytics, machine learning, deep learning, generative AI, and agentic AI to support personalized student learning and teacher decision-making.

> **Project status:** Foundation
> **Project type:** AI & Data Science — Final Examination
> **Target demonstration:** Sunday, 27 December 2026

## Vision

Build a functional educational ecosystem that can understand student academic performance, identify learning gaps, generate personalized educational material, and execute a tool-driven learning workflow.

## Mandatory Components

1. Exploratory Data Analysis (EDA)
2. Machine Learning (ML)
3. Deep Learning (DL)
4. Generative AI
5. Django Web Application
6. Agentic AI

Documentation and final demonstration are also part of the assessment.

## Technology Stack

| Layer | Technology |
|---|---|
| Language | Python |
| Backend | Django |
| Initial database | SQLite |
| Frontend | HTML, CSS, Tailwind CSS, HTMX |
| Data analysis | Pandas, NumPy, Matplotlib, Seaborn |
| Machine learning | Scikit-learn |
| Deep learning | PyTorch |
| Generative AI | LLM API |
| Agentic AI | Tool calling and orchestrated functions |
| Version control | Git |

Technology choices may be updated through documented decisions.

## Repository Structure

```text
SmartEducation/
├── apps/                 # Django application modules
├── config/               # Django project configuration
├── docs/                 # Project documentation
├── ml/                   # Data science and model development
├── templates/            # Django templates
├── static/               # CSS, JavaScript and static assets
├── media/                # User-uploaded media
├── tests/                # Automated tests
├── manage.py
├── requirements.txt
└── README.md
```

The structure describes the intended architecture. Directories and integrations are not considered implemented merely because they are documented.

## Core Product Workflow

Student academic records
→ Data preprocessing and analytics
→ ML/DL predictions
→ Weakness identification
→ Generative learning material
→ Agentic learning plan and resource recommendations
→ Progress tracking

## Getting Started

Activate the project virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run migrations and start the development server:

```powershell
python manage.py migrate
python manage.py runserver
```

See [Setup and Deployment](docs/SETUP_AND_DEPLOYMENT.md).

## Documentation

- [Project Overview](docs/PROJECT_OVERVIEW.md)
- [Project Plan](docs/PROJECT_PLAN.md)
- [Requirements Traceability](docs/REQUIREMENTS_TRACEABILITY.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Data Flow](docs/DATA_FLOW.md)
- [Decision Log](docs/DECISION_LOG.md)
- [Development Workflow](docs/DEVELOPMENT_WORKFLOW.md)
- [Setup and Deployment](docs/SETUP_AND_DEPLOYMENT.md)
- [Demonstration Plan](docs/DEMONSTRATION_PLAN.md)

## Project Integrity

- Document actual implementation status.
- Preserve dataset provenance and preprocessing decisions.
- Evaluate models using appropriate metrics.
- Never present synthetic or demonstration data as real student records.
- Keep API credentials and secrets out of Git.
- Test functionality before marking it verified.
- Record significant architectural changes in the decision log.

## Current Progress

- [x] Initial Django project created.
- [x] Python virtual environment established.
- [x] Initial Django dependencies installed.
- [ ] Git repository and baseline commit.
- [ ] Application architecture implemented.
- [ ] Authentication and role management.
- [ ] Academic data and analytics.
- [ ] ML and DL integration.
- [ ] Generative AI integration.
- [ ] Agentic AI workflow.
- [ ] End-to-end testing and demonstration.

Update this section as milestones are completed.

## License

Academic project. Licensing to be determined.
