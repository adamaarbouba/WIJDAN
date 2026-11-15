# Project Tree Reference (1-to-1 Replica)

This document provides a comprehensive, one-to-one replica and breakdown of the entire WIJDAN project file hierarchy, detailing the responsibility, inputs, outputs, and dependencies for every file and folder.

---

## High-Level Repository Tree

```
WIJDAN/
├── .env.example
├── .gitignore
├── Dockerfile
├── LICENSE
├── README.md
├── app.py
├── bootstrap.md
├── docker-compose.yaml
├── info.md
├── requirements.txt
├── dags/
│   ├── README.md
│   └── student_mental_health_dag.py
├── data/
│   ├── README.md
│   └── student_mental_health.csv
├── docs/
│   ├── README.md
│   ├── architecture.md
│   └── project_tree.md
├── models/
│   ├── .gitkeep
│   ├── README.md
│   └── mental_health_pipeline.joblib
├── notebook/
│   ├── README.md
│   └── ML.ipynb
├── reports/
│   ├── README.md
│   └── evaluation_metrics.txt
└── src/
    ├── README.md
    ├── __init__.py
    ├── evaluate_model.py
    ├── prepare_data.py
    ├── preprocess_data.py
    └── train_model.py
```

---

## Detailed Directory and File Breakdown

### Root Directory

#### `README.md`
- **Role:** Primary entry point for the GitHub repository.
- **Contents:** Project summary, problem statement, key metrics, architecture diagram, quickstart guide, and pedagogical disclaimer.
- **Audience:** Developers, evaluators, and stakeholders reviewing the repository.

#### `bootstrap.md`
- **Role:** Operational runbook for environment setup and service execution.
- **Contents:** Exact commands to configure environment variables, launch Docker services (Airflow, Postgres, Jupyter), and start the local Streamlit application.

#### `info.md`
- **Role:** Quick-reference sheet.
- **Contents:** Technology stack summary, official external documentation links, and Kaggle dataset citations.

#### `app.py`
- **Role:** Interactive Streamlit web application.
- **Structure:** Modular design with four core functions:
  - `get_student_inputs()`: Collects academic, lifestyle, and psychosocial parameters via sidebar and form controls.
  - `show_prediction()`: Feeds input values into the serialized pipeline and presents the predicted risk category alongside an exact probability table (`High`, `Medium`, `Low`).
  - `show_performance()`: Displays the test set Confusion Matrix and Classification Report in Tab 2.
  - `main()`: App entry point and tab navigation layout.
- **Dependencies:** `streamlit`, `joblib`, `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `seaborn`.

#### `docker-compose.yaml`
- **Role:** Multi-container orchestration definition.
- **Services Defined:**
  - `postgres`: PostgreSQL database storing Airflow metadata.
  - `airflow-init`: One-off database migration and initial admin user creation.
  - `airflow-webserver`: Airflow UI exposed on port 8080.
  - `airflow-scheduler`: Task scheduler monitoring DAG schedules and triggers.
  - `jupyter`: Standalone data science environment exposed on port 8888.

#### `Dockerfile`
- **Role:** Custom container build recipe extending `apache/airflow:2.9.2`.
- **Purpose:** Pre-installs ML libraries (`scikit-learn`, `pandas`, `seaborn`, `joblib`) into the Airflow container runtime.

#### `requirements.txt`
- **Role:** Python package dependencies for local virtual environments.
- **Key Packages:** `pandas`, `numpy`, `scikit-learn`, `joblib`, `matplotlib`, `seaborn`, `streamlit`.

#### `.env.example`
- **Role:** Template for environment variables.
- **Variables:** `AIRFLOW_UID`, database connection credentials, Airflow secret keys.

#### `.gitignore`
- **Role:** Git exclusions.
- **Excluded Items:** Python virtual environments (`.venv`), bytecode cache (`__pycache__`), local logs, temporary files, and binary model artifacts (`models/*.joblib`).

---

### `dags/` (Airflow Orchestration)

#### `dags/README.md`
- **Role:** Documentation for Airflow DAGs, task schedules, and execution modes.

#### `dags/student_mental_health_dag.py`
- **Role:** Airflow DAG defining the automated machine learning pipeline.
- **Schedule:** `@daily` (or manual trigger).
- **Tasks:**
  1. `preparation_donnees`: Calls `src.prepare_data.prepare_data()`.
  2. `pretraitement`: Calls `src.preprocess_data.preprocess_data()`.
  3. `entrainement`: Calls `src.train_model.train_model()`.
  4. `evaluation_modele`: Calls `src.evaluate_model.evaluate_model()`.
- **Dependency Flow:** `preparation_donnees >> pretraitement >> entrainement >> evaluation_modele`.

---

### `data/` (Dataset Management)

#### `data/README.md`
- **Role:** Comprehensive data dictionary, feature descriptions, data quality observations, and missing value analysis.

#### `data/student_mental_health.csv`
- **Role:** Primary dataset downloaded from Kaggle (2,000 records × 17 columns).
- **Target:** `Mental_Health_Risk` (`Low`, `Medium`, `High`).

---

### `src/` (Source Code Modules)

#### `src/README.md`
- **Role:** Technical module reference explaining the data contracts, input/output artifacts, and standalone execution commands.

#### `src/__init__.py`
- **Role:** Package initializer re-exporting `prepare_data`, `preprocess_data`, `train_model`, and `evaluate_model`.

#### `src/prepare_data.py`
- **Role:** Ingests raw data, drops identifiers, and executes stratified 80/20 train/test splitting.
- **Output:** `/tmp/pipeline_split.joblib`.

#### `src/preprocess_data.py`
- **Role:** Assembles `ColumnTransformer` with median/mode imputation, scaling, and one-hot encoding; fits on train data and transforms both splits.
- **Output:** `/tmp/pipeline_prep.joblib`.

#### `src/train_model.py`
- **Role:** Trains Logistic Regression classifier on preprocessed training data.
- **Output:** `/tmp/pipeline_clf.joblib`.

#### `src/evaluate_model.py`
- **Role:** Evaluates test predictions, outputs metrics report to `reports/`, bundles preprocessor and classifier into unified Pipeline, and exports to `models/`.
- **Outputs:** `reports/evaluation_metrics.txt`, `models/mental_health_pipeline.joblib`.

---

### `notebook/` (Research & EDA)

#### `notebook/README.md`
- **Role:** Guide to the experimental notebooks and instructions for launching JupyterLab.

#### `notebook/ML.ipynb`
- **Role:** Complete research notebook containing exploratory analysis, statistical distributions, correlation heatmaps, baseline comparisons (LogReg, Random Forest, SVM), 5-fold cross-validation, and GridSearchCV tuning.

---

### `models/` (Model Artifacts)

#### `models/README.md`
- **Role:** Documentation on loading, inspecting, and querying the exported inference pipeline.

#### `models/.gitkeep`
- **Role:** Preserves directory presence in source control.

#### `models/mental_health_pipeline.joblib`
- **Role:** Serialized scikit-learn `Pipeline` encapsulating both feature preprocessing and trained Logistic Regression classifier for direct deployment.

---

### `reports/` (Evaluation Metrics)

#### `reports/README.md`
- **Role:** Performance overview and metrics dictionary.

#### `reports/evaluation_metrics.txt`
- **Role:** Generated text evaluation report logging accuracy and per-class precision, recall, and F1-score.

---

### `docs/` (Comprehensive Documentation)

#### `docs/README.md`
- **Role:** Documentation index and navigation map.

#### `docs/architecture.md`
- **Role:** Architectural analysis covering end-to-end data lifecycle, Airflow orchestration, and Streamlit inference flow.

#### `docs/project_tree.md`
- **Role:** This document; complete 1-to-1 project structure breakdown.
