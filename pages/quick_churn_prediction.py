
import streamlit as st

from src.simple_predictions import predict_simple_customer



# Page Configuration


st.set_page_config(
    page_title="Quick Churn Prediction",
    page_icon="🎯",
    layout="wide"
)


# Page Header

st.title("🎯 Quick Churn Prediction")

st.write(
    """
    Estimate customer churn using three essential
    customer attributes: tenure, contract type,
    and monthly charges.
    """
)

st.divider()

# Customer Input Form

st.subheader("Customer Information")

with st.form("quick_churn_form"):

    col1, col2, col3 = st.columns(3)

    with col1:
        tenure = st.number_input(
            "Customer Tenure (Months)",
            min_value=0,
            max_value=72,
            value=12,
            step=1,
            help="Number of months the customer has stayed."
        )

    with col2:
        contract = st.selectbox(
            "Contract Type",
            options=[
                "Month-to-month",
                "One year",
                "Two year"
            ]
        )

    with col3:
        monthly_charges = st.number_input(
            "Monthly Charges ($)",
            min_value=0.0,
            max_value=200.0,
            value=75.0,
            step=0.5
        )

    submitted = st.form_submit_button(
        "Predict Customer Churn",
        use_container_width=True
    )

# Prediction And Risk Assessment


if submitted:

    try:

        # Generate prediction
        result = predict_simple_customer(
            tenure=tenure,
            contract=contract,
            monthly_charges=monthly_charges
        )

        churn_probability = result["churn_probability"]

      
        # Customer Risk Classification
        

        if churn_probability < 0.30:
            risk_level = "Low Risk"

        elif churn_probability < 0.60:
            risk_level = "Medium Risk"

        else:
            risk_level = "High Risk"
            
        st.session_state["quick_churn_assessment"] = {
          "tenure": tenure,
          "contract": contract,
          "monthly_charges": monthly_charges,
          "annual_charges": monthly_charges * 12,
          "churn_probability": churn_probability,
          "prediction": result["prediction"],
          "status": result["status"],
          "risk_level": risk_level
        }


        # Prediction Result

        st.divider()

        st.subheader("Prediction Result")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Churn Probability",
                f"{churn_probability:.2%}"
            )

        with col2:
            st.metric(
                "Prediction Outcome",
                result["status"]
            )

        if result["prediction"] == "Yes":

            st.warning(
                "This customer is identified as likely to leave. "
                "Consider appropriate retention strategies."
            )

        else:

            st.success(
                "This customer is identified as likely to stay."
            )

        st.progress(
            churn_probability,
            text="Estimated probability of customer churn"
        )


        # Customer Risk Assessment

        st.divider()

        st.subheader("Customer Risk Assessment")

        risk_col1, risk_col2 = st.columns(2)

        with risk_col1:
            st.metric(
                "Customer Risk Level",
                risk_level
            )

        with risk_col2:
            st.metric(
                "Estimated Annual Charges",
                f"${monthly_charges * 12:,.2f}"
            )

        if risk_level == "Low Risk":

            st.success(
                "This customer currently has a low estimated "
                "churn risk."
            )

        elif risk_level == "Medium Risk":

            st.warning(
                "This customer has a moderate estimated churn risk. "
                "Consider monitoring their account."
            )

        else:

            st.error(
                "This customer has a high estimated churn risk. "
                "Prioritise appropriate retention interventions."
            )


    except Exception as e:

        st.error(
            f"Prediction failed: {e}"
        )

# Model Information

st.divider()

with st.expander("About this prediction model"):

    st.write(
        """
        This page uses a Logistic Regression model trained
        using three customer attributes:

        - Customer tenure
        - Contract type
        - Monthly charges

        The model was trained and evaluated using the
        Telco Customer Churn dataset.
        """
    )
