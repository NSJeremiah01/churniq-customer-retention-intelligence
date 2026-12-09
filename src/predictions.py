
import pandas as pd

from src.model_loader import load_model


def prepare_customer_data(customer_data):
    """
    Prepare one customer's information for model prediction.
    """

    customer_df = pd.DataFrame([customer_data])

    return prepare_customers_data(customer_df)


def prepare_customers_data(customer_data):
    """
    Prepare multiple customers' information for model prediction.
    """

    customer_df = customer_data.copy()

    customer_df["TotalCharges"] = pd.to_numeric(
        customer_df["TotalCharges"],
        errors="coerce"
    )

    customer_df.loc[
        (customer_df["TotalCharges"].isna()) &
        (customer_df["tenure"] == 0),
        "TotalCharges"
    ] = 0.0

    if customer_df["TotalCharges"].isna().any():
        raise ValueError(
            "TotalCharges contains missing or invalid values."
        )

    bins = [0, 12, 24, 48, 72]

    labels = [
        "0-12 months",
        "13-24 months",
        "25-48 months",
        "49-72 months"
    ]

    customer_df["TenureGroup"] = pd.cut(
        customer_df["tenure"],
        bins=bins,
        labels=labels,
        include_lowest=True
    )

    if customer_df["TenureGroup"].isna().any():
        raise ValueError(
            "Some customers have invalid tenure values."
        )

    return customer_df


def predict_customer(customer_data, threshold=0.3):
    """
    Predict churn for one customer.
    """

    model = load_model()

    customer_df = prepare_customer_data(customer_data)

    probabilities = model.predict_proba(customer_df)[0]

    churn_index = list(model.classes_).index("Yes")

    churn_probability = float(probabilities[churn_index])

    prediction = (
        "Yes" if churn_probability >= threshold else "No"
    )

    return {
        "prediction": prediction,
        "churn_probability": churn_probability
    }


def predict_customers(customer_data, threshold=0.3):
    """
    Predict churn for multiple customers efficiently.
    """

    model = load_model()

    customer_df = prepare_customers_data(customer_data)

    probabilities = model.predict_proba(customer_df)

    churn_index = list(model.classes_).index("Yes")

    churn_probabilities = probabilities[:, churn_index]

    predictions = [
        "Yes" if probability >= threshold else "No"
        for probability in churn_probabilities
    ]

    return predictions, churn_probabilities.tolist()
