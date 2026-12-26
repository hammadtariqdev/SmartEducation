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

- Demonstrate the selected educational recognition/classification task.
- Explain training and evaluation.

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

Demonstrate the complete workflow:

1. Analyze academic performance.
2. Identify weak subjects or topics.
3. Invoke learning-plan generation.
4. Recommend suitable resources.
5. Save and display the resulting plan.

Show the actual tool execution sequence.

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
