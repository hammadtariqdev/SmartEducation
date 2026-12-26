# Data Flow

## 1. Academic Analytics and Machine Learning

Academic records
→ Validation
→ Data cleaning
→ Preprocessing
→ Exploratory Data Analysis
→ Feature engineering
→ ML model inference
→ Predicted academic performance
→ Student and teacher insights

The research notebooks currently evaluate early and later final-grade prediction using the UCI Student Performance dataset.

### Application Performance Analytics

SmartEducation academic records
→ Student and subject enrollment
→ Assessment and grading
→ AcademicRecord data
→ Performance analytics services
→ Student and teacher dashboards

- Student analytics calculate weighted overall and subject-level percentages.
- Student dashboards show completed and pending assessments and recent results.
- Teacher analytics summarize performance across their active subjects.
- Teacher dashboards show enrolled students, assessment counts, graded records and students without results.
- Application analytics use actual SmartEducation records, independently of the UCI research classifiers.

## 2. Deep Learning

Student academic information
→ Input validation
→ Feature preprocessing
→ PyTorch neural network
→ Grade prediction
→ Evaluation and interpretation

The current deep-learning experiment uses a feed-forward neural network to predict final student grades in early and later prediction scenarios.

The model has been evaluated in the research notebook but is not yet integrated into Django.

## 3. Generative AI

Student request
→ Authentication and student-role validation
→ Active enrolled subject authorization
→ Student-specific academic context (where required)
→ Prompt construction
→ Groq configured LLM
→ Response and error handling
→ Educational output
→ Student interface

Implemented tools:

- Topic explanations with selectable difficulty.
- Personalized seven-day study plans using the student's own recent results and pending assessments.
- Practice MCQs with answers and explanations.

The API key remains server-side in environment configuration. AI-generated content is not persisted as an official academic record and does not update grades or assessments.

## 4. Agentic Learning Workflow

Student submits a learning goal
-> Authenticate student and validate active subject enrollment
-> Retrieve the student's own recent results, feedback and pending assessments
-> Send the goal and academic context to Groq
-> Receive a structured action plan
-> Validate the plan, tool names and arguments against the allowlist
-> Execute up to two registered GenAI tools
-> Present the summary, selected actions and generated results

Available registered tools:

- `study_plan`: generates a personalized seven-day study plan.
- `practice_questions`: generates topic-based practice MCQs.
- `topic_explanation`: generates an explanation at the selected difficulty.

The agent is bounded to one request and at most two tool executions. It reuses existing GenAI services rather than executing arbitrary code or SQL. Results are displayed in the student interface and are not persisted as official academic records. The agent does not change grades or assessments.

## 5. Data Integrity

- Preserve original dataset provenance.
- Record preprocessing operations.
- Avoid data leakage between training and testing.
- Store model versions and evaluation metadata.
- Distinguish demonstration records from real records.
- Apply authorization before retrieving student data.
- Keep early and later prediction scenarios separate.
