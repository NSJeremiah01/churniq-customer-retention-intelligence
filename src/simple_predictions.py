
import joblib
import pandas as pd
import streamlit as st

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE_DIR / "models" / "churn_model_simple.pkl"


@st.cache_resource
def load_simple_model():
    """Load the Logistic Regression model once and reuse it."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Simplified churn model not found: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


def predict_simple_customer(
    tenure,
    contract,
    monthly_charges
):
    """Predict customer churn using three features."""

    customer_data = pd.DataFrame([{
        "tenure": tenure,
        "Contract": contract,
        "MonthlyCharges": monthly_charges
    }])

    model = load_simple_model()

    churn_class_index = list(model.classes_).index("Yes")

    churn_probability = model.predict_proba(
        customer_data
    )[0][churn_class_index]

    prediction = model.predict(customer_data)[0]

    return {
        "prediction": prediction,
        "churn_probability": float(churn_probability),
        "status": (
            "Likely to Leave"
            if prediction == "Yes"
            else "Likely to Stay"
        )
    }
