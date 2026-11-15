# WIJDAN — Student Mental Health Risk Prediction

WIJDAN is an end-to-end Machine Learning project designed to analyze student lifestyle, academic, and psychosocial factors to predict mental health risk levels (`Low`, `Medium`, `High`).

The project covers the entire ML lifecycle: data audit and exploratory analysis, robust preprocessing pipelines, model selection and hyperparameter tuning, automated orchestration with Apache Airflow, and an interactive prediction dashboard built with Streamlit.

---

## Objectives

- **Risk Assessment:** Detect student risk levels early to guide support interventions.
- **Factor Analysis:** Identify how sleep, academic pressure, financial strain, and study habits influence psychological well-being.
- **Production Pipeline:** Automate data extraction, preprocessing, training, and artifact deployment via Airflow without data leakage.
- **Interactive Inference:** Provide an accessible dashboard for scenario testing and model evaluation.

---

## Dataset

- **Source:** [Mental Health Risk Prediction Dataset (Students) - Kaggle](https://www.kaggle.com/datasets/maqdadali/mental-health-risk-prediction-dataset-students)
- **Size:** 2,000 records, 17 features
- **Target Variable:** `Mental_Health_Risk` (Classes: `Low`, `Medium`, `High`)
- **Key Features:**
  - Academic: `Age`, `Course`, `Year_of_Study`, `CGPA`, `Study_Hours_Per_Day`
  - Lifestyle: `Sleep_Duration_Hours`, `Physical_Activity_Hours_Per_Week`, `Screen_Time_Hours_Per_Day`, `Diet_Quality`
  - Psychosocial: `Financial_Stress`, `Family_History_Mental_Illness`, `Relationship_Status`, `Living_Arrangement`

---

## Model Performance

Three baseline models were benchmarked using 5-fold cross-validation on training data:
- **Logistic Regression:** ~75% accuracy, 0.748 macro F1
- **Random Forest:** ~70% accuracy, 0.697 macro F1
- **Support Vector Machine (Calibrated):** ~73% accuracy, 0.729 macro F1

### Final Tuned Model
Hyperparameter tuning via `GridSearchCV` on Logistic Regression (`C=1.0`, `solver='lbfgs'`, `class_weight='balanced'`) yielded solid, balanced generalization with zero overfitting:

| Metric | Score |
|---|---|
| Test Accuracy | 75.25% |
| Macro F1-Score | 0.75 |
| High Risk F1 | 0.82 |
| Low Risk F1 | 0.81 |
| Medium Risk F1 | 0.63 |

Detailed metrics and classification breakdown are logged in `reports/evaluation_metrics.txt`.

---

## Pipeline Architecture

The orchestration workflow is divided into four standalone Python modules coordinated by Apache Airflow:

```
[Raw Data]
    │
    ▼
[preparation_donnees]  --> Stratified 80/20 split
    │
    ▼
[pretraitement]        --> Imputation, StandardScaling, OneHotEncoding
    │
    ▼
[entrainement]         --> Logistic Regression fit on training split
    │
    ▼
[evaluation_modele]    --> Test evaluation, metrics export, pipeline serialization
    │
    ▼
[models/mental_health_pipeline.joblib]
```

- **DAG File:** `dags/student_mental_health_dag.py`
- **Execution Interval:** Scheduled or on-demand
- **Dual Compatibility:** Path-aware functions run both in local virtual environments and inside Docker containers (`/opt/airflow`).

---

## Streamlit Dashboard

The user interface (`app.py`) provides two views:
1. **Student Risk Assessment:** Form inputs for student habits and academic indicators. Outputs the predicted risk category and a clear probability table (`High`, `Medium`, `Low`).
2. **Model Performance & Evaluation:** Direct access to test-set Confusion Matrix and the full Classification Report.

---

## Quickstart

### Prerequisites
- Docker & Docker Compose (for Airflow/Postgres)
- Python 3.10+ (for local Streamlit app & scripts)

### Setup & Run
For detailed instructions, see [bootstrap.md](bootstrap.md).

1. **Configure Environment:**
   ```bash
   cp .env.example .env
   echo "AIRFLOW_UID=$(id -u)" >> .env
   ```

2. **Launch Streamlit App:**
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```
   Access at `http://localhost:8501`.

3. **Launch Airflow Pipeline:**
   ```bash
   docker compose up -d --build
   ```
   Access webserver at `http://localhost:8080` (credentials: `airflow` / `airflow`).

---

## Repository Structure

```
WIJDAN/
├── app.py                 # Streamlit interactive application
├── bootstrap.md           # Step-by-step setup and operational runbook
├── dags/
│   └── student_mental_health_dag.py  # Airflow orchestration DAG
├── data/
│   ├── README.md          # Dataset dictionary & notes
│   └── student_mental_health.csv     # Raw Kaggle dataset
├── Dockerfile             # Custom Airflow container image
├── docker-compose.yaml    # Service definition (Airflow + Postgres + Jupyter)
├── docs/                  # Documentation assets
├── info.md                # Quick tech stack and external links
├── models/
│   └── .gitkeep           # Directory for exported pipeline artifacts
├── notebook/
│   └── ML.ipynb           # Exploratory analysis and model experiments
├── reports/
│   └── evaluation_metrics.txt # Test evaluation metrics and classification report
├── requirements.txt       # Project Python dependencies
└── src/
    ├── __init__.py        # Module package exports
    ├── prepare_data.py    # Data loading and stratified train/test splitting
    ├── preprocess_data.py # ColumnTransformer preprocessing pipeline
    ├── train_model.py     # Model training logic
    └── evaluate_model.py  # Model evaluation and pipeline export
```

---

## Pedagogical Disclaimer

This project is developed for educational and experimental purposes. The predictive model is a prototype based on self-reported survey data and must not be used as a medical diagnostic tool or for clinical decision-making.
