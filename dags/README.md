# DAGs Directory

This directory contains Apache Airflow Directed Acyclic Graphs (DAGs) responsible for automating and orchestrating the end-to-end Machine Learning pipeline.

---

## Files

- `student_mental_health_dag.py`: The primary DAG that orchestrates the data preparation, preprocessing, model training, and evaluation lifecycle.

---

## Workflow Overview

The DAG `student_mental_health_dag` executes four sequential tasks:

```
[preparation_donnees] >> [pretraitement] >> [entrainement] >> [evaluation_modele]
```

1. **`preparation_donnees`**
   - Calls `src.prepare_data.prepare_data()`
   - Loads the raw CSV (`data/student_mental_health.csv`).
   - Drops `Student_ID`.
   - Performs a stratified 80/20 train/test split.
   - Serializes split data to `/tmp/pipeline_split.joblib`.

2. **`pretraitement`**
   - Calls `src.preprocess_data.preprocess_data()`
   - Loads `/tmp/pipeline_split.joblib`.
   - Constructs a `ColumnTransformer`:
     - Numeric: `SimpleImputer(strategy='median')` followed by `StandardScaler()`.
     - Categorical: `SimpleImputer(strategy='most_frequent')` followed by `OneHotEncoder(handle_unknown='ignore')`.
   - Fits on the training set and transforms both train and test splits.
   - Serializes `(prep, X_train_proc, y_train, X_test_proc, y_test)` to `/tmp/pipeline_prep.joblib`.

3. **`entrainement`**
   - Calls `src.train_model.train_model()`
   - Loads `/tmp/pipeline_prep.joblib`.
   - Instantiates and trains `LogisticRegression(max_iter=1000, random_state=42)`.
   - Serializes the trained classifier to `/tmp/pipeline_clf.joblib`.

4. **`evaluation_modele`**
   - Calls `src.evaluate_model.evaluate_model()`
   - Loads `/tmp/pipeline_prep.joblib` and `/tmp/pipeline_clf.joblib`.
   - Evaluates predictions on the held-out test split.
   - Writes test accuracy and classification report to `reports/evaluation_metrics.txt`.
   - Packages the preprocessor and trained classifier into a unified `Pipeline([("preprocessor", prep), ("model", clf)])`.
   - Saves final artifact to `models/mental_health_pipeline.joblib`.

---

## Running and Triggering

### Via Airflow Webserver
- Navigate to `http://localhost:8080`.
- Unpause `student_mental_health_dag`.
- Click the **Trigger DAG** button.

### Via Airflow CLI (Docker)
```bash
docker compose exec airflow-webserver airflow dags trigger student_mental_health_dag
```

To inspect task logs:
```bash
docker compose exec airflow-webserver airflow tasks list student_mental_health_dag
```
