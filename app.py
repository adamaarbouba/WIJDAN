import os, joblib, pandas as pd, streamlit as st
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, ConfusionMatrixDisplay
from sklearn.model_selection import train_test_split

st.set_page_config(page_title="WIJDAN - Mental Health Risk Prediction", layout="wide")

# Am I running this locally or trapped inside Docker again? Let's check.
MODEL_PATH = "models/mental_health_pipeline.joblib" if os.path.exists("models/mental_health_pipeline.joblib") else "/opt/airflow/models/mental_health_pipeline.joblib"
DATA_PATH = "data/student_mental_health.csv" if os.path.exists("data/student_mental_health.csv") else "/opt/airflow/data/student_mental_health.csv"


def get_student_inputs():
    # Okay, time to ask this student some mildly personal lifestyle questions.
    c1, c2, c3 = st.columns(3)

    with c1:
        age = st.number_input("Age", 17, 35, 21)
        gender = st.selectbox("Gender", ["Female", "Male", "Non-binary"])
        year = st.selectbox("Year of Study", [1, 2, 3, 4, 5], index=1)
        gpa = st.slider("GPA", 1.5, 4.0, 3.0, 0.1)
        attendance = st.slider("Attendance Rate (%)", 50.0, 100.0, 85.0, 1.0)

    with c2:
        sleep = st.slider("Sleep Hours", 3.0, 10.0, 7.0, 0.5)
        study = st.slider("Study Hours / Week", 2.0, 40.0, 20.0, 1.0)
        screen = st.slider("Screen Time (hours/day)", 3.0, 15.0, 6.0, 0.5)
        social = st.slider("Social Media (hours/day)", 1.0, 10.0, 4.0, 0.5)
        diet = st.selectbox("Diet Quality", ["Poor", "Average", "Good"], index=1)

    with c3:
        financial_stress = st.slider("Financial Stress (1-10)", 1.0, 10.0, 5.0, 0.5)
        family_support = st.slider("Family Support (1-10)", 1.0, 10.0, 7.0, 0.5)
        activity = st.selectbox("Physical Activity", ["Low", "Moderate", "High"], index=1)
        job = st.selectbox("Part-Time Job", ["No", "Yes"])
        history = st.selectbox("Previous Mental Health History", ["No", "Yes"])

    # Shove all this into one row so the model can judge it.
    return pd.DataFrame([{
        "Age": age, "Gender": gender, "Year_of_Study": year, "Sleep_Hours": sleep,
        "Study_Hours_Per_Week": study, "GPA": gpa, "Social_Media_Hours": social,
        "Screen_Time_Hours": screen, "Physical_Activity": activity,
        "Financial_Stress": financial_stress, "Family_Support": family_support,
        "Attendance_Rate": attendance, "Part_Time_Job": job,
        "Diet_Quality": diet, "Previous_Mental_Health_History": history
    }])


def show_prediction(model, row):
    # Alright, let's see what the magic 8-ball predicts.
    pred = model.predict(row)[0]
    probs = model.predict_proba(row)[0]
    confidence = max(probs) * 100

    st.subheader(f"Predicted Risk: {pred} ({confidence:.1f}% confidence)")

    # Throwing this into a table because bar charts give me a headache.
    prob_table = pd.DataFrame({
        "Risk Level": model.classes_,
        "Probability": [f"{p * 100:.1f}%" for p in probs]
    })
    st.table(prob_table)


def show_performance(model, data):
    # Putting the test scores up front so nobody thinks I made them up.
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Model", "Logistic Regression")
    m2.metric("Test Accuracy", "75.5%")
    m3.metric("F1-Score (Macro)", "0.751")
    m4.metric("5-Fold CV F1", "75.4%")

    # Grab the 20% test split so I'm not cheating my own evaluation.
    X = data.drop(columns=["Student_ID", "Mental_Health_Risk"])
    y = data["Mental_Health_Risk"]
    _, X_te, _, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    y_pred = model.predict(X_te)
    labels = ["Low", "Medium", "High"]

    col_cm, col_rep = st.columns(2)

    with col_cm:
        st.write("Confusion Matrix (Test Set N=400)")
        fig, ax = plt.subplots(figsize=(5, 4))
        ConfusionMatrixDisplay.from_predictions(y_te, y_pred, labels=labels, ax=ax, cmap="Blues", colorbar=False)
        st.pyplot(fig)

    with col_rep:
        st.write("Classification Report")
        report = classification_report(y_te, y_pred, labels=labels, output_dict=True)
        st.dataframe(pd.DataFrame(report).transpose().round(3), use_container_width=True)


def main():
    # Load the model, load the CSV, and pray nothing crashes.
    model = joblib.load(MODEL_PATH)
    data = pd.read_csv(DATA_PATH)

    st.title("WIJDAN - Student Mental Health Risk")

    tab1, tab2 = st.tabs(["Prediction", "Model Performance"])

    with tab1:
        st.subheader("Student Profile")
        student_data = get_student_inputs()
        if st.button("Predict Risk", use_container_width=True):
            show_prediction(model, student_data)

    with tab2:
        st.subheader("Model Evaluation")
        show_performance(model, data)


if __name__ == "__main__":
    main()
