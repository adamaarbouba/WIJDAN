# Notebooks Directory (notebook/)

This directory contains research, exploratory data analysis, and prototyping notebooks used during development.

---

## Files

- `ML.ipynb`: Comprehensive notebook covering the data analysis, feature engineering exploration, baseline benchmarking, and hyperparameter tuning phases.

---

## Notebook Structure & Workflow in `ML.ipynb`

1. **Environment Setup & Imports**
   - Imports core packages: `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `seaborn`.

2. **Data Loading & Inspection**
   - Loading `data/student_mental_health.csv`.
   - Inspecting schema, shapes, missing values, and duplicate rows.

3. **Exploratory Data Analysis (EDA)**
   - Univariate distributions of demographic, academic, and lifestyle variables.
   - Bivariate relationships with the target variable `Mental_Health_Risk` (`Low`, `Medium`, `High`).
   - Feature correlation analysis and visualization.

4. **Data Cleaning & Pipeline Prototyping**
   - Imputation strategies (median for numeric, mode for categorical).
   - Scaling (`StandardScaler`) and encoding (`OneHotEncoder`).
   - Combining transformations into a `ColumnTransformer`.

5. **Model Benchmarking (5-Fold Cross-Validation)**
   - Comparing three distinct algorithms on training data:
     - Logistic Regression
     - Random Forest
     - Support Vector Machine (SVC)
   - Evaluated across Accuracy, Precision (Macro), Recall (Macro), and F1-Score (Macro).

6. **Model Evaluation & Diagnostics**
   - Evaluation on held-out test data.
   - Confusion matrix analysis.
   - Multi-class ROC-AUC (One-vs-Rest) evaluation.

7. **Hyperparameter Tuning**
   - Systematic grid search (`GridSearchCV`) for Logistic Regression regularization parameters (`C`, solver, penalty).
   - Validation of generalization performance without overfitting.

---

## How to Run

### Option 1: JupyterLab in Docker
```bash
docker compose up -d --build jupyter
```
Access at **http://localhost:8888**.

### Option 2: Local Jupyter
```bash
source .venv/bin/activate
jupyter lab notebook/ML.ipynb
```
