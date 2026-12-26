# System Architecture

## 1. Architectural Approach

SmartEducation uses a modular Django monolith.

Django owns authentication, authorization, persistence, request handling, and application orchestration.

AI and data science capabilities are exposed through separate service modules. Views must not contain model training logic, direct LLM orchestration, or complex academic calculations.

## 2. Logical Components

### Presentation Layer

- Django templates.
- Tailwind CSS.
- HTMX interactions.
- Student and teacher interfaces.

### Application Layer

- Accounts and authorization.
- Academic records.
- Assessments.
- Analytics.
- Learning plans.
- AI assistant workflows.

### Intelligence Layer

- EDA and preprocessing.
- ML prediction and classification.
- DL inference.
- Generative AI.
- Agentic orchestration and tools.

### Persistence Layer

- Django ORM.
- SQLite during initial development.
- PostgreSQL as a planned production-capable database option.
- Controlled storage for uploaded files and model artifacts.

## 3. Intended Django Applications

| App | Responsibility |
|---|---|
| accounts | Identity, authentication and roles |
| academics | Subjects, classes and academic records |
| assessments | Quizzes, questions and results |
| analytics | Academic metrics and predictions |
| learning | Study plans and learning resources |
| ai_assistant | Generative AI and agent orchestration |

## 4. Service Boundaries

- Views handle HTTP requests and responses.
- Forms and validators handle input validation.
- Application services coordinate use cases.
- Models and repositories handle persistence.
- ML services handle preprocessing and inference.
- Generative AI services handle educational content generation.
- Agent tools expose controlled application capabilities.

## 5. Security

- Enforce role-based access control.
- Students must only access their authorized records.
- Teachers must only access permitted academic groups.
- Protect credentials through environment configuration.
- Never expose API keys to browser-side code.
- Validate uploaded files.
- Keep sensitive student information out of logs.

## 6. Architecture Status

This document describes the intended architecture. Actual module boundaries and integrations must be updated as implementation progresses.


## 7. Current Implementation Status


### Implemented

- Custom Django user model using `AbstractUser`.
- Student, teacher and administrator application roles.
- Custom login form with username, password and remember-me fields.
- Django session-based authentication.
- Browser-session expiry when remember-me is disabled.
- Fourteen-day session expiry when remember-me is enabled.
- POST-based logout.
- Role-specific workspace routing.
- Login protection for authenticated routes.
- Role-based workspace access restrictions.
- Separate application administrator role and Django staff privileges.
- Dynamic authenticated-user identity in shared navigation.
- Full-name display with username fallback.
- User initials and role display.
- Authenticated account menu with username and email.
- Personalized student dashboard greeting.
- Separate student and teacher registration.
- Automatically generated STD- and TCH-prefixed platform login IDs.
- Personal email addresses retained for account contact and recovery.
- Student accounts activated immediately after registration.
- Teacher applications created with pending approval status.
- Administrator-controlled teacher approval and rejection through Django Admin.
- Teacher application status page for pending and rejected applications.
- Server-side restriction of teacher workspace access to approved teachers.
- Teacher-managed student enrollment using generated student platform IDs.
- Server-side validation of student account type and active status.
- Subject-owner authorization for enrollment management.
- Duplicate enrollment prevention using the database unique constraint.
- Student dashboards displaying only their own active subject enrollments.
- Teacher dashboards displaying enrolled student IDs for their own subjects.

### Current Account Application Structure

- `accounts/models.py`: Custom user model and manager.
- `accounts/forms.py`: Authentication form.
- `accounts/views.py`: Login, logout and role-specific views.
- `accounts/urls.py`: Account URL configuration.
- `accounts/tests/`: Authentication, form, role-access and model tests.
- `accounts/templatetags/account_tags.py`: Presentation-ready account identity.
- `accounts/tests/test_account_identity.py`: Identity and logout integration tests.
- `accounts/admin.py`: Teacher application approval and rejection actions.
- `accounts/tests/test_registration.py`: Registration and platform ID tests.
- `accounts/tests/test_teacher_approval.py`: Approval workflow and access restriction tests.
- `accounts/migrations/`: Teacher approval status and existing-teacher data migration.

### Performance Analytics

The academics application provides centralized academic performance calculations through `academics/services.py`.

- `get_student_performance()` calculates a student's overall and subject-level weighted percentages.
- Student analytics include completed assessments, pending assessments and recent graded records.
- `get_teacher_performance()` calculates class-level and subject-level performance for a teacher's active subjects.
- Teacher analytics include enrolled student counts, assessment counts, graded records and students without results.
- Student and teacher dashboards consume these services instead of containing their own calculation logic.
- Performance queries are scoped to the relevant student or teacher.

The analytics services are covered by six focused tests for calculations, access isolation and empty states.

### Assessment and Grading Workflow

The academics application supports the assessment lifecycle:

- Approved teachers can create assessments for their own active subjects.
- Assessments support quizzes, assignments, midterms, and final examinations.
- Teachers can view enrolled students for an assessment.
- Teachers can record marks and individual feedback.
- Existing grades can be updated without creating duplicate records.
- Students can view assessments belonging to their enrolled subjects.
- Students can view their own marks and teacher feedback.
- Ungraded assessments are displayed as pending.

#### Access Control and Data Integrity

- Assessment management is restricted to approved teachers.
- Teachers can only manage assessments belonging to their own subjects.
- Grade submission requires an existing student enrollment.
- Students cannot access teacher grading functionality.
- Student result queries are restricted to the authenticated student.
- Marks cannot exceed the assessment's maximum marks.
- Database uniqueness constraints prevent duplicate student-assessment records.

### Generative AI Learning Features

The academics application provides student-facing Generative AI tools.

- `academics/ai_services.py` handles Groq API integration and educational content generation.
- `academics/ai_views.py` handles HTTP requests, student-role checks and subject authorization.
- `templates/academics/ai_learning.html` provides the student interface.
- Groq API credentials and model configuration are loaded from environment variables.
- Students can generate topic explanations, seven-day study plans and practice MCQs.
- AI access is restricted to the authenticated student's active enrolled subjects.
- Study-plan context uses only the student's own recent academic records and pending assessments.
- Generated content is displayed to the student without modifying grades or official academic records.

### Agentic AI Learning Workflow

The bounded agent workflow is implemented in `academics/agent_services.py`.

- `academics/agent_views.py` handles the student-facing HTTP workflow and role/subject access checks.
- `academics/agent_services.py` retrieves the student's academic context, requests a structured action plan and validates the proposed actions.
- The agent can select up to two registered tools: study-plan generation, practice-question generation and topic explanation.
- The selected tools reuse the existing functions in `academics/ai_services.py`.
- The agent cannot execute arbitrary code, SQL or unregistered tools.
- The workflow is request-bounded and does not run an unrestricted autonomous loop.
- Generated results are displayed to the student but are not saved as official academic records.
- No database model or migration was required.

### Verification

The combined `academics` and `accounts` test suites currently contain 125 passing tests.

Coverage includes:

- Authentication and session behavior.
- Login form validation.
- Student and teacher registration.
- Platform ID generation and role assignment.
- Duplicate email and password validation.
- Role-based workspace access.
- Teacher approval and rejection.
- Pending and rejected teacher access restrictions.
- User model behavior.
- Dynamic authenticated-user identity.
- Sidebar and account-menu rendering.
- CSRF-protected POST logout.

Run verification using:

`python manage.py test academics accounts --verbosity 1`

The latest verification completed with 125 passing tests. Ruff checks and Django system checks also pass. Migration consistency has not yet been independently verified.

## Research Progress

The research workspace is maintained in the `research/` directory.

Completed notebooks:

- `01_exploratory_data_analysis.ipynb`: Exploratory analysis of the UCI Student Performance dataset.
- `02_machine_learning.ipynb`: Early and later final-grade prediction using regression models.
- `03_deep_learning.ipynb`: Early and later final-grade prediction using a PyTorch neural network.
- `04_ml_classification.ipynb`: Early and later academic risk classification experiments.

All four notebooks have been executed successfully. Early and later Random Forest classification pipelines and their metadata are saved in `research/models/`. They use the project-wide Python environment. Dataset details, experiment results and limitations are documented in `research/README.md`.

The classification models use features from the UCI research dataset. The current Django application does not collect all those features, so these classifiers are not yet used for individual student predictions.

## Outstanding Work

- Evaluate research prediction models with cross-validation.
- Design and validate a suitable feature mapping before integrating research model inference into Django.
- Complete cross-validation and validated feature mapping for research model inference.
- Integrate suitable research model inference into Django where application data supports it.
- Complete live end-to-end testing of GenAI and Agentic AI with the configured provider.
- Complete final integration and demonstration testing.
