import joblib
from sklearn.linear_model import LogisticRegression

TMP = "/tmp/pipeline"

def train_model():
    prep, X_tr, y_tr, _, _ = joblib.load(f"{TMP}_prep.joblib")
    clf = LogisticRegression(max_iter=1000, random_state=42).fit(X_tr, y_tr)
    joblib.dump(clf, f"{TMP}_clf.joblib")
