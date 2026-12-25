# Requirements Traceability Matrix

Source: Final Examination — AI-Powered Smart Education Platform.

This document maps the official examination brief to implementation and verification evidence.

| ID | Requirement | Planned implementation | Evidence | Status |
|---|---|---|---|---|
| EDA-01 | Analyze academic records | EDA notebook | Notebook | Pending |
| EDA-02 | Study academic relationships | Statistical analysis | Charts and findings | Pending |
| EDA-03 | Handle missing and duplicate records | Preprocessing pipeline | Tests and audit | Pending |
| EDA-04 | Statistical analysis | Pandas and NumPy | Notebook | Pending |
| EDA-05 | Visualizations and patterns | Matplotlib and Seaborn | Figures | Pending |
| ML-01 | Predict academic performance | Scikit-learn model | Evaluation report | Pending |
| ML-02 | Classify performance categories | Classification model | Metrics | Pending |
| ML-03 | Identify academic risk | Risk prediction | Test cases | Pending |
| ML-04 | Evaluate models | Appropriate metrics | Evaluation report | Pending |
| DL-01 | Educational recognition/classification | PyTorch model | Model artifact | Pending |
| DL-02 | Train and evaluate | Training pipeline | Training results | Pending |
| DL-03 | Integrate trained model | Inference service | Application test | Pending |
| GEN-01 | Generate study notes | LLM integration | Demonstration | Pending |
| GEN-02 | Generate MCQs | LLM integration | Demonstration | Pending |
| GEN-03 | Explain difficult concepts | LLM integration | Demonstration | Pending |
| GEN-04 | Summarize educational content | LLM integration | Demonstration | Pending |
| GEN-05 | Answer educational queries | LLM integration | Demonstration | Pending |
| DJ-01 | Student and teacher authentication | Django accounts | Registration, login, approval, role-access and identity tests | Verified |
| DJ-02 | Student and teacher dashboards | Django templates | Role-specific dashboard and enrollment tests | Implemented |
| DJ-03 | Student performance dashboard | Academic records and analytics | Performance calculations and dashboard tests | Implemented |
| DJ-06 | Database and navigation | Django ORM and UI | Enrollment, subject and account tests | Implemented |
| DJ-04 | Integrate AI capabilities | Django services | Integration tests | Pending |
| DJ-05 | Assessment and quiz management | Teacher assessment creation, student grading, feedback, and student result views | Automated assessment workflow tests | Implemented | 
| DJ-07 | Teacher assessment creation | Teachers create assessments for their own active subjects | Assessment creation and ownership tests | Implemented |
| DJ-08 | Student grading and feedback | Teachers record and update marks and feedback | Grade creation, update, and validation tests | Implemented |
| DJ-09 | Student assessment results | Students view their enrolled subjects' assessments and their own results | Student privacy and pending assessment tests | Implemented |
| DJ-10 | Teacher assessment management | Teachers manage assessments belonging to their own subjects | Assessment management tests | Implemented |
| DJ-11 | Grade submission | Grade submission requires an existing student enrollment | Grade submission tests | Implemented |
| DJ-12 | Student result queries | Student result queries are restricted to the authenticated student | Student result query tests | Implemented |
| DJ-13 | Marks validation | Marks cannot exceed the assessment's maximum marks | Marks validation tests | Implemented |
| DJ-14 | Database uniqueness constraints | Database uniqueness constraints prevent duplicate student-assessment records | Database uniqueness tests | Implemented |
| DJ-06 | Database and navigation | Django ORM and UI | Application test | Pending |
| AG-01 | Analyze academic performance | Agent tool | Execution trace | Pending |
| AG-02 | Identify weak subjects/topics | Weakness analysis tool | Execution trace | Pending |
| AG-03 | Generate learning roadmap | Planning tool | Generated roadmap | Pending |
| AG-04 | Recommend resources | Recommendation tool | Recommendation evidence | Pending |
| AG-05 | Create personalized study plan | Planning workflow | Persisted plan | Pending |
| AG-06 | Multiple tools/functions | Orchestrated workflow | Tool execution trace | Pending |
| SUB-01 | Complete source code | Git repository | Repository | Pending |
| SUB-02 | Jupyter notebook | Notebooks | Notebook files | Pending |
| SUB-03 | Trained ML/DL models | Model artifacts | Saved artifacts | Pending |
| SUB-04 | Functional Django app | Django application | Live demonstration | Pending |
| SUB-05 | GenAI and Agentic AI | AI services | Demonstration | Pending |
| SUB-06 | Documentation | docs/ | Markdown files | Pending |
| SUB-07 | Dataset and references | Data documentation | Sources and citations | Pending |
| SUB-08 | Final demonstration | Demo workflow | Presentation | Pending |

## Status Definitions

- Pending: Not implemented.
- In Progress: Currently being developed.
- Implemented: Code exists but is not fully verified.
- Verified: Tested successfully with recorded evidence.
- Blocked: Cannot progress due to a documented dependency.

Do not mark a requirement verified solely because a page, function, or placeholder exists.

## Evaluation Weights

| Component | Marks |
|---|---:|
| EDA and preprocessing | 10 |
| Machine Learning | 15 |
| Deep Learning | 15 |
| Generative AI | 15 |
| Django application | 20 |
| Agentic AI | 15 |
| Documentation and demonstration | 10 |
| **Total** | **100** |
