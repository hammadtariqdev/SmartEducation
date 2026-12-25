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

## DEC-006 — PyTorch for deep learning

**Status:** Proposed

**Decision:** PyTorch is the preferred DL framework, subject to hardware and installation verification.

## DEC-007 — Initial project environment

**Status:** Accepted

**Decision:** Use Python virtual environments and pip on Windows for the W530 development environment.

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
enrollment restrictions, marks validation, and student result privacy.