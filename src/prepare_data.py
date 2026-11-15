import os, joblib, pandas as pd
from sklearn.model_selection import train_test_split

TMP = "/tmp/pipeline"
DATA_PATH = "/opt/airflow/data/student_mental_health.csv" if os.path.exists("/opt/airflow/data/student_mental_health.csv") else "data/student_mental_health.csv"

def prepare_data():
    df = pd.read_csv(DATA_PATH).drop(columns=["Student_ID"])
    train, test = train_test_split(df, test_size=0.2, random_state=42, stratify=df["Mental_Health_Risk"])
    joblib.dump((train, test), f"{TMP}_split.joblib")
