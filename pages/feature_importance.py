

import streamlit as st
import pandas as pd
import plotly.express as px
import joblib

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
   width="stretch"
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
    width="stretch"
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
    width="stretch",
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
    width="stretch"
)

st.subheader("Permutation Importance Ranking")

st.dataframe(
    permutation_df.style.format({
        "Importance": "{:.5f}",
        "Std": "{:.5f}"
    }),
    width="stretch",
    hide_index=True
)

st.caption(
    "Positive importance means shuffling the feature "
    "reduced ROC-AUC. Values near zero suggest little "
    "measurable contribution under this evaluation."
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
