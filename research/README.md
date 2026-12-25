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

## Exploratory Data Analysis

The Mathematics dataset was used for the main EDA.

- Records: 395
- Features: 33
- Missing values: 0
- Duplicate rows: 0
- Mathematics average final grade: 10.42
- Portuguese average final grade: 11.91

The analysis covered grade distributions, study time, previous failures, absences and relationships between student information and academic results.

## Machine Learning

Three models were compared: Dummy Regressor, Linear Regression and Random Forest.

Two prediction scenarios were tested:

- Early prediction: excludes G1 and G2.
- Later prediction: includes G1 and G2.

| Scenario | Model | MAE | RMSE | R2 |
|---|---|---:|---:|---:|
| Early | Dummy Regressor | 3.646 | 4.550 | -0.010 |
| Early | Linear Regression | 3.395 | 4.196 | 0.141 |
| Early | Random Forest | 3.002 | 3.769 | 0.307 |
| Later | Dummy Regressor | 3.646 | 4.550 | -0.010 |
| Later | Linear Regression | 1.647 | 2.378 | 0.724 |
| Later | Random Forest | 1.214 | 2.009 | 0.803 |

Random Forest performed best in both scenarios. Later prediction performed better because G1 and G2 are strongly related to G3.

## Deep Learning

A feed-forward neural network was implemented using PyTorch.

| Scenario | MAE | RMSE | R2 |
|---|---:|---:|---:|
| Early prediction | 3.263 | 4.037 | 0.205 |
| Later prediction | 1.709 | 2.407 | 0.717 |

The neural network completed both prediction tasks. Random Forest performed better on this small tabular dataset.

## Prediction Notes

- G1 represents the first period grade.
- G2 represents the second period grade.
- G3 represents the final grade.
- Early prediction excludes G1 and G2 to avoid using information that would not yet be available.
- Later prediction includes those grades because they are available at that stage.
- A grade below 10 is an exploratory threshold, not a universal institutional grading policy.

## Environment

All research and Django dependencies use the same project-level .venv.

Activate the environment from the project root using:

    .\.venv\Scripts\Activate.ps1

Install research dependencies using:

    python -m pip install -r research\requirements.txt

Launch Jupyter using:

    jupyter lab

Select the SmartEducation kernel for the notebooks.

## Limitations and Remaining Work

- Results currently use a single train/test split.
- Cross-validation and testing on additional data are still needed.
- Trained model artifacts and Django inference integration are not yet complete.
- Classification and academic risk identification remain future work.
- Generative AI and Agentic AI features remain future work.

The notebooks are experimental research, not a validated system for making high-stakes academic decisions.
