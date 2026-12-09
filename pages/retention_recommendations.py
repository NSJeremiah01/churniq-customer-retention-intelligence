import streamlit as st

st.set_page_config(
  page_title="Retention Recommendations",
  page_icon="💡",
  layout="wide"
)

# Page Header

st.title("💡 Retention Recommendations")

st.write(
  """
  Generate practical customeer retention suggestions
  using the predicted churn risk and contract type.
  """
)

st.divider()

#Retrieve Customer Assessment

assessment = st.session_state.get(
  "quick_churn_assessment"
)

if assessment is None:
  st.info(
    "No customer asseessment is available. "
    "Please complete a prediction using Quick Churn "
    "Prediction first."
  )
  
  st.stop()

risk_level = assessment["risk_level"]
contract = assessment["contract"]
churn_probability = assessment["churn_probability"]

# Customer Risk Summary

st.subheader("Customer Risk Overview")

col1, col2, col3 = st.columns(3)

with col1:
  st.metric(
    "Churn Probability",
    f"{churn_probability:.2%}"
  )
  
with col2:
  st.metric(
    "Risk Classification",
    risk_level
  )
  
with col3:
  st.metric(
    "Contract Type",
    contract
  )
  
# Generate Retention Recommendations

recommendations = []

# High Risk Recommendations

if risk_level == "High Risk":
  
  recommendations.extend([
    {
      "title": "Prioritise Customer Engagement",
      "description": (
        "Contact the customer to understand their "
        "current experience and any reasons they "
        "may be considering leaving."
      )
    },
    {
      "title": "Review Service Satisfaction",
      "description":(
        "Investigate possible service quality, "
        "billing or support concerns before "
        "proposing a retention offer."
      )
    }
  ])
  
  if contract == "Month-to-month":
    
    recommendations.append({
      "title": "Considering a Contract Incentive",
      "description": (
        "Explain the benefits of longer-term "
        "contracts and consider an appropriate "
        "incentive if the customer is interested."
      )
    })
    
  else:
      recommendations.append({
        "title": "Review Long-Term Customer Experience",
        "description": (
          "Investigate unresolved srvice or billing "
          "issues and reinforce the valuee of the "
          "existing long-term subscription."
        )
      })
      
# Medium Risk Recommendations

elif risk_level == "Meedium Risk":
  
  recommendations.extend([
    {
      "title": "Monitor Customer Satisfaction",
      "description": (
        "Maintain regular communication and "
        "identify any emerging concerns."
      )
    },
    {
      "title": "Highlight Customer Benefits",
      "description": (
        "Remind the customer of relevant services, "
        "features and benefits included in their plan."
      )
    }
  ])
  
  if contract == "Month-to-month":
    
    recommendations.append({
      "title": "Explain Longer-Term Contract Benefits",
      "description": (
        "Present suitable annual contract options "
        "and explain any available pricing benefits."
      )
    })
    
  else:
    
    recommendations.append({
      "title": "Encourage Continue Engagement",
      "description": (
        "Review the customer's current subscription "
        "and identify opportunities to improve "
        "their experience."
      )
    })
    
# Low Risk Recommendations

else:
  
  recommendations.extend([
    {
      "title": "Maintain Service Quality",
      "description": (
        "Continue providing reliable service and "
        "responsive customer support."
      )
    },
    {
      "title": "Encourage Customer Loyalty",
      "description": (
        "Consider suitable loyalty benefits and "
        "opportunities to strengthen the relationship."
      )
    },
    {
      "title": "Monitor Customer Experience",
      "description": (
        "Continue monitoring customer feedback "
        "and address concerns when they arise."
      )
    }
  ])
  
# Display Recommendations

st.divider()

st.subheader("Recommendation Retention Actions")

st.write(
  f"Based on the customer's **{risk_level.lower()}** "
  f"classification and **{contract}** contract."
)

for index, recommendations in enumerate(
  recommendations, start=1
):
  
  with st.container(border=True):
    
    st.markdown(
      f"**{index}. {recommendations['title']}**"
    )
    
    st.write(
      recommendations["description"]
    )
    
# Important Note

st.divider()

st.caption(
  "These recommendations are rule-based suggestions "
  "generated from the model's predicted risk level and "
  "customer contract type. They should be reviewed "
  "alongsidee actual customer feedback and busineess context."
) 
    
    