# Bootstrap Guide

Step-by-step instructions for running the WIJDAN project locally or inside Docker.

---

## 1. Initial Setup

### Configuration
Create your local environment file:

```bash
cp .env.example .env
```

Ensure `AIRFLOW_UID` matches your host user ID (Linux):
```bash
echo "AIRFLOW_UID=$(id -u)" >> .env
```

### Local Python Environment (Recommended for Streamlit & Notebooks)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 2. Running the Streamlit App

Run the interactive dashboard locally:

```bash
streamlit run app.py
```

- Web interface: **http://localhost:8501**
- Features: Real-time risk prediction, probability distribution table, and model evaluation metrics.

---

## 3. Running Apache Airflow (Docker Stack)

Start the Airflow orchestration services (scheduler, webserver, Postgres):

```bash
docker compose up -d --build
```

- **Airflow Web UI:** **http://localhost:8080**
- **Default Credentials:** `airflow` / `airflow` (or `admin` / `admin`)
- **DAG Name:** `student_mental_health_dag`

### Triggering the Pipeline via CLI
```bash
docker compose exec airflow-webserver airflow dags trigger student_mental_health_dag
```

The pipeline runs 4 sequential tasks:
1. `preparation_donnees`: Splits raw dataset into train/test sets.
2. `pretraitement`: Builds and fits the ColumnTransformer preprocessing pipeline.
3. `entrainement`: Trains the tuned Logistic Regression classifier.
4. `evaluation_modele`: Computes test metrics, writes `reports/evaluation_metrics.txt`, and exports `models/mental_health_pipeline.joblib`.

---

## 4. Running JupyterLab (EDA & Model Experiments)

To start the standalone Jupyter container:

```bash
docker compose up -d --build jupyter
```

- Open in browser: **http://localhost:8888**
- Notebook location: `notebook/ML.ipynb`

To stop Jupyter:
```bash
docker compose stop jupyter
```

---

## 5. Teardown & Maintenance

- View container logs:
  ```bash
  docker compose logs -f
  ```
- Stop all services:
  ```bash
  docker compose down
  ```
- Reset database and delete volumes:
  ```bash
  docker compose down -v
  ```
