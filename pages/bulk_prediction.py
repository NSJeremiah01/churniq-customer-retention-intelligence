
import streamlit as st
import pandas as pd
import hashlib
import io

from pathlib import Path
from src.predictions import predict_customers


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.title("📁 Bulk Customer Churn Prediction")

st.write(
    "Upload a CSV file containing customer information "
    "to predict churn for multiple customers at once."
)

st.info(
    "Your CSV must contain the customer features used by "
    "the prediction model."
)


# --------------------------------------------------
# STORAGE CONFIGURATION
# --------------------------------------------------

RESULTS_DIR = Path("data/bulk_results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

THRESHOLD = 0.3


# --------------------------------------------------
# REQUIRED CUSTOMER FEATURES
# --------------------------------------------------

required_columns = [
    "gender",
    "SeniorCitizen",
    "Partner",
    "Dependents",
    "tenure",
    "PhoneService",
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
    "Contract",
    "PaperlessBilling",
    "PaymentMethod",
    "MonthlyCharges",
    "TotalCharges"
]


# --------------------------------------------------
# FILE UPLOAD
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload customer CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        # Read uploaded file
        file_bytes = uploaded_file.getvalue()

        df = pd.read_csv(io.BytesIO(file_bytes))

        # Generate unique identifier for this upload
        file_hash = hashlib.sha256(
            file_bytes + str(THRESHOLD).encode()
        ).hexdigest()

        results_path = RESULTS_DIR / f"{file_hash}.csv"

        st.subheader("Uploaded Dataset")

        st.write(f"Total customers: **{len(df):,}**")

        st.dataframe(
            df.head(),
            use_container_width=True
        )

        # Validate uploaded columns
        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:

            st.error(
                f"Missing required columns: {missing_columns}"
            )

        elif df.empty:

            st.warning(
                "The uploaded CSV contains no customer records."
            )

        else:

            # ------------------------------------------
            # RESTORE PREVIOUSLY SAVED RESULTS
            # ------------------------------------------

            if (
                "bulk_results" not in st.session_state
                or st.session_state.get("bulk_results_hash") != file_hash
            ):

                if results_path.exists():

                    restored_results = pd.read_csv(results_path)

                    st.session_state["bulk_results"] = restored_results.copy()

                    st.session_state["retention_results"] = restored_results.copy()

                    st.session_state["bulk_results_hash"] = file_hash

                    st.success(
                        "Previously generated predictions restored."
                    )

            # ------------------------------------------
            # GENERATE PREDICTIONS
            # ------------------------------------------

            if (
                st.session_state.get("bulk_results_hash") != file_hash
                and st.button(
                    "Predict Customer Churn",
                    use_container_width=True
                )
            ):

                with st.spinner(
                    "Analysing customer records..."
                ):

                    customer_data = df[required_columns].copy()

                    predictions, probabilities = predict_customers(
                        customer_data,
                        threshold=THRESHOLD
                    )

                    df["Churn Prediction"] = predictions

                    df["Churn Probability"] = probabilities

                    df["Risk Segment"] = pd.cut(
                        df["Churn Probability"],
                        bins=[-0.001, 0.3, 0.6, 1.0],
                        labels=[
                            "Low Risk",
                            "Medium Risk",
                            "High Risk"
                        ]
                    )

                    # Save predictions locally
                    df.to_csv(
                        results_path,
                        index=False
                    )

                    # Store results in Streamlit session
                    st.session_state["bulk_results"] = df.copy()

                    st.session_state["retention_results"] = df.copy()

                    st.session_state["bulk_results_hash"] = file_hash

                st.success("Predictions completed!")


    except Exception as error:

        st.error(
            f"Unable to process the uploaded file: {error}"
        )


# --------------------------------------------------
# DISPLAY RESULTS AND DOWNLOAD OPTIONS
# --------------------------------------------------

if "bulk_results" in st.session_state:

    results = st.session_state["bulk_results"]

    if not results.empty:

        st.divider()

        st.subheader("📊 Prediction Summary")

        total_customers = len(results)

        predicted_churners = (
            results["Churn Prediction"] == "Yes"
        ).sum()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Customers",
            f"{total_customers:,}"
        )

        col2.metric(
            "Likely to Churn",
            f"{predicted_churners:,}"
        )

        col3.metric(
            "Predicted Churn Rate",
            f"{predicted_churners / total_customers:.1%}"
        )

        # ------------------------------------------
        # CUSTOMER PREDICTION RESULTS
        # ------------------------------------------

        st.subheader("Customer Prediction Results")

        st.dataframe(
            results,
            use_container_width=True
        )

        # ------------------------------------------
        # SEPARATE PREDICTION GROUPS
        # ------------------------------------------

        churn_yes = results[
            results["Churn Prediction"] == "Yes"
        ]

        churn_no = results[
            results["Churn Prediction"] == "No"
        ]

        # ------------------------------------------
        # DOWNLOAD OPTIONS
        # ------------------------------------------

        st.subheader("📥 Download Prediction Results")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.download_button(
                label="⬇️ Churn - YES",
                data=churn_yes.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="churn_yes.csv",
                mime="text/csv",
                use_container_width=True
            )

        with col2:

            st.download_button(
                label="⬇️ Churn - NO",
                data=churn_no.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="churn_no.csv",
                mime="text/csv",
                use_container_width=True
            )

        with col3:

            st.download_button(
                label="⬇️ Download BOTH",
                data=results.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="all_customer_predictions.csv",
                mime="text/csv",
                use_container_width=True
            )

        st.divider()

        # ------------------------------------------
        # CLEAR SAVED RESULTS
        # ------------------------------------------

       
        
        if st.button(
            "🗑️ Clear Current Results",
            use_container_width=True
        ):

            current_hash = st.session_state.get(
                "bulk_results_hash"
            )

            if current_hash:
                saved_file = RESULTS_DIR / f"{current_hash}.csv"

                if saved_file.exists():
                    saved_file.unlink()

            st.session_state.pop("bulk_results", None)
            st.session_state.pop("bulk_results_hash", None)
            st.session_state.pop("retention_results", None)

            st.rerun()
