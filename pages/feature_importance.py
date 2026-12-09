
import streamlit as st
import pandas as pd
import plotly.express as px
import joblib
import shap
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.inspection import permutation_importance


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.title("🔍 Feature Importance")

st.caption(
    "Understand which customer characteristics "
    "influence the Random Forest model's churn predictions."
)

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = BASE_DIR / "models" / "churn_model.pkl"

DATA_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "model_interpretation_test.csv"
)


# --------------------------------------------------
# CACHE SIGNATURES
# --------------------------------------------------

# These values change when the underlying files change.
# They allow Streamlit to invalidate cached calculations
# when the model or interpretation dataset is replaced.

try:
    model_stat = MODEL_PATH.stat()
    data_stat = DATA_PATH.stat()

    MODEL_SIGNATURE = (
        model_stat.st_mtime_ns,
        model_stat.st_size
    )

    DATA_SIGNATURE = (
        data_stat.st_mtime_ns,
        data_stat.st_size
    )

except FileNotFoundError:
    st.error(
        "The trained model or interpretation dataset "
        "could not be found."
    )
    st.stop()


# --------------------------------------------------
# CACHED PERMUTATION IMPORTANCE
# --------------------------------------------------

@st.cache_data(show_spinner=False)
def calculate_permutation_importance(
    model_path,
    data_path,
    model_signature,
    data_signature,
    sample_size=500,
    repeats=5
):
    # Load model and interpretation data
    pipeline = joblib.load(model_path)
    data = pd.read_csv(data_path)

    X = data.drop(columns=["Churn"])
    y = data["Churn"]

    # Select a reproducible sample
    X_sample = X.sample(
        n=min(sample_size, len(X)),
        random_state=42
    )

    y_sample = y.loc[X_sample.index]

    # Calculate permutation importance
    result = permutation_importance(
        pipeline,
        X_sample,
        y_sample,
        scoring="roc_auc",
        n_repeats=repeats,
        random_state=42,
        n_jobs=-1
    )

    return pd.DataFrame({
        "Feature": X.columns,
        "Importance": result.importances_mean,
        "Std": result.importances_std
    }).sort_values(
        "Importance",
        ascending=False
    )


# --------------------------------------------------
# CACHED SHAP CALCULATIONS
# --------------------------------------------------

@st.cache_data(show_spinner=False)
def calculate_shap_values(
    model_path,
    data_path,
    model_signature,
    data_signature,
    sample_size=100
):
    # Load model and interpretation data
    pipeline = joblib.load(model_path)
    data = pd.read_csv(data_path)

    X = data.drop(columns=["Churn"])

    classifier = pipeline.named_steps["classifier"]
    preprocessor = pipeline.named_steps["preprocessor"]

    # Select a reproducible customer sample
    X_sample = X.sample(
        n=min(sample_size, len(X)),
        random_state=42
    )

    # Apply the trained preprocessing pipeline
    X_transformed = preprocessor.transform(X_sample)

    if hasattr(X_transformed, "toarray"):
        X_transformed = X_transformed.toarray()

    feature_names = preprocessor.get_feature_names_out()

    X_transformed_df = pd.DataFrame(
        X_transformed,
        columns=feature_names,
        index=X_sample.index
    )

    # Identify the churn class
    churn_class_index = list(classifier.classes_).index("Yes")

    # Create Tree SHAP explainer
    explainer = shap.TreeExplainer(classifier)

    raw_shap_values = explainer.shap_values(
        X_transformed_df,
        check_additivity=False
    )

    # Support different SHAP output formats
    if hasattr(raw_shap_values, "values"):
        raw_shap_values = raw_shap_values.values

    if isinstance(raw_shap_values, list):

        shap_values_yes = raw_shap_values[churn_class_index]

    else:

        shap_values_array = np.asarray(raw_shap_values)

        if shap_values_array.ndim == 3:
            # Samples x features x classes
            shap_values_yes = shap_values_array[
                :, :, churn_class_index
            ]

        elif shap_values_array.ndim == 2:
            shap_values_yes = shap_values_array

        else:
            raise ValueError(
                "Unexpected SHAP output dimensions: "
                f"{shap_values_array.shape}"
            )

    expected_value = explainer.expected_value
    
    if isinstance(expected_value, (list, np.ndarray)):
        expected_value = np.asarray(expected_value).flatten()
        
        if expected_value.size > 1:
            expected_value = expected_value[churn_class_index]
        else:
            expected_value = expected_value[0]
            
    expected_value = float(expected_value)
    
    return(
       X_transformed_df,
       np.asarray(shap_values_yes),
       expected_value
    )  


# --------------------------------------------------
# LOAD TRAINED MODEL
# --------------------------------------------------

try:
    model = joblib.load(MODEL_PATH)

    classifier = model.named_steps["classifier"]
    preprocessor = model.named_steps["preprocessor"]

    feature_names = preprocessor.get_feature_names_out()
    importances = classifier.feature_importances_

except Exception as e:
    st.error(f"Unable to load feature importance: {e}")
    st.stop()


# --------------------------------------------------
# LOAD INTERPRETATION DATA
# --------------------------------------------------

try:
    interpretation_data = pd.read_csv(DATA_PATH)

    if "Churn" not in interpretation_data.columns:
        st.error(
            "The interpretation dataset does not contain "
            "the required Churn column."
        )
        st.stop()

    x_interpret = interpretation_data.drop(
        columns=["Churn"]
    )

    y_interpret = interpretation_data["Churn"]

    st.success(
        f"Interpretation data loaded successfully: "
        f"{len(x_interpret):,} test customers."
    )

except Exception as e:
    st.error(f"Unable to load interpretation data: {e}")
    st.stop()


# --------------------------------------------------
# PREPARE RANDOM FOREST FEATURE IMPORTANCE
# --------------------------------------------------

importance_df = pd.DataFrame({
    "Encoded Feature": feature_names,
    "Importance": importances
})

original_features = [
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
    "TotalCharges",
    "TenureGroup"
]

importance_df["Clean Feature"] = (
    importance_df["Encoded Feature"]
    .str.split("__")
    .str[-1]
)

sorted_features = sorted(
    original_features,
    key=len,
    reverse=True
)


def get_original_feature(encoded_name):
    for feature in sorted_features:
        if (
            encoded_name == feature
            or encoded_name.startswith(feature + "_")
        ):
            return feature

    return encoded_name


importance_df["Original Feature"] = (
    importance_df["Clean Feature"]
    .apply(get_original_feature)
)

aggregated_importance = (
    importance_df
    .groupby("Original Feature")["Importance"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)

aggregated_importance.columns = [
    "Feature",
    "Importance"
]


# --------------------------------------------------
# MODEL OVERVIEW
# --------------------------------------------------

st.divider()

st.subheader("Model Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Model", "Random Forest")

col2.metric(
    "Decision Trees",
    f"{classifier.n_estimators:,}"
)

col3.metric(
    "Features Analysed",
    f"{len(aggregated_importance)}"
)


# --------------------------------------------------
# TOP CUSTOMER CHURN DRIVERS
# --------------------------------------------------

st.divider()

st.subheader("🏆 Top Customer Churn Drivers")

st.write(
    "These are the original customer characteristics "
    "that contribute most to the Random Forest model's "
    "predictions."
)

top_n = st.slider(
    "Number of features to display",
    min_value=5,
    max_value=len(aggregated_importance),
    value=min(10, len(aggregated_importance)),
    step=1
)

top_features = (
    aggregated_importance
    .head(top_n)
    .sort_values("Importance", ascending=True)
)

fig = px.bar(
    top_features,
    x="Importance",
    y="Feature",
    orientation="h",
    text=top_features["Importance"].map(
        lambda value: f"{value:.2%}"
    ),
    title=f"Top {top_n} Customer Churn Drivers"
)

fig.update_layout(
    xaxis_title="Feature Importance",
    yaxis_title="Customer Feature",
    height=550,
    showlegend=False
)

fig.update_traces(
    textposition="outside",
    cliponaxis=False
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# --------------------------------------------------
# DETAILED FEATURE BREAKDOWN
# --------------------------------------------------

st.divider()

st.subheader("📊 Detailed Feature Breakdown")

st.write(
    "The chart below shows the individual encoded features "
    "used by the Random Forest model. Categorical features "
    "may appear as separate categories."
)

top_encoded = (
    importance_df
    .sort_values("Importance", ascending=False)
    .head(15)
    .sort_values("Importance", ascending=True)
)

fig_encoded = px.bar(
    top_encoded,
    x="Importance",
    y="Clean Feature",
    orientation="h",
    text=top_encoded["Importance"].map(
        lambda value: f"{value:.2%}"
    ),
    title="Top 15 Individual Model Features"
)

fig_encoded.update_layout(
    xaxis_title="Feature Importance",
    yaxis_title="Encoded Feature",
    height=600,
    showlegend=False
)

fig_encoded.update_traces(
    textposition="outside",
    cliponaxis=False
)

st.plotly_chart(
    fig_encoded,
    use_container_width=True
)


# --------------------------------------------------
# FEATURE IMPORTANCE RANKING
# --------------------------------------------------

st.divider()

st.subheader("📋 Feature Importance Ranking")

display_df = aggregated_importance.copy()

display_df["Importance (%)"] = (
    display_df["Importance"] * 100
).round(2)

display_df.insert(
    0,
    "Rank",
    range(1, len(display_df) + 1)
)

display_df = display_df.drop(
    columns=["Importance"]
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# PERMUTATION IMPORTANCE
# --------------------------------------------------

st.divider()

st.subheader("🔄 Permutation Importance")

st.write(
    """
    Permutation Importance measures how much the model's
    predictive performance decreases when the information
    in a feature is randomly shuffled.

    A larger decrease indicates that the model relies more
    heavily on that feature.
    """
)

with st.spinner("Calculating permutation importance..."):

    permutation_df = calculate_permutation_importance(
        str(MODEL_PATH),
        str(DATA_PATH),
        MODEL_SIGNATURE,
        DATA_SIGNATURE,
        sample_size=500,
        repeats=5
    )

top_permutation = (
    permutation_df
    .head(10)
    .sort_values("Importance", ascending=True)
)

fig_permutation = px.bar(
    top_permutation,
    x="Importance",
    y="Feature",
    orientation="h",
    error_x="Std",
    text=top_permutation["Importance"].map(
        lambda value: f"{value:.4f}"
    ),
    title="Top 10 Features - Permutation Importance"
)

fig_permutation.update_layout(
    xaxis_title="Decrease in ROC-AUC",
    yaxis_title="Customer Feature",
    height=550,
    showlegend=False
)

fig_permutation.update_traces(
    textposition="outside",
    cliponaxis=False
)

st.plotly_chart(
    fig_permutation,
    use_container_width=True
)

st.subheader("Permutation Importance Ranking")

st.dataframe(
    permutation_df.style.format({
        "Importance": "{:.5f}",
        "Std": "{:.5f}"
    }),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Positive importance means shuffling the feature "
    "reduced ROC-AUC. Values near zero suggest little "
    "measurable contribution under this evaluation."
)


# --------------------------------------------------
# SHAP MODEL EXPLAINABILITY
# --------------------------------------------------

st.divider()

st.subheader("🧠 SHAP Model Explainability")

st.write(
    """
    SHAP (SHapley Additive exPlanations) explains how
    individual customer features influence the model's
    predictions.

    It helps us understand which features push a prediction
    towards customer churn and which push it towards
    customer retention.
    """
)

try:

    with st.spinner("Calculating SHAP values..."):

        X_shap_df, shap_values_yes, shape_base_value = (        calculate_shap_values(
            str(MODEL_PATH),
            str(DATA_PATH),
            MODEL_SIGNATURE,
            DATA_SIGNATURE,
            sample_size=100
        )
                                                        
        )

    st.success(
        f"SHAP analysis completed for "
        f"{len(X_shap_df):,} customers."
    )

    # ----------------------------------------------
    # GLOBAL SHAP FEATURE IMPORTANCE
    # ----------------------------------------------

    st.subheader("Global Feature Importance (SHAP)")

    st.write(
        """
        This chart ranks features by their average absolute
        SHAP values. A higher value means the feature has
        a greater average influence on the model's output.
        """
    )

    shap.summary_plot(
        shap_values_yes,
        X_shap_df,
        plot_type="bar",
        max_display=15,
        show=False
    )

    fig_shap_bar = plt.gcf()

    fig_shap_bar.set_size_inches(10, 7)

    plt.tight_layout()

    st.pyplot(
        fig_shap_bar,
        use_container_width=True
    )

    plt.close(fig_shap_bar)

    # ----------------------------------------------
    # SHAP SUMMARY / BEESWARM
    # ----------------------------------------------

    st.subheader("SHAP Summary - Feature Impact")

    st.write(
        """
        The beeswarm chart shows how individual feature values
        influence the model's churn predictions.

        - Red: Higher feature values.
        - Blue: Lower feature values.
        - Positive SHAP values: Push predictions towards churn.
        - Negative SHAP values: Push predictions towards non-churn.
        """
    )

    shap.summary_plot(
        shap_values_yes,
        X_shap_df,
        max_display=15,
        show=False
    )

    fig_shap_beeswarm = plt.gcf()

    fig_shap_beeswarm.set_size_inches(11, 8)

    plt.tight_layout()

    st.pyplot(
        fig_shap_beeswarm,
        use_container_width=True
    )

    plt.close(fig_shap_beeswarm)
    
    st.divider()
    
    st.subheader("👤 Individual Customer Explanation")
    
    st.write(
    """
    Select a customer from the SHAP analysis sample to understand why the model predicts that they may churn or remain with the company.
    """
    )
    
    # Select a customer using their original test-row index
    customer_indices = X_shap_df.index.tolist()
    
    selected_customer_index = st.selectbox(
        "Select a customer to explain",
        options=customer_indices,
        format_func=lambda index: (
            f"Test customer record {index + 1}"
        )
    )
    
    # Retrieve the original customer data
    selected_customer = x_interpret.loc[
        selected_customer_index
    ]
    
    selected_customer_df = pd.DataFrame(
        [selected_customer],
        columns= x_interpret.columns
    )
    
    # Generate the customer's prediction
    customer_probability = model.predict_proba(
        selected_customer_df
    )[0]
    
    churn_class_index = list(classifier.classes_).index("Yes")
    
    churn_probability = customer_probability[
        churn_class_index
    ]
    
    predicted_class = (
        "Yes" if churn_probability >= 0.30 else "No"
    )
    
    # Display prediction summary
    st.subheader("Customer Prediction")
    
    col1, col2 = st.columns(2)
    
    col1.metric(
        "Churn Probability",
        f"{churn_probability:.2%}"
    )
    
    col2.metric(
        "Predicted Outcome",
        "Likely to Churn"
        if predicted_class == "Yes"
        else "Likely to Stay"
    )
    
    if predicted_class == "Yes":
        st.warning(
           "The model identifies this customer as being "
            "at risk of churn at the 0.30 threshold."
        )
    else:
        st.success(
            "The model predicts that this customer is "
            "unlikely to churn at the 0.30 threshold."
        )
    # CUSTOMER SHAP VALUES
    
    selected_position = customer_indices.index(
        selected_customer_index
    )
    
    customer_shap_values = shap_values_yes[
        selected_position
        ]
    
    customer_transformed_values = X_shap_df.iloc[
        selected_position
    ].values
    
    # Create SHAP explanation object
    customer_explanation = shap.Explanation(
        values=customer_shap_values,
        base_values=shape_base_value,
        data=customer_transformed_values,
        feature_names=X_shap_df.columns.tolist()
    )
    
    # WATERFALL EXPLANATION
    
    st.subheader("Why Did the Model Make This Prediction?")
    
    st.write(
    """
    The waterfall chart shows how individual customer
    characteristics move the model's output away from
    its baseline prediction.
    
    - Red features push the output higher.
    - Blue features push the output lower.
    - The final output is the baseline plus all feature
    contributions.
    """
    )
    
    shap.plots.waterfall(
        customer_explanation,
        max_display=15,
        show=False
    )
    
    fig_waterfall = plt.gcf()
    
    fig_waterfall.set_size_inches(11, 8)
    
    plt.tight_layout()
    
    st.pyplot(
       fig_waterfall,
       use_container_width=True 
    )
    
    plt.close(fig_waterfall)
    
    # TOP POSITIVE AND NEGATIVE CONTRIBUTORS
    
    st.subheader("Top Factors Influencing This Customer")
    
    customer_factors = pd.DataFrame({
        "Feature": X_shap_df.columns,
        "Feature Value": customer_transformed_values,
        "SHAP Value": customer_shap_values
    })
    
    customer_factors["Direction"] = np.where(
        customer_factors["SHAP Value"] > 0,
        "Towards Churn",
        "Towards Non-Churn"
    )
    
    customer_factors["Absolute Impact"] = (
        customer_factors["SHAP Value"].abs()
    )
    
    customer_factors = customer_factors.sort_values(
        "Absolute Impact",
        ascending=False
    )
    
    st.dataframe(
        customer_factors[
            [
                "Feature",
                "Feature Value",
                "SHAP Value",
                "Direction"
            ]
        ].head(10).style.format({
                "Feature Value": "{:.3f}",
                "SHAP Value": "{:.3f}"
            }),
        use_container_width=True,
        hide_index=True
    )
    
    st.caption(
        "SHAP values explain the model output for this "
        "customer. They describe the model's reasoning, "
        "not the actual causes of customer behaviour."
    )
except Exception as e:

    st.error(
        f"SHAP analysis could not be completed: {e}"
    )

    st.info(
        "Check your SHAP installation, model configuration "
        "and feature preprocessing."
    )


# --------------------------------------------------
# BUSINESS INTERPRETATION
# --------------------------------------------------

st.divider()

st.subheader("💡 Business Interpretation")

st.markdown(
    """
    Feature importance helps telecom companies understand
    which customer characteristics the model relies on most
    when predicting churn.

    **How businesses can use these findings:**

    - Identify customer groups that deserve closer attention.
    - Review pricing and contract strategies.
    - Investigate service quality and customer support.
    - Develop targeted customer retention campaigns.
    - Prioritise customer engagement using model insights.
    """
)

st.warning(
    "Important: Feature importance measures how much a feature "
    "contributes to the Random Forest model's predictions. "
    "It does not establish that the feature causes customer churn."
)
