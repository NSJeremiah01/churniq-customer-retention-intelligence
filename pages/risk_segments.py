import streamlit as st
import pandas as pd
import plotly.express as px


st.title("⚠️ Customer Risk Segment")

st.write(
  "Explore customer distribution across churn-risk levels "
  "and identify customers requiring attention"
)

if "retention_results" not in st.session_state:
  
  st.info(
    "No customer prediction results are available yet. "
    "Visit Predict Churn or Bulk Prediction first."
  )
  
  st.stop()
  
df = st.session_state["retention_results"].copy()

if df.empty:
  
  st.info("No customer records are available.")
  
  st.stop()
  
required_columns = [
  "Churn Probability",
  "MonthlyCharges",
  "tenure"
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

df = df.dropna(
  subset=[
    "Churn Probability",
    "MonthlyCharges",
    "tenure"
  ]
)

if df.empty:
  
  st.warning("No valid customer records remain for analysis.")
  
  st.stop()
  
if not df["Churn Probability"].between(0, 1).all():
  
  st.error("Churn probabilities must be between 0 and 1.")
  
  st.stop()
  
df["Risk Segment"] = pd.cut(
  df["Churn Probability"],
  bins=[-0.001, 0.3, 0.6, 1.0],
  labels=[
    "Low Risk",
    "Medium Risk",
    "High Risk"
  ],
  include_lowest=True
)

st.subheader("📊 Risk Segment Overview")

risk_counts = (
  df["Risk Segment"]
  .value_counts()
  .reindex(
    ["Low Risk", "Medium Risk", "High Risk"],
    fill_value=0
  )
)

total_customers = len(df)

risk_percentages = (
  risk_counts / total_customers * 100
)

col1, col2, col3 = st.columns(3)

with col1:
  
  st.metric(
    "Low Risk Customers",
    f"{risk_counts['Low Risk']:,}",
    f"{risk_percentages['Low Risk']:.1f}%"
  )
  
with col2:
  
  st.metric(
    "Medium Risk Customers",
    f"{risk_counts['Medium Risk']:,}",
    f"{risk_percentages['Medium Risk']:.1f}%"
  )
  
with col3:
  
  st.metric(
    "High Risk Customers",
    f"{risk_counts['High Risk']:,}",
    f"{risk_percentages['High Risk']:.1f}%"
  )
  
st.divider()

st.subheader("📈 Customer Risk Distribution")

risk_chart_data = pd.DataFrame({
  "Risk Segment": risk_counts.index,
  "Customers": risk_counts.values
})

fig = px.pie(
  risk_chart_data,
  names="Risk Segment",
  values="Customers",
  hole=0.55,
  title="Customer Distribution by Risk Level",
  color="Risk Segment",
  color_discrete_map={
    "Low Risk": "#16A34A",
    "Medium Risk": "#F59E0B",
    "High Risk": "#DC2626"
  }
)

fig.update_traces(
  textinfo="label+percent",
  hovertemplate=(
    "%{label}<br>"
    "Customers: %{value:,}<br>"
    "Share: %{percent}<extra></extra>"
  )
)

fig.update_layout(
  template="plotly_dark",
  legend_title="Risk Category"
)

st.plotly_chart(
  fig,
  use_container_width=True
)


# --------------------------------------------------
# CUSTOMER CHARACTERISTICS BY RISK
# --------------------------------------------------

st.divider()

st.subheader("🔍 Customer Characteristics by Risk")

grouped = df.groupby(
    "Risk Segment",
    observed=False
)

# Calculate average customer characteristics
comparison = grouped[
    [
        "tenure",
        "MonthlyCharges",
        "Churn Probability"
    ]
].mean().reset_index()

# Calculate the number of customers in each segment
customer_counts = grouped.size().values

comparison.insert(
    1,
    "Customers",
    customer_counts
)

# Rename columns for better presentation
comparison = comparison.rename(
    columns={
        "tenure": "Average Tenure",
        "MonthlyCharges": "Average Monthly Charges",
        "Churn Probability": "Average Churn Probability"
    }
)

st.dataframe(
    comparison,
    use_container_width=True
)


st.divider()

st.subheader("🎯 Explore Customers by Risk Level")

selected_risk = st.selectbox(
  "Select Risk Category",
  [
    "All Customers",
    "Low Risk",
    "Medium Risk",
    "High Risk"
  ]
)

if selected_risk == "All Customers":
  
  filtered_customers = df.copy()
  
else:
  
  filtered_customers = df[
    df["Risk Segment"] == selected_risk
  ].copy()
  
st.write(
  f"Customers found: **{len(filtered_customers):,}**"
)

st.dataframe(
  filtered_customers,
  use_container_width=True
)


# --------------------------------------------------
# DOWNLOAD CUSTOMER REPORTS
# --------------------------------------------------

st.divider()

st.subheader("📥 Export Customer Reports")

# Prepare customer groups
low_risk_customers = df[
    df["Risk Segment"] == "Low Risk"
].copy()

medium_risk_customers = df[
    df["Risk Segment"] == "Medium Risk"
].copy()

high_risk_customers = df[
    df["Risk Segment"] == "High Risk"
].copy()

all_customers = df.copy()

# Create four download columns
col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric("All Customers", len(all_customers))

    st.download_button(
        label="⬇️ Download All",
        data=all_customers.to_csv(index=False).encode("utf-8"),
        file_name="all_customer_risk_report.csv",
        mime="text/csv",
        use_container_width=True
    )

with col2:

    st.metric("Low Risk", len(low_risk_customers))

    st.download_button(
        label="⬇️ Download Low",
        data=low_risk_customers.to_csv(index=False).encode("utf-8"),
        file_name="low_risk_customers.csv",
        mime="text/csv",
        use_container_width=True
    )

with col3:

    st.metric("Medium Risk", len(medium_risk_customers))

    st.download_button(
        label="⬇️ Download Medium",
        data=medium_risk_customers.to_csv(index=False).encode("utf-8"),
        file_name="medium_risk_customers.csv",
        mime="text/csv",
        use_container_width=True
    )

with col4:

    st.metric("High Risk", len(high_risk_customers))

    st.download_button(
        label="⬇️ Download High",
        data=high_risk_customers.to_csv(index=False).encode("utf-8"),
        file_name="high_risk_customers.csv",
        mime="text/csv",
        use_container_width=True
    )
