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
| ML-02 | Classify student academic outcomes | Pending | Not implemented |
| ML-03 | Identify students at academic risk | Pending | Not implemented |
| ML-04 | Evaluate regression models using MAE, RMSE and R² | Verified | ML notebook |
| DL-01 | Build a neural network for grade prediction | Verified | PyTorch notebook |
| DL-02 | Train and evaluate the neural network | Verified | PyTorch notebook |
| DL-03 | Integrate deep learning inference into Django | Pending | Not implemented |
| AI-01 | Generate personalized educational content | Pending | Not implemented |
| AI-02 | Generate learning recommendations using GenAI | Pending | Not implemented |
| AG-01 | Analyze student needs through an AI agent | Pending | Not implemented |
| AG-02 | Execute a personalized learning workflow | Pending | Not implemented |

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

## Research Workspace Requirements

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| SUB-01 | Establish a research workspace | Verified | `research/` |
| SUB-02 | Create and execute research notebooks | Verified | Three notebooks |
| SUB-03 | Save trained model artifacts | Pending | Not implemented |
| SUB-04 | Integrate research models into the application | Pending | Not implemented |
| SUB-05 | Use a documented external dataset | Verified | UCI dataset documentation |
| SUB-06 | Maintain research documentation | In Progress | Research README |
| SUB-07 | Retain original dataset files and provenance | Verified | Raw dataset directory |
| SUB-08 | Complete final AI integration | Pending | Not implemented |

## Important Notes

- Early prediction excludes G1 and G2.
- Later prediction includes G1 and G2.
- Regression results are documented in `research/README.md`.
- The research notebooks use the same project-level Python environment as Django.
- A completed notebook does not mean its model has been integrated into the Django application.
