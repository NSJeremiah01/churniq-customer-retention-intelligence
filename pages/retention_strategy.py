
import streamlit as st
import pandas as pd


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.title("💡 Customer Retention Strategy")

st.write(
    "Identify customers at risk of churn and explore "
    "recommended actions to support customer retention."
)


# --------------------------------------------------
# CHECK FOR CUSTOMER PREDICTIONS
# --------------------------------------------------

if "retention_results" not in st.session_state:

    st.info(
        "No customer prediction results are available yet. "
        "Visit Predict Churn or Bulk Prediction "
        "to generate customer predictions."
    )

    st.stop()


df = st.session_state["retention_results"].copy()


# --------------------------------------------------
# VALIDATE REQUIRED COLUMNS
# --------------------------------------------------

required_columns = [
    "Churn Probability",
    "Contract",
    "tenure",
    "MonthlyCharges"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:

    st.error(
        f"Required columns are missing: {missing_columns}"
    )

    st.stop()


if df.empty:

    st.info("No customer records are available.")

    st.stop()


# Ensure numerical columns have the correct data types
df["Churn Probability"] = pd.to_numeric(
    df["Churn Probability"],
    errors="coerce"
)

df["MonthlyCharges"] = pd.to_numeric(
    df["MonthlyCharges"],
    errors="coerce"
)

df["tenure"] = pd.to_numeric(
    df["tenure"],
    errors="coerce"
)

if df["Churn Probability"].isna().any():

    st.error("Some customer records have invalid churn probabilities.")

    st.stop()

if not df["Churn Probability"].between(0, 1).all():

    st.error("Churn probabilities must be between 0 and 1.")

    st.stop()


# --------------------------------------------------
# CUSTOMER RISK CLASSIFICATION
# --------------------------------------------------

df["Risk Segment"] = pd.cut(
    df["Churn Probability"],
    bins=[-0.001, 0.3, 0.6, 1.0],
    labels=["Low Risk", "Medium Risk", "High Risk"],
    include_lowest=True
)

all_customers = df.copy()

at_risk = df[
    df["Churn Probability"] >= 0.3
].copy()


# --------------------------------------------------
# RETENTION OVERVIEW
# --------------------------------------------------

st.subheader("📊 Retention Overview")

total_customers = len(df)

customers_at_risk = len(at_risk)

average_churn_probability = (
    df["Churn Probability"].mean()
)

expected_revenue_at_risk = (
    df["MonthlyCharges"] * df["Churn Probability"]
).sum()

col1, col2, col3 = st.columns(3)

col1.metric(
    "Customers Monitored",
    f"{total_customers:,}"
)

col2.metric(
    "Customers at Risk",
    f"{customers_at_risk:,}"
)

col3.metric(
    "Expected Monthly Revenue at Risk",
    f"${expected_revenue_at_risk:,.2f}"
)

st.metric(
    "Average Churn Probability",
    f"{average_churn_probability:.1%}"
)


# --------------------------------------------------
# CUSTOMER PRIORITISATION
# --------------------------------------------------

st.divider()

st.subheader("🎯 Customer Prioritisation")

priority_customers = all_customers.sort_values(
    "Churn Probability",
    ascending=False
)

st.dataframe(
    priority_customers,
    use_container_width=True
)


# --------------------------------------------------
# RISK-BASED RETENTION RECOMMENDATIONS
# --------------------------------------------------

st.divider()

st.subheader("💡 Recommended Retention Actions")


def recommend_action(row):

    risk = row["Risk Segment"]
    contract = row["Contract"]
    tenure = row["tenure"]
    monthly_charges = row["MonthlyCharges"]

    # LOW RISK
    if risk == "Low Risk":

        return (
            "Monitor customer engagement and maintain "
            "service quality."
        )

    # MEDIUM RISK
    elif risk == "Medium Risk":

        if contract == "Month-to-month":

            return (
                "Investigate customer concerns and explore "
                "suitable longer-term contract options."
            )

        elif tenure <= 12:

            return (
                "Conduct an onboarding follow-up and "
                "investigate possible early service concerns."
            )

        else:

            return (
                "Review the customer's service experience "
                "and conduct a satisfaction follow-up."
            )

    # HIGH RISK
    elif risk == "High Risk":

        if contract == "Month-to-month":

            return (
                "Prioritise customer outreach and consider "
                "targeted contract incentives."
            )

        elif tenure <= 12:

            return (
                "Prioritise customer support and investigate "
                "early subscription dissatisfaction."
            )

        elif monthly_charges >= 80:

            return (
                "Prioritise customer outreach and review "
                "pricing and service package options."
            )

        else:

            return (
                "Prioritise customer engagement and develop "
                "a targeted retention plan."
            )

    return "Review customer information."


all_customers["Recommended Action"] = all_customers.apply(
    recommend_action,
    axis=1
)


st.dataframe(
    all_customers[
        [
            "Contract",
            "tenure",
            "MonthlyCharges",
            "Churn Probability",
            "Risk Segment",
            "Recommended Action"
        ]
    ],
    use_container_width=True
)


# --------------------------------------------------
# EXPORT RETENTION CAMPAIGN LIST
# --------------------------------------------------

st.divider()

st.subheader("📥 Export Retention Campaign List")

if not at_risk.empty:

    campaign_list = all_customers[
        all_customers["Churn Probability"] >= 0.3
    ].copy()

    campaign_csv = campaign_list.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download At-Risk Customer List",
        data=campaign_csv,
        file_name="retention_campaign_list.csv",
        mime="text/csv",
        use_container_width=True
    )

else:

    st.info(
        "There are currently no medium-risk or high-risk "
        "customers to export."
    )
