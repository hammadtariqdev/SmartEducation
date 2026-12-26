# Requirements Traceability

This document tracks assignment requirements against the current SmartEducation implementation.

Status meanings:

- **Verified:** Implemented and tested or successfully executed.
- **Implemented:** Implemented, but further verification is needed.
- **In Progress:** Partially completed.
- **Pending:** Not implemented yet.

## Data Science Requirements

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| EDA-01 | Load and inspect the student dataset | Verified | EDA notebook |
| EDA-02 | Examine missing values and duplicate records | Verified | EDA notebook |
| EDA-03 | Explore student characteristics and study habits | Verified | EDA notebook |
| EDA-04 | Analyze grade distributions and relationships | Verified | EDA notebook |
| EDA-05 | Compare Mathematics and Portuguese results | Verified | EDA notebook |
| ML-01 | Predict final student grades using regression | Verified | ML notebook |
| ML-02 | Classify student academic outcomes | Verified | ML classification notebook |
| ML-03 | Identify students at academic risk in the research dataset | Verified | ML classification notebook; exploratory threshold G3 < 10 |
| ML-04 | Evaluate regression models using MAE, RMSE and R² | Verified | ML notebook |
| DL-01 | Build a neural network for grade prediction | Verified | PyTorch notebook |
| DL-02 | Train and evaluate the neural network | Verified | PyTorch notebook |
| DL-03 | Integrate deep learning inference into Django | Pending | Not implemented |
| AI-01 | Generate personalized educational content | Verified | Groq AI tutor, study plans and practice MCQs; AI service and view tests |
| AI-02 | Generate learning recommendations using GenAI | Verified | Personalized seven-day study plan using student-specific academic context |
| AG-01 | Analyze student needs through an AI agent | Implemented | Agent service retrieves the student's own academic context and requests a structured action plan; service tests |
| AG-02 | Execute a personalized learning workflow | Implemented | Validated agent plans execute up to two allowlisted GenAI tools; service and view tests |

## Django Application Requirements

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| DJ-01 | Student and teacher registration | Verified | Account tests |
| DJ-02 | Student and teacher authentication | Implemented | Authentication workflow |
| DJ-03 | Platform-generated student and teacher IDs | Implemented | Account implementation |
| DJ-04 | Teacher approval by administrator | Pending | Further end-to-end verification |
| DJ-05 | Role-based dashboards and access | Verified | Application implementation |
| DJ-06 | Subject management | Implemented | Academic application |
| DJ-07 | Student enrollment in subjects | Verified | Enrollment tests |
| DJ-08 | Teacher access limited to their own subjects | Verified | Academic access controls |
| DJ-09 | Student access limited to enrolled subjects | Verified | Academic access controls |
| DJ-10 | Assessment creation | Verified | Assessment workflow |
| DJ-11 | Assessment grading | Verified | Grading workflow |
| DJ-12 | Student assessment results | Verified | Student results workflow |
| DJ-13 | Academic record updates | Verified | Assessment and grading workflow |
| DJ-14 | Assessment validation and ownership checks | Verified | Academic tests |
| DJ-15 | Display student academic performance analytics | Verified | Student dashboard and performance service tests |
| DJ-16 | Display teacher class and subject performance analytics | Verified | Teacher dashboard and performance service tests |

## Research Workspace Requirements

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| SUB-01 | Establish a research workspace | Verified | `research/` |
| SUB-02 | Create and execute research notebooks | Verified | Four notebooks: EDA, ML regression, DL and ML classification |
| SUB-03 | Save trained model artifacts | Verified | `research/models/` classification artifacts |
| SUB-04 | Integrate research models into the application | Pending | Application feature mapping and inference not implemented |
| SUB-05 | Use a documented external dataset | Verified | UCI dataset documentation |
| SUB-06 | Maintain research documentation | In Progress | Research README |
| SUB-07 | Retain original dataset files and provenance | Verified | Raw dataset directory |
| SUB-08 | Complete final AI integration | Pending | Not implemented |

## Important Notes

- Early prediction excludes G1 and G2.
- Later prediction includes G1 and G2.
- Regression and classification results are documented in `research/README.md`.
- Early and later Random Forest classification pipelines and metadata are saved in `research/models/`.
- The research notebooks use the same project-level Python environment as Django.
- The classification risk threshold G3 < 10 is exploratory, not an official academic policy.
- The current Django application does not collect all features required by the research classifiers.
- A completed notebook or saved artifact does not mean its model has been integrated into the Django application.
- Student and teacher performance analytics use actual SmartEducation academic records and are integrated into their dashboards.
- Generative AI tools use Groq to generate topic explanations, personalized study plans and practice MCQs.
- AI-generated content is advisory, is not persisted as an official academic record, and does not modify grades or assessments.
- Agentic AI retrieves only the authenticated student's own academic context and permits at most two registered learning tools per request.
- Agentic AI validates LLM-generated actions against an allowlist; it cannot execute arbitrary code or SQL.
- Agentic AI results are displayed to the student but are not persisted.
- AG-01 and AG-02 are implemented and automatically tested; live end-to-end demonstration is still required before marking them Verified.
