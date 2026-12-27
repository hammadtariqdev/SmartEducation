# SmartEducation Research

## Dataset

Source: UCI Student Performance Dataset
URL: https://archive.ics.uci.edu/dataset/320/student+performance
License: CC BY 4.0

The dataset contains two separate CSV files:

- student-mat.csv: Mathematics (395 records).
- student-por.csv: Portuguese (649 records).

Both contain 33 columns. The UCI documentation reports 382 students appear in both datasets. The current experiments keep the files separate.

Original data and documentation are retained in data/raw/uci-student-performance/.

## Notebooks

| Notebook | Purpose | Status |
|---|---|---|
| 01_exploratory_data_analysis.ipynb | Explore student information, study habits and grades | Completed |
| 02_machine_learning.ipynb | Predict final grades using regression | Completed |
| 03_deep_learning.ipynb | Predict final grades using PyTorch | Completed |
| 04_ml_classification.ipynb | Classify exploratory academic risk in early and later scenarios | Completed |

## Exploratory Data Analysis

The Mathematics dataset was used for the main EDA.

- Records: 395
- Features: 33
- Missing values: 0
- Duplicate rows: 0
- Mathematics average final grade: 10.42
- Portuguese average final grade: 11.91

The notebook covers distributions, statistical summaries, duplicate/missing-value checks, self-reported study-time categories, absences, previous failures, and associations with Mathematics grades.

**Dataset limitation against the exam brief:** `studytime` is a coarse self-reported category, not measured study-hour totals. `absences` is a count, not an attendance percentage. This UCI data has no assignment-score field. `G1`, `G2`, and `G3` are period/final Mathematics grades and are not assignment scores. The current EDA therefore cannot establish the requested study-hours/attendance/assignment-score relationships; it analyzes available proxies without relabeling them.

## Machine Learning

The notebook compares Dummy Regressor, Linear Regression and Random Forest for early and later grade prediction. An 80/20 holdout is reserved for final evaluation; five-fold CV is performed only on the training partition. The best Random Forest pipelines and the exact ordered feature columns/metrics are saved in `models/`.

Two prediction scenarios were tested:

- Early prediction: excludes G1 and G2.
- Later prediction: includes G1 and G2.

The ordered source columns are `school`, `sex`, `age`, `address`, `famsize`, `Pstatus`, `Medu`, `Fedu`, `Mjob`, `Fjob`, `reason`, `guardian`, `traveltime`, `studytime`, `failures`, `schoolsup`, `famsup`, `paid`, `activities`, `nursery`, `higher`, `internet`, `romantic`, `famrel`, `freetime`, `goout`, `Dalc`, `Walc`, `health`, `absences`, `G1`, `G2`, `G3`. The early feature list is the first 30 columns (13 numeric/ordinal and 17 categorical), excluding `G1`, `G2` and target `G3`; the later list is the first 32 (15 numeric/ordinal and 17 categorical), excluding target `G3`. `metadata.json` and each classification/regression artifact preserve the exact ordered input columns. These are UCI profile variables, not fields collected by the Django application.

| Scenario | Model | CV MAE | CV RMSE | CV R² | Holdout MAE | Holdout RMSE | Holdout R² |
|---|---|---:|---:|---:|---:|---:|---:|
| Early | Dummy Regressor | 3.403 | 4.563 | -0.035 | 3.646 | 4.550 | -0.010 |
| Early | Linear Regression | 3.523 | 4.607 | -0.092 | 3.395 | 4.196 | 0.141 |
| Early | Random Forest | 2.963 | 3.963 | 0.199 | 3.002 | 3.769 | 0.307 |
| Later | Dummy Regressor | 3.403 | 4.563 | -0.035 | 3.646 | 4.550 | -0.010 |
| Later | Linear Regression | 1.393 | 1.987 | 0.804 | 1.647 | 2.378 | 0.724 |
| Later | Random Forest | 0.954 | 1.504 | 0.889 | 1.214 | 2.009 | 0.803 |

Random Forest had the lowest training-only CV MAE in both scenarios. The early model has modest holdout performance (R² 0.307); later prediction is stronger because G1/G2 are closely related to G3. All results are from one fixed split plus CV on its training partition, not external validation.

### Risk Classification

`04_ml_classification.ipynb` compares Dummy Classifier, Logistic Regression and Random Forest. `at_risk` is the exploratory binary label `G3 < 10`; it is not an official student-risk policy. Preprocessing is inside each pipeline, with an 80/20 stratified holdout and five-fold `StratifiedKFold` performed only on the training partition. The saved early/later Random Forest artifacts include their ordered columns, threshold, CV and holdout metrics in `models/metadata.json`.

Numeric inputs use median imputation and standard scaling; categorical inputs use most-frequent imputation and one-hot encoding with unknown values ignored. The following CV scores are means across five stratified folds of the training portion; the holdout scores remain the final split metrics shown below.

| Scenario | Model | CV Accuracy | CV Precision | CV Recall | CV F1 |
|---|---|---:|---:|---:|---:|
| Early | Dummy Classifier | 0.671 | 0.000 | 0.000 | 0.000 |
| Early | Logistic Regression | 0.674 | 0.548 | 0.338 | 0.401 |
| Early | Random Forest | 0.693 | 0.684 | 0.271 | 0.362 |
| Later | Dummy Classifier | 0.671 | 0.000 | 0.000 | 0.000 |
| Later | Logistic Regression | 0.905 | 0.847 | 0.866 | 0.854 |
| Later | Random Forest | 0.908 | 0.840 | 0.895 | 0.865 |

| Scenario | Model | Holdout Accuracy | At-risk Precision | At-risk Recall | At-risk F1 |
|---|---|---:|---:|---:|---:|
| Early | Dummy Classifier | 0.671 | 0.000 | 0.000 | 0.000 |
| Early | Logistic Regression | 0.696 | 0.571 | 0.308 | 0.400 |
| Early | Random Forest | 0.722 | 0.667 | 0.308 | 0.421 |
| Later | Dummy Classifier | 0.671 | 0.000 | 0.000 | 0.000 |
| Later | Logistic Regression | 0.937 | 0.957 | 0.846 | 0.898 |
| Later | Random Forest | 0.911 | 0.852 | 0.885 | 0.868 |

Later Logistic Regression has the stronger holdout F1; later Random Forest has higher at-risk recall. Early Random Forest recall is only 0.308, so it misses most at-risk cases in that holdout and is not suitable for intervention decisions.

The risk notebook uses the exploratory binary threshold. The separate G1/G2 page includes three exploratory grade bands (0–9, 10–14, 15–20) so the app demo can show a multi-class output; these bands are not institutionally validated. Cross-validation and holdout use macro-averaged classification metrics for that three-band model:

| Model | CV Accuracy | CV Macro Precision | CV Macro Recall | CV Macro F1 | Holdout Accuracy | Holdout Macro Precision | Holdout Macro Recall | Holdout Macro F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Majority Dummy | 0.487 | 0.162 | 0.333 | 0.218 | 0.481 | 0.160 | 0.333 | 0.217 |
| Random Forest | 0.886 | 0.894 | 0.899 | 0.893 | 0.899 | 0.902 | 0.918 | 0.909 |

## Deep Learning

The full-feature PyTorch notebook uses a feed-forward `56/58 → 64 → 32 → 1` network for early/later G3 regression after numeric scaling and one-hot encoding (56 early and 58 later transformed features). It uses MSE loss, Adam (`0.001`), 200 epochs, and a single 80/20 holdout (`random_state=42`). The notebook does not export that full-feature network's fitted weights/preprocessor; the separately trained two-input model below is the one saved and integrated into Django.

| Scenario | MAE | RMSE | R2 |
|---|---:|---:|---:|
| Early prediction | 3.263 | 4.037 | 0.205 |
| Later prediction | 1.709 | 2.407 | 0.717 |

A separate, reproducible G1/G2-only model used for the web research demo is trained by `research/train_prediction_models.py` and exported at the end of the DL notebook. It uses a training-only five-fold CV, an untouched 20% holdout, and a same-feature DummyRegressor baseline:

| Model | CV MAE | CV RMSE | CV R² | Holdout MAE | Holdout RMSE | Holdout R² |
|---|---:|---:|---:|---:|---:|---:|
| Dummy Regressor | 3.403 | 4.563 | -0.035 | 3.646 | 4.550 | -0.010 |
| Random Forest | 1.261 | 2.090 | 0.777 | 1.360 | 2.169 | 0.771 |
| PyTorch network | 1.824 | 2.331 | 0.729 | 1.964 | 2.607 | 0.669 |

The G1/G2 network uses `2 → 64 → 32 → 1`, ReLU activations, MSE loss, Adam (`0.001`), 200 epochs, and a `StandardScaler` fitted on the training features (then refitted on all research rows for the final exported model). Its state dict and scaler are saved separately. The Random Forest performs better on this tabular task; the neural network is retained to meet the DL experiment and integration requirement, not because it outperforms the baseline.

## Prediction Notes

- G1 represents the first period grade.
- G2 represents the second period grade.
- G3 represents the final grade.
- Early prediction excludes G1 and G2 to avoid using information that would not yet be available.
- Later prediction includes those grades because they are available at that stage.
- A grade below 10 is an exploratory threshold, not a universal institutional grading policy.
- The exported G1/G2 research models accept only manually entered integer UCI-format Mathematics period grades in the 0–20 range; they do not consume SmartEducation marks or predict a logged-in student's outcome.
- Artifact smoke verification uses a real UCI row to confirm deserialization and output shape only. That row is part of the training dataset and is not independent evaluation evidence.

## Artifacts and Django Integration

- `early_random_forest.joblib`, `later_random_forest.joblib`, and `metadata.json`: risk classification pipelines, ordered features, threshold, CV and holdout metrics.
- `early_regression_pipeline.joblib`, `later_regression_pipeline.joblib`, and `regression_metadata.json`: regression pipelines, ordered features and evaluation metrics.
- `grade_g1_g2_random_forest.joblib`, `grade_g1_g2_category_classifier.joblib`, `grade_g1_g2_dl_state.pt`, `grade_g1_g2_dl_scaler.joblib`, and `grade_g1_g2_metadata.json`: G1/G2 research-demo regression, three-band classification, DL weights, preprocessing, CV and holdout metrics.
- `academics.prediction_services.predict_final_grade()` loads the G1/G2 Random Forest, category classifier, and PyTorch model; `academics:research_prediction` exposes a clearly labelled page to students and approved teachers. Inputs are validated to 0–20 and results are not saved to academic records.
- The ML classifier and full-feature research pipelines are not integrated as live predictions because their UCI inputs are unavailable in the application schema. No UCI output is represented as an application student's forecast.
- Run `python -m research.verify_model_artifacts` from the project root to reload classification, regression, Random Forest and PyTorch artifacts and make a smoke prediction. It does not evaluate model quality.

## Environment

All research and Django dependencies use the same project-level .venv.

Activate the environment from the project root using:

    .\.venv\Scripts\Activate.ps1

Install research dependencies using:

    python -m pip install -r research\requirements.txt

Launch Jupyter using:

    jupyter lab

Select the SmartEducation kernel for the notebooks. The notebooks search upward from the current directory for the project data, so they can be run from the project root or their notebook folder.

## Limitations and Remaining Work

- All four notebooks were executed in order in the project environment without error cells. Regression/classification CV uses training partitions only; the fixed holdouts are not repeated external validation.
- The EDA notebook retains one empty no-op code cell at its end; it is not executable content.
- Test data and application-domain validation outside the small UCI cohort are still absent.
- The research route only accepts manually entered integer G1/G2 values in the 0–20 range and does not use SmartEducation academic records.
- The UCI dataset cannot establish measured study hours, attendance percentage, or assignment-score relationships.
- Binary risk uses an exploratory threshold; early recall is weak, categories are not institutionally defined, and these models must not guide student interventions.
- Student GenAI/Agentic AI and teacher-only assessment-draft GenAI are separate application features; they are not research-model integrations and are not demonstrated by these notebooks.

The notebooks are experimental research, not a validated system for making high-stakes academic decisions.
