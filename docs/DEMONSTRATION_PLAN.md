# Final Demonstration Plan

## Objective

Demonstrate a coherent educational platform with meaningful integration of all six mandatory components.

## Proposed Demonstration Sequence


### 1. Application and Authentication

Current implementation:

- Open the Django application.
- Display the login page.
- Demonstrate valid student login.
- Demonstrate invalid credentials being rejected.
- Demonstrate remember-me session behavior.
- Demonstrate logout.
- Explain student, teacher and administrator roles.
- Demonstrate role-specific workspace access restrictions.
- Demonstrate authenticated user's name, initials and role in shared navigation.
- Demonstrate account-menu identity details.
- Demonstrate personalized student greeting.
- Demonstrate CSRF-protected POST logout.

Demonstration limitations:

- Student performance analytics use actual SmartEducation academic records.
- Teacher subject management, enrollment, assessment, grading and performance analytics are implemented.
- Administrator account approval is managed through Django Admin.

Do not present placeholder pages as completed functionality.


### 2. Academic Dashboard and Performance Analytics

Student experience:
- Show enrolled subjects and academic performance.
- Explain overall and subject-level weighted percentages.
- Review completed and pending assessments.
- Show recent graded results.

Teacher experience:
- Show active subjects and enrolled student counts.
- Review class and subject-level performance.
- Show assessment and grading coverage.
- Identify students without recorded results.

### 3. EDA

- Present the notebook.
- Explain data cleaning, statistical findings and visualizations.

### 4. Machine Learning

- Demonstrate regression and classification using the research dataset.
- Explain early and later prediction scenarios.
- Explain model evaluation metrics and classification limitations.
- Clarify that research classifiers are not yet integrated into individual Django student predictions.

### 5. Deep Learning

- Present the PyTorch feed-forward neural network notebook.
- Explain the early and later final-grade prediction scenarios.
- Show training and evaluation using MAE, RMSE and R-squared.
- Explain that the research model is not yet integrated into Django.

### 6. Generative AI

1. Log in using a student account.
2. Open the AI Learning Assistant from the student dashboard.
3. Select an actively enrolled subject.
4. Generate a topic explanation and demonstrate the difficulty options.
5. Generate a personalized seven-day study plan.
6. Generate practice MCQs with answers and explanations.
7. Explain how the study plan uses the student's own recent academic results and pending assessments.

Demonstration notes:

- The feature uses the Groq API and requires a valid server-side API key and internet access.
- Automated tests mock the external API; they do not replace a live API demonstration.
- Generated content is advisory and does not modify official grades or assessments.

### 7. Agentic AI

1. Log in using a student account with at least one active subject enrollment.
2. Open the AI Study Agent from the student dashboard.
3. Select an enrolled subject and enter a specific learning goal.
4. Submit the request.
5. Explain that the agent retrieves the student's own recent academic results, feedback and pending assessments.
6. Show the structured plan selected by the agent.
7. Show the actual execution of up to two registered tools, such as a study plan and practice questions.
8. Review the agent summary and generated results.

Demonstration notes:

- The agent uses Groq for planning and existing GenAI services for tool execution.
- Live execution requires a valid server-side API key and internet access.
- Automated tests mock the external API and do not replace a live demonstration.
- The agent is bounded to two allowlisted tool actions per request.
- Results are displayed but not persisted; grades and assessments are not modified.

### 8. Teacher Experience

- Show student monitoring.
- Review progress and academic insights.

### 9. Documentation and Source Code

- Show repository structure.
- Explain architecture.
- Present notebooks, model artifacts and project documentation.

## Demonstration Integrity

Use clearly labeled demonstration data where real student records are unavailable.

Never claim a model is trained, accurate or integrated without supporting evidence.

## Final Checklist

- [ ] All six components demonstrated.
- [ ] Student and teacher workflows functional.
- [ ] Agentic workflow uses multiple tools.
- [ ] No critical runtime errors.
- [ ] Dataset references available.
- [ ] Source code accessible.
- [ ] Documentation synchronized.
