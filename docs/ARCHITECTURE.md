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

### Current Account Application Structure

- `accounts/models.py`: Custom user model and manager.
- `accounts/forms.py`: Authentication form.
- `accounts/views.py`: Login, logout and role-specific views.
- `accounts/urls.py`: Account URL configuration.
- `accounts/tests/`: Authentication, form, role-access and model tests.
- `accounts/templatetags/account_tags.py`: Presentation-ready account identity.
- `accounts/tests/test_account_identity.py`: Identity and logout integration tests.
###  Verification

The account test suite currently contains 38 passing tests, including
nine dedicated identity integration tests.

Coverage includes:

- Authentication and session behavior.
- Login form validation.
- Role-based workspace access.
- User model behavior.
- Dynamic authenticated-user identity.
- Sidebar and account-menu rendering.
- Anonymous-user identity handling.
- CSRF-protected POST logout.

Run verification using:

`python manage.py test accounts -v 2`

Django system checks and migration consistency checks also pass.

### Outstanding Work

- Replace illustrative student dashboard information with real academic records or an explicit demonstration-data state.
- Implement academic data models and workflows.
- Implement functional teacher and administrator dashboards.
- Complete application-level permissions for academic records.
- Implement student and teacher registration.