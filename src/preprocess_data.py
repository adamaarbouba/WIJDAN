import joblib
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

TMP = "/tmp/pipeline"

def preprocess_data():
    train, test = joblib.load(f"{TMP}_split.joblib")
    X_tr, y_tr = train.drop(columns=["Mental_Health_Risk"]), train["Mental_Health_Risk"]
    X_te, y_te = test.drop(columns=["Mental_Health_Risk"]), test["Mental_Health_Risk"]

    prep = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), X_tr.select_dtypes("number").columns),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")), ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), X_tr.select_dtypes(exclude="number").columns),
    ])

    joblib.dump((
        prep.fit(X_tr), 
        prep.transform(X_tr), 
        y_tr, 
        prep.transform(X_te), 
        y_te), 
        f"{TMP}_prep.joblib")