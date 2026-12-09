
import joblib
import pandas as pd

from pathlib import Path


# Locate the saved model
BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = BASE_DIR / "models" / "churn_model_simple.pkl"


def load_simple_model():
    """Load the saved Logistic Regression model."""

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
    """
    Predict customer churn using three features.

    Returns the predicted outcome and churn probability.
    """

    # Prepare customer input
    customer_data = pd.DataFrame([{
        "tenure": tenure,
        "Contract": contract,
        "MonthlyCharges": monthly_charges
    }])

    # Load trained model
    model = load_simple_model()

    # Predict churn probability
    churn_class_index = list(model.classes_).index("Yes")

    churn_probability = model.predict_proba(
        customer_data
    )[0][churn_class_index]

    # Predict customer outcome using the model's default threshold
    prediction = model.predict(customer_data)[0]

    # Prepare result
    result = {
        "prediction": prediction,
        "churn_probability": float(churn_probability),
        "status": (
            "Likely to Leave"
            if prediction == "Yes"
            else "Likely to Stay"
        )
    }

    return result
