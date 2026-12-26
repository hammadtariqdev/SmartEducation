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

Student or teacher request
→ Authentication and authorization
→ Context preparation
→ Prompt construction
→ LLM provider
→ Response validation
→ Educational output
→ UI presentation

## 4. Agentic Learning Workflow

Student academic data
→ Analyze performance
→ Identify weak subjects/topics
→ Select appropriate learning resources
→ Generate a personalized plan
→ Persist workflow results
→ Present recommendations
→ Track progress

The agent must use multiple explicit tools/functions. A single chatbot response is not sufficient.

## 5. Data Integrity

- Preserve original dataset provenance.
- Record preprocessing operations.
- Avoid data leakage between training and testing.
- Store model versions and evaluation metadata.
- Distinguish demonstration records from real records.
- Apply authorization before retrieving student data.
- Keep early and later prediction scenarios separate.
