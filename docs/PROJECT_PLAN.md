# SmartEducation Project Plan

## Project Goal

Build a Django-based educational platform with student and teacher workflows, academic assessments, data science research, machine learning, deep learning, Generative AI and Agentic AI.

## Milestones

| Milestone | Work | Status |
|---|---|---|
| M0 | Project foundation and environment | Complete |
| M1 | Accounts, roles and authentication | Complete |
| M2 | Academic subjects, enrollment, assessments, grading and performance analytics | Complete |
| M3 | Student performance exploratory data analysis | Complete |
| M4 | Machine learning grade prediction | In Progress |
| M5 | Deep learning grade prediction | In Progress |
| M6 | Generative AI educational features | Complete |
| M7 | Agentic AI personalized learning workflow | Complete |
| M8 | Model integration, final testing and demonstration | Pending |

## M2: Performance Analytics

Completed:

- Centralized student performance calculations in `academics/services.py`.
- Added weighted overall and subject-level student percentages.
- Added completed and pending assessment counts.
- Added recent graded results to student dashboard data.
- Added teacher class performance and subject-level analytics.
- Added graded record and students-without-results metrics.
- Integrated analytics into student and teacher dashboards.
- Added six performance service tests covering calculations, data isolation and empty states.
- Verified all 86 application tests, Django checks and Ruff checks.

## M3: Exploratory Data Analysis

Completed:

- Selected and documented the UCI Student Performance dataset.
- Retained the Mathematics and Portuguese source CSV files.
- Inspected dataset structure, missing values and duplicate records.
- Analyzed student information, study habits and academic grades.
- Compared Mathematics and Portuguese grade averages.
- Documented the findings in the EDA notebook.

## M4: Machine Learning

Completed:

- Prepared early and later prediction scenarios.
- Compared Dummy Regressor, Linear Regression and Random Forest.
- Evaluated models using MAE, RMSE and R².
- Identified Random Forest as the best-performing tested model.

Completed:

- Implemented classification experiments using Dummy Classifier, Logistic Regression and Random Forest.
- Compared early and later academic risk classification scenarios.
- Evaluated classification using accuracy, precision, recall and F1-score.
- Saved early and later Random Forest classification pipelines.
- Saved model metadata and verified the exported artifacts.

Remaining:

- Perform cross-validation.
- Design a valid feature mapping between research data and application data.
- Implement suitable prediction inference in Django after validating the data requirements.

## M5: Deep Learning

Completed:

- Implemented a feed-forward neural network using PyTorch.
- Trained the model for early and later prediction.
- Evaluated its performance using MAE, RMSE and R².
- Compared the results with machine learning performance.

Remaining:

- Improve and validate the model.
- Save the trained model.
- Implement inference.
- Integrate the model into Django.

## M6: Generative AI

Completed:

- Integrated Groq API through `academics/ai_services.py`.
- Added topic explanations with beginner, intermediate and advanced difficulty levels.
- Generated personalized seven-day study plans using the student's own academic context.
- Generated practice MCQs with answers and explanations.
- Restricted AI learning tools to authenticated students enrolled in active subjects.
- Added service and view tests for AI functionality.

Limitations:

- AI-generated content is advisory.
- Generated content is not saved as an official academic record.
- AI tools do not modify grades or assessments.

## M7: Agentic AI

Implemented:

- Added a bounded Agentic AI workflow in `academics/agent_services.py`.
- Retrieves only the authenticated student's recent results, feedback and pending assessments.
- Uses Groq to create a structured action plan based on the student's learning goal and academic context.
- Validates the generated plan before execution.
- Restricts the agent to a maximum of two actions from an explicit allowlist:
  - Generate a personalized study plan.
  - Generate practice questions.
  - Explain a selected topic.
- Reuses the existing GenAI services to execute the selected actions.
- Added a student-only interface at `academics/agent-learning/`.
- Restricts access to active subjects in which the student is enrolled.
- Displays the agent's summary, selected actions and generated results.

Limitations and safeguards:

- The agent handles one bounded request; it is not an unrestricted autonomous loop.
- It cannot execute arbitrary Python, SQL or unregistered tools.
- It does not modify grades, assessments or official academic records.
- The workflow does not persist generated plans or agent results.
- Live execution requires a valid Groq API key and internet access.

Verification:

- 12 agent service tests passed.
- 7 agent view tests passed.
- The combined academics and accounts test suite passed all 125 tests.
- Ruff and Django system checks passed.

## M8: Final Integration

Planned:

- Connect trained models to the Django application.
- Complete AI feature integration.
- Verify role-based access and academic workflows.
- Test the complete student and teacher journeys.
- Prepare the final project demonstration.

## Progress Record

Last updated: 26 December 2026.

The EDA, regression, classification and deep learning research notebooks have been executed. Early and later classification model artifacts have been saved. Student and teacher performance analytics are integrated into Django and verified by the application test suite.

GenAI learning tools and the bounded Agentic AI workflow are implemented and covered by automated tests. Research model inference, final end-to-end integration and the live demonstration remain outstanding.
