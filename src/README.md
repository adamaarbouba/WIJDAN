# Source Modules (src/)

This directory houses the core modular Python code for the WIJDAN Machine Learning pipeline. Each stage is isolated into its own script to ensure separation of concerns, testability, and integration with Apache Airflow `PythonOperator` tasks.

---

## Module Overview

| Module | Primary Function | Input | Output Artifact |
|---|---|---|---|
| `prepare_data.py` | `prepare_data()` | `data/student_mental_health.csv` | `/tmp/pipeline_split.joblib` |
| `preprocess_data.py` | `preprocess_data()` | `/tmp/pipeline_split.joblib` | `/tmp/pipeline_prep.joblib` |
| `train_model.py` | `train_model()` | `/tmp/pipeline_prep.joblib` | `/tmp/pipeline_clf.joblib` |
| `evaluate_model.py` | `evaluate_model()` | `/tmp/pipeline_prep.joblib`, `/tmp/pipeline_clf.joblib` | `reports/evaluation_metrics.txt`, `models/mental_health_pipeline.joblib` |
| `__init__.py` | Package init | N/A | Exposes all 4 functions |

---

## Detailed Module Documentation

### 1. `prepare_data.py`
- **Function:** `prepare_data()`
- **Responsibilities:**
  - Reads raw data from `data/student_mental_health.csv` (or container path `/opt/airflow/data/student_mental_health.csv`).
  - Removes non-predictive identifier `Student_ID`.
  - Splits dataset into 80% train and 20% test using stratified sampling on `Mental_Health_Risk` (`random_state=42`).
  - Serializes `(train, test)` tuple to `/tmp/pipeline_split.joblib`.

### 2. `preprocess_data.py`
- **Function:** `preprocess_data()`
- **Responsibilities:**
  - Loads train and test DataFrames from `/tmp/pipeline_split.joblib`.
  - Automatically identifies numerical and categorical feature sets:
    - Numerical: `Age`, `Year_of_Study`, `Sleep_Hours`, `Study_Hours_Per_Week`, `GPA`, `Social_Media_Hours`, `Screen_Time_Hours`, `Financial_Stress`, `Family_Support`, `Attendance_Rate`.
    - Categorical: `Gender`, `Physical_Activity`, `Part_Time_Job`, `Diet_Quality`, `Previous_Mental_Health_History`.
  - Constructs a `ColumnTransformer` with `SimpleImputer` (median for numeric, most_frequent for categorical), `StandardScaler`, and `OneHotEncoder(handle_unknown='ignore')`.
  - Fits preprocessing pipeline strictly on training data (`X_train`) to prevent data leakage.
  - Transforms both `X_train` and `X_test`.
  - Serializes `(prep, X_train_processed, y_train, X_test_processed, y_test)` to `/tmp/pipeline_prep.joblib`.

### 3. `train_model.py`
- **Function:** `train_model()`
- **Responsibilities:**
  - Loads preprocessed training features and labels from `/tmp/pipeline_prep.joblib`.
  - Fits a `LogisticRegression(max_iter=1000, random_state=42)` classifier.
  - Serializes the fitted model to `/tmp/pipeline_clf.joblib`.

### 4. `evaluate_model.py`
- **Function:** `evaluate_model()`
- **Responsibilities:**
  - Loads preprocessor, test data, and fitted classifier.
  - Generates test set predictions.
  - Computes test accuracy and detailed classification report per class (`Low`, `Medium`, `High`).
  - Writes formatted report to `reports/evaluation_metrics.txt`.
  - Combines the preprocessor and model into a single scikit-learn `Pipeline([("preprocessor", prep), ("model", clf)])`.
  - Serializes the final standalone production artifact to `models/mental_health_pipeline.joblib`.

---

## Standalone Execution

Each module can be run directly from the project root:

```bash
python3 -c "import src; src.prepare_data()"
python3 -c "import src; src.preprocess_data()"
python3 -c "import src; src.train_model()"
python3 -c "import src; src.evaluate_model()"
```
