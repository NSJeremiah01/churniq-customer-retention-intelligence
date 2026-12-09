import streamlit as st
import pandas as pd
import plotly.express as px

from src.analytics import load_customer_data


df = load_customer_data()

st.title("Churn Intelligence")
st.caption(
  "Understand customer churn patterns and identity "
  "retention opportunities."
)

st.divider()

st.subheader("Key Churn Indicators")

overall_churn_rate = (df["Churn"] == "Yes").mean() * 100

def calculate_churn_rate(column):
  return(
    df.groupby(column)["Churn"]
    .apply(lambda x: (x == "Yes").mean() * 100)
    .sort_values(ascending=False)
  )
  
contract_churn = calculate_churn_rate("Contract")
payment_churn = calculate_churn_rate("PaymentMethod")
internet_churn = calculate_churn_rate("InternetService")

highest_contract = contract_churn.idxmax()
highest_payment = payment_churn.idxmax()
highest_internet = internet_churn.idxmax()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
  "Overall Churn Rate",
  f"{overall_churn_rate:.1f}%",
  "-",
  delta_color="off"
)

col2.metric(
  "Highest-Risk Contract",
  highest_contract,
  f"{contract_churn.max():.1f}% churn"
)

col3.metric(
  "Highest-Risk Payment",
  highest_payment,
  f"{payment_churn.max():.1f}% churn"
)

col4.metric(
  "Highest-Risk Internet",
  highest_internet,
  f"{internet_churn.max():.1f}% churn"
)

st.divider()

st.subheader("💳 Churn Rate by Payment Method")

payment_df = (
  payment_churn
  .reset_index(name="Churn Rate")
)

fig = px.bar(
  payment_df,
  x="PaymentMethod",
  y="Churn Rate",
  color="PaymentMethod",
  text_auto=".1f",
  title="Customer Churn Rate Across Payment Methods",
  labels={
    "PaymentMethod": "Payment Method",
    "Churn Rate": "Churn Rate (%)"
  }
)

fig.update_layout(
  yaxis_title="Churn Rate (%)",
  xaxis_title="Payment Method",
  showlegend=False
)

st.plotly_chart(
  fig,
  use_container_width=True
)

st.divider()

st.subheader("🌐 Churn Rate by Internet Service")

internet_df = (
  internet_churn
  .reset_index(name="Churn Rate")
)

fig = px.bar(
  internet_df,
  x="InternetService",
  y="Churn Rate",
  color="InternetService",
  text_auto=".1f",
  title="Customer Churn Rate Across Internet Services",
  labels={
    "InternetService": "Internet Service",
    "Churn Rate": "Churn Rate (%)"
  }
)

fig.update_layout(
  yaxis_title="Churn Rate (%)",
  xaxis_title="Internet Service",
  showlegend=False
)

st.plotly_chart(
  fig,
  use_container_width=True
)