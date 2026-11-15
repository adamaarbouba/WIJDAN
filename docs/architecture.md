# System Architecture

This document describes the architectural design, data pipelines, orchestration workflow, and serving infrastructure for the WIJDAN student mental health risk prediction system.

---

## 1. System Overview

WIJDAN is designed as a modular, containerized machine learning platform. It decouples the data preparation and model training lifecycle (orchestrated by Apache Airflow) from real-time interactive inference (served via Streamlit).

```
┌────────────────────────────────────────────────────────┐
│                   Data Ingestion                       │
│           (data/student_mental_health.csv)             │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│            Airflow Pipeline Orchestration              │
│                                                        │
│  [preparation_donnees]  --> Stratified 80/20 split     │
│           │                                            │
│           ▼                                            │
│  [pretraitement]        --> ColumnTransformer (Fit/Tx) │
│           │                                            │
│           ▼                                            │
│  [entrainement]         --> LogisticRegression Fit     │
│           │                                            │
│           ▼                                            │
│  [evaluation_modele]    --> Metrics & Pipeline Export  │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│                Serialized ML Artifact                  │
│        (models/mental_health_pipeline.joblib)          │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│               Interactive User Interface               │
│                   (Streamlit App)                      │
│                                                        │
│   - Student Risk Assessment & Probability Table        │
│   - Model Metrics (Confusion Matrix & Report)          │
└────────────────────────────────────────────────────────┘
```

---

## 2. Airflow Orchestration & Pipeline Stages

The orchestration pipeline is defined in `dags/student_mental_health_dag.py` and implemented across four independent Python modules in `src/`.

### Stage 1: Data Preparation (`src/prepare_data.py`)
- **Task ID:** `preparation_donnees`
- **Inputs:** `data/student_mental_health.csv`
- **Actions:**
  - Validates source data availability using dual-path logic (supports both local filesystem and `/opt/airflow/` inside Docker).
  - Drops non-informative identifier (`Student_ID`).
  - Performs an 80/20 train/test split with stratified sampling on `Mental_Health_Risk` to ensure identical class distributions in both subsets.
- **Output:** `/tmp/pipeline_split.joblib` containing `(train_df, test_df)`.

### Stage 2: Feature Preprocessing (`src/preprocess_data.py`)
- **Task ID:** `pretraitement`
- **Inputs:** `/tmp/pipeline_split.joblib`
- **Actions:**
  - Segregates numeric features from categorical features.
  - Assembles a `ColumnTransformer`:
    - **Numeric Pipeline:** `SimpleImputer(strategy='median')` followed by `StandardScaler()`.
    - **Categorical Pipeline:** `SimpleImputer(strategy='most_frequent')` followed by `OneHotEncoder(handle_unknown='ignore')`.
  - Fits preprocessing exclusively on the training split to guarantee zero data leakage.
  - Transforms both training and test feature matrices.
- **Output:** `/tmp/pipeline_prep.joblib` containing `(prep, X_train_processed, y_train, X_test_processed, y_test)`.

### Stage 3: Model Training (`src/train_model.py`)
- **Task ID:** `entrainement`
- **Inputs:** `/tmp/pipeline_prep.joblib`
- **Actions:**
  - Trains a multi-class `LogisticRegression(max_iter=1000, random_state=42)` classifier on the preprocessed training set.
- **Output:** `/tmp/pipeline_clf.joblib` containing the fitted classifier.

### Stage 4: Model Evaluation & Artifact Export (`src/evaluate_model.py`)
- **Task ID:** `evaluation_modele`
- **Inputs:** `/tmp/pipeline_prep.joblib` and `/tmp/pipeline_clf.joblib`
- **Actions:**
  - Evaluates test predictions against true labels.
  - Generates accuracy and classification report (Precision, Recall, F1-Score) and writes to `reports/evaluation_metrics.txt`.
  - Packages the preprocessor and trained classifier into a single, unified Scikit-learn `Pipeline([("preprocessor", prep), ("model", clf)])`.
  - Exports the pipeline to `models/mental_health_pipeline.joblib`.

---

## 3. Inference Architecture (Streamlit)

The web dashboard (`app.py`) loads the exported pipeline directly:

```
[User Form Inputs] 
       │ (Pandas DataFrame)
       ▼
[Pipeline: ColumnTransformer]
       │ (Standardized & Encoded Features)
       ▼
[Pipeline: LogisticRegression]
       │
       ├─► .predict()       ──► Predicted Class ("High", "Medium", "Low")
       └─► .predict_proba() ──► Probability Breakdown Table
```

### Key Design Highlights:
- **Encapsulated Preprocessing:** The application does not manually scale numbers or encode categories. The pipeline handles all transformations internally.
- **Resilience:** Unseen or edge-case categorical values are handled gracefully without exceptions (`handle_unknown='ignore'`).
- **Explainability:** Predictions are not presented as opaque labels; a structured probability table informs the user of class confidence scores.

---

## 4. Container & Infrastructure Topology

The Docker Compose configuration (`docker-compose.yaml`) manages three core service groups:

1. **Airflow Cluster:**
   - `airflow-webserver`: Serves the Web UI on port 8080.
   - `airflow-scheduler`: Coordinates DAG runs, task heartbeats, and worker processes.
   - `airflow-init`: Runs migrations and sets up initial metadata tables.
2. **Database:**
   - `postgres`: PostgreSQL 13 instance storing Airflow execution state, task logs, and user metadata.
3. **Exploration Environment:**
   - `jupyter`: JupyterLab instance on port 8888 mounted to `./notebook` and `./data` for interactive EDA and modeling without touching production containers.
