import joblib, pandas as pd
from sklearn.model_selection import train_test_split

TMP = "/tmp/pipeline"

def prepare_data():
    df = pd.read_csv("/opt/airflow/data/student_mental_health.csv").drop(columns=["Student_ID"])
    train, test = train_test_split(df, test_size=0.2, random_state=42, stratify=df["Mental_Health_Risk"])
    joblib.dump((train, test), f"{TMP}_split.joblib")
