# Architecture and Technical Decision Log

This file records important technical and architectural decisions.

Use the following statuses: Proposed, Accepted, Superseded, Rejected.

## DEC-001 — Django as the application framework

**Status:** Accepted

**Decision:** Use Django as the primary web framework.

**Reasoning:**
- Built-in authentication and session management.
- ORM and database migrations.
- Admin interface.
- Mature Python ecosystem.
- Suitable integration with data science libraries.

## DEC-002 — Modular Django monolith

**Status:** Accepted

**Decision:** Organize the application into domain-focused Django apps.

**Reasoning:** This provides clear responsibilities without introducing distributed-system complexity under a short deadline.

## DEC-003 — SQLite for initial development

**Status:** Accepted

**Decision:** Begin with SQLite.

**Reasoning:** It removes database setup friction and is sufficient for the initial application foundation.

**Future consideration:** PostgreSQL migration when justified.

## DEC-004 — Server-rendered frontend

**Status:** Accepted

**Decision:** Use Django templates with Tailwind CSS and HTMX.

**Reasoning:** Provides a modern responsive interface while keeping frontend and backend integration simple.

## DEC-005 — Separate AI service boundaries

**Status:** Accepted

**Decision:** Keep EDA, ML, DL, Generative AI and Agentic AI logic outside Django views.

**Reasoning:** Improves testability, clarity and maintainability.

## DEC-006 - PyTorch for deep learning

**Status:** Accepted

**Decision:** Use PyTorch to implement and train a neural network for student performance prediction.

**Reasoning:** PyTorch provides a straightforward way to build and train a neural network for the deep learning component of the assignment.

**Verification:** CPU-based PyTorch installation and the deep learning notebook were successfully tested.

## DEC-007 - One project-wide Python environment

**Status:** Accepted

**Decision:** Use the existing root `.venv` for Django, research packages, PyTorch and Jupyter.

**Reasoning:** A single environment avoids duplicated dependencies and simplifies project setup.

**Verification:** Research dependencies and CPU PyTorch were installed into the root environment. The separate research virtual environment was removed.

## Decision Template

### DEC-XXX — Title

- Date:
- Status:
- Context:
- Decision:
- Alternatives considered:
- Consequences:
- Verification:

## DEC-008 - Frontend implementation stack

**Status:** Accepted

**Decision:** Use Django templates, Tailwind CSS 4, HTMX 2 and vanilla JavaScript.

**Reasoning:**
- Keeps frontend and backend integration within the Django application.
- Avoids unnecessary frontend framework complexity.
- Supports responsive interfaces and progressive enhancement.
- Provides a maintainable foundation for the project's short academic deadline.

**Verification:** Initial UI baseline integrated. Server-side authentication and functional dashboard integration remain pending.

## DEC-009 — Platform-generated account IDs and teacher approval

**Status:** Accepted

**Decision:**

- Generate unique `STD-` IDs for students and `TCH-` IDs for teachers.
- Use generated platform IDs as login usernames.
- Retain personal email addresses for contact and recovery.
- Activate student accounts immediately after registration.
- Require administrator approval for newly registered teachers.
- Manage teacher approval and rejection through Django Admin.

**Reasoning:**

- Avoids requiring users to invent usernames.
- Provides a consistent platform identity.
- Prevents unapproved teacher accounts from accessing teacher functionality.
- Preserves administrator control over teacher access.

**Verification:**

Registration, approval, rejection and access restrictions are covered by automated tests.


## DEC-010 — Assessment and grading workflow

**Status:** Accepted

**Decision:** Keep assessments and academic records within the academics app.
Use one academic record per student per assessment, updating existing records
when grades or feedback change.

**Reasoning:**
- Reuses the existing academic data model.
- Prevents duplicate student grades.
- Keeps teacher assessment management and student results in one domain.
- Enforces teacher ownership and student enrollment at the application boundary.

**Verification:** Automated tests cover creation, grading, updates, permissions,
enrollment restrictions, marks validation, and student result privacy.# Decision Log

This document records important technical and project decisions.

## DEC-011 - Keep research inside the main project

**Status:** Accepted

**Decision:** Store datasets, notebooks and research documentation inside `research/`.

**Reasoning:** Academic research and the Django application are parts of the same SmartEducation project.

## DEC-012 - Use the UCI Student Performance dataset

**Status:** Accepted

**Decision:** Use the UCI Student Performance dataset for exploratory analysis, machine learning and deep learning experiments.

**Reasoning:** It contains student characteristics, study habits and academic grades suitable for investigating student performance.

**Important consideration:** The Mathematics and Portuguese datasets contain overlapping students. They are kept separate in the current experiments rather than treated as independent observations or merged by row position.

## DEC-013 - Separate early and later grade prediction

**Status:** Accepted

**Decision:** Maintain two prediction scenarios:
- Early prediction excludes G1 and G2.
- Later prediction includes G1 and G2.

**Reasoning:** The scenarios represent different points in a student's academic progress and should be evaluated separately.

## DEC-014 - Validate research models before Django integration

**Status:** Accepted

**Decision:** Complete and evaluate the research notebooks before integrating trained models into Django.

**Reasoning:** This keeps experimentation separate from application functionality and makes model evaluation easier to review.


## DEC-015 — Centralized academic performance analytics

**Date:** 26 December 2026

**Status:** Accepted

**Decision:** Keep student and teacher performance calculations in
`academics/services.py` rather than placing calculation logic inside Django views.

**Reasoning:**
- Keeps dashboard views focused on request handling and presentation.
- Allows student and teacher analytics to be tested independently.
- Centralizes weighted percentage and assessment calculations.
- Supports future integration of validated AI recommendations.

**Verification:** Student and teacher dashboards use the analytics services.
Six focused performance tests and the combined application test suite passed.

## DEC-016 — Groq for Generative AI

**Date:** 26 December 2026

**Status:** Accepted

**Decision:** Use Groq's API with the `openai/gpt-oss-20b` model for
student-facing educational content generation.

**Reasoning:**
- Provides an accessible hosted LLM API.
- Avoids requiring local LLM hardware.
- Supports explanations, personalized study plans and practice questions.
- Keeps provider credentials outside source code.

**Security and limitations:**
- API keys are loaded from environment variables.
- Student context is restricted to the authenticated student's records.
- Generated content is advisory and does not modify official academic records.

**Verification:** AI service and view tests pass. The combined academics
and accounts test suite contains 106 passing tests.

## DEC-017 - Bounded Agentic AI tool orchestration

**Date:** 26 December 2026

**Status:** Accepted

**Decision:** Implement Agentic AI as a bounded, student-authorized workflow that can select and execute at most two registered learning tools per request.

**Decision details:**
- Retrieve only the authenticated student's recent academic context.
- Ask Groq to produce a structured action plan.
- Validate the plan and its arguments before executing any action.
- Restrict execution to the registered study-plan, practice-question and topic-explanation tools.
- Reuse the existing GenAI service functions for tool execution.
- Display the summary and tool results in the student interface.

**Reasoning:**
- Demonstrates agentic planning and actual tool use rather than a single generated chatbot response.
- Keeps the workflow understandable and suitable for the academic demonstration.
- Reuses tested GenAI functionality instead of duplicating it.

**Security and limitations:**
- Maximum of two tool executions per request.
- No arbitrary Python, SQL or unregistered tool execution.
- Student role and active subject enrollment are checked.
- No grade, assessment or official academic record changes.
- Generated results are not persisted.
- Live execution requires the configured Groq API key and internet access.

**Verification:** 12 service tests and 7 view tests pass. The combined academics and accounts test suite passes all 125 tests. Live end-to-end demonstration remains part of final verification.
