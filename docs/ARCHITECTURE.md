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
