import nbformat as nbf
from pathlib import Path

notebooks = Path("research/notebooks")
notebooks.mkdir(parents=True, exist_ok=True)

nb = nbf.v4.new_notebook()
cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text))

def py(text):
    cells.append(nbf.v4.new_code_cell(text))


md("""# Exploratory Data Analysis
## Student Performance Dataset

**Project:** SmartEducation

In this notebook, I will explore student performance data to understand
how different factors may be related to students' grades.

I will use the Mathematics and Portuguese datasets from the UCI
Machine Learning Repository.

The final grade is represented by **G3**.
""")

md("## 1. Importing Libraries")

py("""import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")""")

md("## 2. Loading the Datasets")

py("""math_df = pd.read_csv(
    "research/data/raw/uci-student-performance/student-mat.csv",
    sep=";"
)

port_df = pd.read_csv(
    "research/data/raw/uci-student-performance/student-por.csv",
    sep=";"
)

print("Mathematics Dataset:")
print(math_df.shape)

print("\\nPortuguese Dataset:")
print(port_df.shape)""")

py("""math_df.head()""")

md("## 3. Understanding the Data")

py("""math_df.info()""")

py("""math_df.describe()""")

md("""The dataset contains information about students, their study habits,
family background and academic grades.

The columns G1, G2 and G3 represent grades from different periods.
G3 is the final grade.
""")

md("## 4. Checking Missing and Duplicate Values")

py("""print("Missing values:")
print(math_df.isnull().sum().sum())

print("\\nDuplicate rows:")
print(math_df.duplicated().sum())""")

md("""This helps us check whether the dataset has missing information
or repeated records. We will not remove any records without a reason.
""")

md("## 5. Student Information")

py("""print("Students by gender:")
print(math_df["sex"].value_counts())

print("\\nStudents by school:")
print(math_df["school"].value_counts())

print("\\nStudents by age:")
print(math_df["age"].value_counts().sort_index())""")

py("""math_df["sex"].value_counts().plot(
    kind="bar",
    title="Number of Students by Gender"
)

plt.xlabel("Gender")
plt.ylabel("Number of Students")
plt.show()""")

md("## 6. Study Habits")

py("""print("Study time:")
print(math_df["studytime"].value_counts().sort_index())

print("\\nPrevious failures:")
print(math_df["failures"].value_counts().sort_index())

print("\\nAbsences:")
print(math_df["absences"].describe())""")

py("""sns.countplot(data=math_df, x="studytime")
plt.title("Students by Weekly Study Time")
plt.xlabel("Study Time")
plt.ylabel("Number of Students")
plt.show()""")

md("## 7. Understanding Student Grades")

py("""print(math_df[["G1", "G2", "G3"]].describe())""")

py("""math_df[["G1", "G2", "G3"]].plot(
    kind="hist",
    bins=20,
    alpha=0.6,
    figsize=(9, 5)
)

plt.title("Distribution of Student Grades")
plt.xlabel("Grade")
plt.show()""")

md("## 8. Study Time and Final Grades")

py("""sns.boxplot(data=math_df, x="studytime", y="G3")
plt.title("Study Time vs Final Grade")
plt.xlabel("Weekly Study Time")
plt.ylabel("Final Grade (G3)")
plt.show()""")

md("""This graph helps us compare final grades across different
study-time groups. We should look at the results rather than assume
that study time alone determines academic performance.
""")

md("## 9. Previous Failures and Final Grades")

py("""sns.boxplot(data=math_df, x="failures", y="G3")
plt.title("Previous Failures vs Final Grade")
plt.xlabel("Number of Previous Failures")
plt.ylabel("Final Grade (G3)")
plt.show()""")

md("## 10. Absences and Final Grades")

py("""sns.scatterplot(data=math_df, x="absences", y="G3")
plt.title("Absences vs Final Grade")
plt.xlabel("Number of Absences")
plt.ylabel("Final Grade (G3)")
plt.show()""")

md("## 11. Correlation Between Grades")

py("""correlation = math_df[["G1", "G2", "G3"]].corr()

sns.heatmap(correlation, annot=True, cmap="coolwarm")
plt.title("Correlation Between Student Grades")
plt.show()""")

md("""G1 and G2 are earlier grades, while G3 is the final grade.
We can examine how strongly earlier grades are related to final grades.
A strong relationship does not necessarily mean one grade causes another.
""")

md("## 12. Mathematics and Portuguese Comparison")

py("""print("Mathematics average final grade:", math_df["G3"].mean())
print("Portuguese average final grade:", port_df["G3"].mean())""")

py("""grade_comparison = pd.DataFrame({
    "Mathematics": math_df["G3"].describe(),
    "Portuguese": port_df["G3"].describe()
})

grade_comparison""")

py("""plt.boxplot(
    [math_df["G3"], port_df["G3"]],
    tick_labels=["Mathematics", "Portuguese"]
)

plt.title("Final Grades in Both Subjects")
plt.ylabel("Final Grade")
plt.show()""")

md("""The two datasets represent different subjects. The original
documentation reports that some students appear in both datasets,
so they should not be treated as completely separate populations.
""")

md("## 13. Important Observation for Machine Learning")

md("""When predicting the final grade (G3), we need to consider when
the prediction is made.

- **Early prediction:** We cannot use G1 or G2 because those grades
  may not be available yet.
- **Later prediction:** We can use G1 and G2 if they have already
  been recorded.

We will keep these two situations separate during machine learning.
""")

py("""early_features = [
    col for col in math_df.columns
    if col not in ["G1", "G2", "G3"]
]

later_features = [
    col for col in math_df.columns
    if col != "G3"
]

print("Early prediction features:")
print(early_features)

print("\\nLater prediction features:")
print(later_features)""")

md("## 14. Conclusion")

md("""### My observations

After running this notebook, write a few observations based on the
actual results:

1. How many records and columns are present?
2. Are there missing or duplicate records?
3. What did you notice about student study time?
4. How are previous failures related to final grades?
5. What did you observe about G1, G2 and G3?
6. How do the average grades compare between both subjects?

### Limitations

- The dataset comes from two Portuguese schools.
- The dataset is relatively small.
- Relationships between variables do not prove cause and effect.
- Results may be different for students using SmartEducation.

### Next Step

The next stage will use this dataset for Machine Learning to explore
whether student academic performance can be predicted.
""")

nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3"
    }
}

output = notebooks / "01_exploratory_data_analysis.ipynb"
nbf.write(nb, output)

print(f"Created simplified notebook: {output}")
print(f"Total cells: {len(cells)}")
