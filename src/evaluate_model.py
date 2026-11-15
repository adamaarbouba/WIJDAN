import os, joblib
from sklearn.pipeline import Pipeline

TMP = "/tmp/pipeline"
MODEL_PATH = "/opt/airflow/models/mental_health_pipeline.joblib" if os.path.exists("/opt/airflow") else "models/mental_health_pipeline.joblib"

def evaluate_model():
    prep, _, _, X_te, y_te = joblib.load(f"{TMP}_prep.joblib")
    clf = joblib.load(f"{TMP}_clf.joblib")
    print(f"Test Accuracy: {clf.score(X_te, y_te):.4f}")
    joblib.dump(Pipeline([("preprocessor", prep), ("model", clf)]), MODEL_PATH)
