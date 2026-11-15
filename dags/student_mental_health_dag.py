from datetime import datetime, timedelta
import sys
from airflow import DAG
from airflow.operators.python import PythonOperator

sys.path.insert(0, "/opt/airflow")
from src.prepare_data import prepare_data
from src.preprocess_data import preprocess_data
from src.train_model import train_model
from src.evaluate_model import evaluate_model

with DAG(
    "student_mental_health_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule_interval="@weekly",
    catchup=False,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=2)},
):
    t1 = PythonOperator(task_id="preparation_donnees", python_callable=prepare_data)
    t2 = PythonOperator(task_id="pretraitement", python_callable=preprocess_data)
    t3 = PythonOperator(task_id="entrainement", python_callable=train_model)
    t4 = PythonOperator(task_id="evaluation_modele", python_callable=evaluate_model)

    t1 >> t2 >> t3 >> t4
