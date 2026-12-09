import streamlit as st 
import plotly.graph_objects as go

#Page Configuration

st.set_page_config(
  page_title="Visual Prediction Dashboard",
  page_icon="📊",
  layout="wide"
)

# Retrieve Customer Assessment

assessment = st.session_state.get(
  "quick_churn_assessment"
)

if assessment is None:
  st.title("📊 Visual Prediction Dashboard")
  
  st.info(
    "No customer assessment is available. "
    "please generate a prediction using Quick Churn "
    "Prediction first."
  )
  
  st.stop()
  
  
# Retrieve Customer Information

tenure = assessment["tenure"]
contract = assessment["contract"]
monthly_charges = assessment["monthly_charges"]
annual_charges = assessment["annual_charges"]

churn_probability = assessment["churn_probability"]
prediction = assessment["prediction"]
status = assessment["status"]
risk_level = assessment["risk_level"]

probability_percentage = churn_probability * 100

# Page Hader

st.title("📊 Visual Prediction Dashboard")

st.write(
  """
  Explore the customer's predicted churn probability,
  risk classification and subscription profile through
  interactive visual indicators.
  """
)

st.divider()

# Risk Classification Display

st.subheader("Customer Risk Assessment")

col1, col2, col3 = st.columns(3)

with col1:
  st.metric(
    "Churn Probability",
    f"{probability_percentage:.2f}%"
  )
  
with col2:
  st.metric(
    "Prdiction Outcome",
    status
  )
  
with col3:
  st.metric(
    "Risk Classification",
    risk_level
  )
  
if risk_level == "Low Risk":
  st.success(
    "Low Risk: Th model estimate a relative "
    "Low probability of this customer leaving."
  )
  
elif risk_level == "Medium Risk":
  st.warning(
    "Medium Risk: This customer may require "
    "additional monitoring and engagement."
  )
  
else:
  st.error(
    "High Risk: The model estimates a high "
    "probability of this customeer leaving. "
    "Consider appropriate retntion actions."
  )
  
st.divider()

# Churn Probability Gauge

st.subheader("Churn Probability Gauge")

st.write(
  "The gaugee displays the model's estimated probability "
  "that this customer will leave the company."
)

gauge_colors = {
  "Low Risk": "#16A34A",
  "Medium Risk": "#EAB308",
  "High Risk": "#DC2626"
}

gauge_color = gauge_colors.get(
  risk_level,
  "#3B82F6"
)

fig = go.Figure(
  go.Indicator(
    mode="gauge+number",
    value=probability_percentage,
    number={
      "suffix": "%",
      "font": {"size": 42}
    },
    title={
      "text": "Estimated Churn Probability"
    },
    gauge={
      "axis": {
        "range": [0, 100],
        "ticksuffix": "%"
      },
      "bar": {
        "color": gauge_color,
        "thickness": 0.25
      },
      "bgcolor": "#172338",
      "borderwidth": 1,
      "bordercolor": "#26364F",
      "steps": [
        {
          "range": [0, 30],
          "color": "rgba(22,163,74,0.20)"
        },
        {
          "range": [30, 60],
          "color": "rgba(234,179,8,0.20)"
        },
        {
          "range": [60, 100],
          "color": "rgba(220,38,38,0.20)"
        }
      ],
      "threshold": {
        "line": {
          "color": "white",
          "width": 4
        },
        "thickness": 0.8,
        "value": probability_percentage
      }
    }
  )
)

fig.update_layout(
  height=350,
  margin=dict(
    l=30,
    r=30,
    t=70,
    b=20
  ),
  paper_bgcolor="rgba(0,0,0,0)",
  font={
    "color": "#F1F5F9"
  }
)

st.plotly_chart(
  fig,
  use_container_width=True
)


# Customer Profile Visualisation

st.divider()

st.subheader("Customer Profile Overview")

profile_col1, profile_col2 = st.columns(2)

with profile_col1:
  
  st.metric(
    "Customer Tenure",
    f"{tenure} months"
  ) 
  
  st.metric(
    "Contract Type",
    contract
  )
  
with profile_col2:
  
  st.metric(
    "Monthly Charges",
    f"${monthly_charges:,.2f}"
  )
  
  st.metric(
    "Estimated Annual Charges",
    f"${annual_charges:,.2f}"
  )
  
# Probability Interpretation

st.divider()

st.subheader("Understanding the Prediction")

st.write(
  f"""
  The model estimate a **{probability_percentage:.2f}%**
  probabiity of churn for this customer.
  
  Based on the application's risk classification rules,
  this customer falls into the **{risk_level}** category.
  
  The classification thresholds are:
  """
)

threshold_col1, threshold_col2, threshold_col3 = st.columns(3)

with threshold_col1:
  st.success("Low Risk")
  st.write("Below 30%")
  
with threshold_col2:
  st.warning("Medium Risk")
  st.write("30% to below 60%")
  
with threshold_col3:
  st.error("High Risk")
  st.write("60% and above")
  
st.caption(
  "Important Churn probabiity is the model's estimated "
  "likeklihood of churn, not a guarantee that the customer "
  "Will leave. Rissk categories are based on the application's "
  "chosen threshods."
)