import streamlit as st
import pandas as pd
import plotly.express as px

from src.analytics import load_customer_data

st.set_page_config(
  page_title="ChurnIQ | Dashboard",
  page_icon="📊",
  layout="wide"
)

st.markdown("""
<style>
    .stApp{
      background-color: #0B1120;
      color: #F1F5F9;
    }
    [data-testid="stSidebar"] {
      background-color: #111827;
    }
    
    h1, h2, h3 {
      color: #F1F5F9;
    }
    
    .subtitle {
      color: #94A3B8;
      font-size: 16px;
      margin-top: -12px;
    }
    
    [data-testid="stMetric"] {
      background-color: #151f32;
      border: 1px solid #263449;
      padding: 18px;
      border-radius: 12px;
    }
    
    [data-testid="stMetricLabel"] {
      color: #94A3B8;
    }
    
    [data-testid="stMetricValue"] {
      color: #F1F5F9;
    }
    
    .section-title {
      color: #F1F5F9;
      font-size: 20px;
      font-weight: 600;
      margin-top: 20px
    }
    
    .insight-card {
      background-color: #151F32;
      border: 1px solid #263449;
      border-radius: 12px;
      padding: 18px;
      margin-bottom: 10px;
      color: #CBD5E1; 
    }
</style>         
""", unsafe_allow_html=True)

@st.cache_data
def get_data():
  return load_customer_data()

df = get_data().copy()

if df.empty:
  st.error("The customer dataet is empty.")
  st.stop()
  
required_columns = [
  "Churn",
  "MonthlyCharges",
  "Contract",
  "PaymentMethod",
  "InternetService",
  "tenure"
]

missing_columns = [
  col for col in required_columns if col not in df.columns
]

if missing_columns:
  st.error(f"Missing required dataset columns: {missing_columns}")
  st.stop()
  
  
df["MonthlyCharges"] = pd.to_numeric(
  df["MonthlyCharges"], errors="coerce"
)

df["tenure"] = pd.to_numeric(
  df["tenure"], errors="coerce"
)

df["Churn"] = df["Churn"].astype(str).str.strip()

df = df.dropna(subset=["MonthlyCharges", "tenure", "Churn"])

total_customers = len(df)

churned = df[df["Churn"] == "Yes"]
retained = df[df["Churn"] == "No"]

churned_customers = len(churned)
retained_customers = len(retained)

churn_rate = (
  churned_customers / total_customers * 100
  if total_customers else 0
)

retention_rate = (
  retained_customers / total_customers * 100
  if total_customers else 0
)

total_monthly_charges = df["MonthlyCharges"].sum()

historical_churned_charges = churned["MonthlyCharges"].sum()


st.title("ChurnIQ Dashboard")

st.markdown(
  '<p class="subtitle">'
  'Customer Retention Intelligence Platform | '
  'Understand customer behaviour and identify retention opportunities'
  '</p>',
  unsafe_allow_html=True
)

st.divider()


st.markdown('<p class="section-title">Business Performance Overview</p>', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
  st.metric(
    "Total Customers",
    f"{total_customers:,}"
  )
  
with col2:
  st.metric(
    "Churned Customer",
    f"{churned_customers:,}"
  )
  
with col3:
  st.metric(
    "Customer Retention Rate",
    f"{retention_rate:.1f}%"
  )
  
col4, col5, col6 = st.columns(3)

with col4:
  st.metric(
    "Churn Rate",
    f"{churn_rate:.1f}%"
  )
  
with col5:
  st.metric(
    "Monthly Recurring Revenue",
    f"${total_monthly_charges:,.2f}"
  )
  
with col6:
  st.metric(
    "Estimated Monthly Revenue aat Risk",
    f"${historical_churned_charges:,.2f}"
  )
  
st.caption(
  "Revenue at risk represents the monthly charges associated with "
  "customers who have churned in the historical dataset. "
  "It is not aa forecast of future losses. "
)

st.divider()

st.markdown('<p class="section-title">Customer Churn Overview</p>', unsafe_allow_html=True)

chart1, chart2 = st.columns(2)

with chart1:
  churn_summary = pd.DataFrame({
    "Customer Status": ["Churned", "Retained"],
    "Customers": [churned_customers, retained_customers]
  })
  
  fig = px.pie(
    churn_summary,
    names="Customer Status",
    values="Customers",
    hole=0.65,
    color="Customer Status",
    color_discrete_map={
      "Churned": "#F43F5E",
      "Retained": "#14B8A6"
    },
    title="Churned vs Retained Customers"
  )
  
  fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#151F32",
    plot_bgcolor="#151F32",
    font_color="#F1F5F9"
  )
  
  st.plotly_chart(fig, use_container_width=True)
  
with chart2:
  churn_by_contract = (
    df.groupby("Contract")["Churn"]
    .apply(lambda x: (x == "Yes").mean() * 100)
    .reset_index(name="Churn Rate")
  )
  
  fig = px.bar(
    churn_by_contract,
    x="Contract",
    y="Churn Rate",
    color="Churn Rate",
    color_continuous_scale=["#14B8A6", "#F59E0B", "#F43F5E"],
    title="Churn Rate by Contract Type",
    labels={"Churn Rate": "Churn Rate (%)"}
  )
  
  fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#151F32",
    plot_bgcolor="#151F32",
    font_color="#F1F5F9",
    coloraxis_showscale=False
  )
  
  st.plotly_chart(fig, use_container_width=True)
  
st.divider()

st.markdown('<p class="section-title">Customer Behaviour Analysis</p>',
            unsafe_allow_html=True)

chart3, chart4 = st.columns(2)

with chart3:
  churn_by_payment = (
    df.groupby("PaymentMethod")["Churn"]
    .apply(lambda x: (x == "Yes").mean() * 100)
    .reset_index(name="Churn Rate")
    .sort_values("Churn Rate", ascending=False)
  )
  
  fig = px.bar(
    churn_by_payment,
    x="Churn Rate",
    y="PaymentMethod",
    orientation="h",
    title="Churn Rate by Payment Method",
    color="Churn Rate",
    color_continuous_scale="Teal"
  )
  
  fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#151F32",
    plot_bgcolor="#151F32",
    font_color="#F1F5F9",
    coloraxis_showscale= False
  )
  
  st.plotly_chart(fig, use_container_width=True)
  
with chart4:
  churn_by_internet = (
    df.groupby("InternetService")["Churn"]
    .apply(lambda x: (x == "Yes").mean() * 100)
    .reset_index(name="Churn Rate")
  )
  
  fig = px.bar(
    churn_by_internet,
    x="InternetService",
    y="Churn Rate",
    title="Churn Rate by Internet Service",
    color="Churn Rate",
    color_continuous_scale="Teal"
  )
  
  fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#151F32",
    plot_bgcolor="#151F32",
    font_color="#F1F5F9",
    coloraxis_showscale=False
  )
  
  st.plotly_chart(fig, use_container_width=True)
  
  
  
st.divider()

st.markdown('<p class="section-title">Customer Tenure Analysis</p>',
            unsafe_allow_html=True)

tenure_df = df.copy()

tenure_df["Tenure Group"] = pd.cut(
  tenure_df["tenure"],
  bins=[-1, 12, 24, 48, 72],
  labels=[
    "0-12 Months",
    "13-24 Months",
    "25-48 Months",
    "49-72 Months"
  ]
)

tenure_churn = (
  tenure_df.groupby("Tenure Group", observed=False)["Churn"]
  .apply(lambda x: (x == "Yes").mean() * 100)
  .reset_index(name="Churn Rate")
)

fig = px.bar(
  tenure_churn,
  x="Tenure Group",
  y="Churn Rate",
  title="Churn Rate Across Customer Tenure Groups",
  color="Churn Rate",
  color_continuous_scale=["#14B8A6", "#F59E0B", "#F43F5E"]
)

fig.update_layout(
  template="plotly_dark",
  paper_bgcolor="#151F32",
  plot_bgcolor="#151F32",
  font_color="#F1F5F9",
  coloraxis_showscale=False
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

st.markdown('<p class="section-title">Business Intelligence Highlights</p>',
            unsafe_allow_html=True)

highest_contract = churn_by_contract.sort_values(
  "Churn Rate", ascending=False
).iloc[0]

highest_payment = churn_by_payment.iloc[0]

highest_internet = churn_by_internet.sort_values(
  "Churn Rate", ascending=False
).iloc[0]

insight1, insight2, insight3 = st.columns(3)

with insight1:
  st.markdown(
    f"""
    <div class="insight-card">
        <strong>Contract Insight</strong><br><br>
        {highest_contract["Contract"]} has the highest
        observed churn rate at
        <strong>{highest_contract["Churn Rate"]:.1f}%</strong>
    </div>
    """,
    unsafe_allow_html=True
    
  )
  
with insight2:
  st.markdown(
    f"""
    <div class="insight-card">
       <strong>Payment Insight</strong><br><br>
       {highest_payment['PaymentMethod']} has the highest
       observed churn rate at
       <strong>{highest_payment['Churn Rate']:.1f}%</strong>.
    </div>
    """,
    unsafe_allow_html=True
    
  )
  
with insight3:
  st.markdown(
    f"""
    <div class="insight-card">
       <strong>Internet Service Insight</strong><br><br>
       {highest_internet['InternetService']} has the highest
       observed churn rate at
       <strong>{highest_internet['Churn Rate']:.1f}%</strong>.
    </div>
    """,
    unsafe_allow_html=True
    
  )
  
st.caption(
 "Total monthly charges represents the sum of monthly charges "
 "across all customers in the historical dataset. Historical "
 "monthly charges lost to churn represent charges associated "
 "with customers who discontinue their subscriptions. "
 "These figures do not represent current revenue or forecast "
 "future financial losses."
)

st.divider()

st.caption("ChurnIQ | Customer Retention Intelligence Platform")

