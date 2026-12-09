import streamlit as st
import pandas as pd
import plotly.express as px

from src.analytics import load_customer_data


st.set_page_config(
  page_title="Customer Analytics | ChurnIQ",
  page_icon="📊",
  layout="wide"
)

df = load_customer_data()


st.title("Customer Analytics")
st.caption(
  "Explore customer demographics, subscriptions, "
  "service usage and customer behaaviour."
)

st.divider()

total_customers = len(df)

churned_customers = df[df["Churn"] == "Yes"]
retained_customers = df[df["Churn"] == "No"]

total_churned = len(churned_customers)
total_retained = len(retained_customers)

churn_rate = (total_churned / total_customers) * 100
retention_rate = (total_retained / total_customers) * 100

total_monthly_revenue = df["MonthlyCharges"].sum()

churned_monthly_revenue = churned_customers["MonthlyCharges"].sum()

st.subheader("Customer Overview")

col1, col2, col3 = st.columns(3)

with col1:
  st.metric(
    "Total Customers",
    f"{total_customers:,}"
  )
  
with col2:
  st.metric(
    "Retained Customers",
    f"{total_retained:,}"
  )
  
with col3:
  st.metric(
    "Churned Customer",
    f"{total_churned:,}"
  )
  
col4, col5, col6 = st.columns(3)

with col4:
  st.metric(
    "Retention Rate",
    f"{retention_rate:.1f}%"
  )
  
with col5:
  st.metric(
    "Churn Rate",
    f"{churn_rate:.1f}%"
  )
  
with col6:
  st.metric(
    "Monthly Revenue Lost to Churn",
    f"${churned_monthly_revenue:,.2f}"
  )
  
st.caption(
  f"Total monthly charges across all customers:"
  f"${total_monthly_revenue:,.2f}. "
  "Revenue lost to churn represents historical monthly "
  "Charges associated with customers who churned, "
  "not aa forecast of future losses"
)

st.divider()
st.subheader("Customer Demographics & Behaviour")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
  
  gender_data = (
    df.groupby("gender")
    .size()
    .reset_index(name="Customers")
  )
  
  fig_gender = px.pie(
    gender_data,
    names="gender",
    values="Customers",
    hole=0.55,
    title="Customer Distribution by Gender"
  )
  
  fig_gender.update_traces(
    textinfo="percent+label",
    textposition="inside"
  )
  
  fig_gender.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    legend_title_text="Gender"
  )
  
  st.plotly_chart(
    fig_gender,
    use_container_width=True
  )
  
  with chart_col2:
    
    contract_data = (
      df.groupby("Contract")
      .agg(
        Total_Customers=("Churn", "count"),
        Churned_Customers=(
          "Churn",
          lambda x: (x == "Yes").sum()
        )
      )
      .reset_index()
    )
    
    contract_data["Churn_Rate"] = (
      contract_data["Churned_Customers"]
      / contract_data["Total_Customers"]
      * 100
    )
    
    fig_contract = px.bar(
      contract_data,
      x="Contract",
      y="Churn_Rate",
      text="Churn_Rate",
      title="Churn Rate by Contract Type",
      labels={
        "Contract": "Contract Type",
        "Churn_Rate": "Churn Rate (%)"
      }
    )
    
    fig_contract.update_traces(
      texttemplate="%{text:.1f}%",
      textposition="outside"
    )
    
    fig_contract.update_layout(
      template="plotly_dark",
      paper_bgcolor="rgba(0,0,0,0)",
      plot_bgcolor="rgba(0,0,0,0)",
      yaxis_title="Churn Rate (%)",
      xaxis_title="Contract Type"
    )
    
    st.plotly_chart(
      fig_contract,
      use_container_width=True
    )
    
    
st.divider()

fig_tenure = px.histogram(
  df,
  x="tenure",
  color="Churn",
  nbins=30,
  barmode="overlay",
  title="Customer Tenure Distribution",
  labels={
    "tenure": "Tenure (Months)",
    "count": "Number of Customers"
  }
)

fig_tenure.update_layout(
  template="plotly_dark",
  paper_bgcolor="rgba(0,0,0,0)",
  plot_bgcolor="rgba(0,0,0,0)",
  xaxis_title="Customer Tenure (Months)",
  yaxis_title="Number of Customers",
  legend_title_text="Churn Status"
)

st.plotly_chart(
  fig_tenure,
  use_container_width=True
)

st.divider()
st.subheader("Subscription & Payment Analysis")

def calculate_churn_rate(column):
  
  result = (
    df.groupby(column)
    .agg(
      Total_Customers=("Churn", "count"),
      Churned_Customers=(
        "Churn",
        lambda x: (x == "Yes").sum()
      )
    )
    .reset_index()
  )
  
  result["Churn_Rate"] = (
    result["Churned_Customers"]
    / result["Total_Customers"]
    * 100
  )
  
  return result


service_col1, service_col2 = st.columns(2)


with service_col1:
  
  internet_data = calculate_churn_rate("InternetService")
  
  fig_internet = px.bar(
    internet_data,
    x="InternetService",
    y="Churn_Rate",
    text="Churn_Rate",
    title="Churn Rate by Internet Service",
    labels={
      "InternetService": "Internet Service",
      "Churn_Rate": "Churn Rate (%)"
    }
  )
  
  fig_internet.update_traces(
    texttemplate="%{text:.1f}%",
    textposition="outside"
  )
  
  fig_internet.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    showlegend=False
  )
  
  st.plotly_chart(
    fig_internet,
    use_container_width=True
  )
  
  
with service_col2:
  
  payment_data = calculate_churn_rate("PaymentMethod")
  
  fig_payment = px.bar(
    payment_data,
    x="PaymentMethod",
    y="Churn_Rate",
    text="Churn_Rate",
    title="Churn Rate by Payment Method",
    labels={
      "PaymentMethod": "Payment Method",
      "Churn_Rate": "Churn Rate (%)"
    }
  )
  
  fig_payment.update_traces(
    texttemplate="%{text:.1f}%",
    textposition="outside"
  )
  
  fig_payment.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    showlegend=False,
    xaxis_tickangle=-20
  )
  
  st.plotly_chart(
    fig_payment,
    use_container_width=True
  )
  
  
billing_data = calculate_churn_rate("PaperlessBilling")

fig_billing = px.bar(
  billing_data,
  x="PaperlessBilling",
  y="Churn_Rate",
  text="Churn_Rate",
  title="Churn Rate by Paperless Billing",
  labels={
    "PaperlessBilling": "Paperless Billing",
    "Churn_Rate": "Churn Rate (%)"
  }
)

fig_billing.update_traces(
  texttemplate="%{text:.1f}%",
  textposition="outside"
)

fig_billing.update_layout(
  template="plotly_dark",
  paper_bgcolor="rgba(0,0,0,0)",
  plot_bgcolor="rgba(0,0,0,0)",
  showlegend=False
)

st.plotly_chart(
  fig_billing,
  use_container_width=True
)



phone_data = (
  df.groupby("PhoneService")
  .size()
  .reset_index(name="Customers")
)

fig_phone = px.pie(
  phone_data,
  names="PhoneService",
  values="Customers",
  hole=0.55,
  title="Customer Distribution by Phone Service"
)

fig_phone.update_traces(
  textinfo="percent+label"
)

fig_phone.update_layout(
  template="plotly_dark",
  paper_bgcolor="rgba(0,0,0,0)",
  plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(
  fig_phone,
  use_container_width=True
)
    