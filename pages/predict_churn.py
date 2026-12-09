import streamlit as st
import pandas as pd

from src.predictions import predict_customer

st.title("🎯 Predict Customer Churn")

st.write(
  "Enter the customer's information below to estimate "
  "their likelihood of leaving the telecommunications company."
)

st.info(
  "Complete all fields using the customer's current subscription "
  "and billing information"
)

with st.form("customer_churn_form"):
  st.subheader("1. Customer Demographics")
  
  col1, col2 = st.columns(2)
  
  with col1:
    gender = st.selectbox(
      "Gender",
      ["Female", "Male"]
    )
    
    senior_citizen = st.selectbox(
      "Senior Citizen",
      [0, 1],
      format_func=lambda x: "Yes" if x == 1 else "No"
    )
    
  with col2:
    partner = st.selectbox(
      "Has Partner?",
      ["Yes", "No"]
    )
    
    dependents = st.selectbox(
      "Has Dependents?",
      ["Yes", "No"]
    )
    
  st.divider()
  st.subheader("2. Subscription Information")
  
  col1, col2 = st.columns(2)
  
  with col1:
    tenure = st.slider(
      "Customer Tenure (months)",
      min_value=0,
      max_value=72,
      value=12
    )
    
    contract = st.selectbox(
      "Contract Type",
      ["Month-to-month", "One year", "Two year"]
    )
    
  with col2:
    phone_service = st.selectbox(
      "Phone Service",
      ["Yes", "No"]
    )
    
    multiple_lines = st.selectbox(
      "Multiple Lines",
      ["No", "Yes", "No phone service"]
    )
    
  st.divider()
  st.subheader("3. Internet and Additional Services")
  
  col1, col2 = st.columns(2)
  
  with col1:
    internet_service = st.selectbox(
      "Internet Service",
      ["DSL", "Fiber optic", "No"]
    )
    
    online_security = st.selectbox(
      "Online Security",
      ["Yes", "No", "No internet service"]
    )
    
    online_backup = st.selectbox(
      "Online Backup",
      ["Yes", "No", "No internet service"]
    )
    
    device_protection = st.selectbox(
      "Device Protection",
      ["Yes", "No", "No internet service"]
    )
    
  with col2:
    tech_support = st.selectbox(
      "Tech Support",
      ["Yes", "No", "No internet service"]
    )
    
    streaming_tv = st.selectbox(
      "Streaming TV",
      ["Yes", "No", "No internet service"]
    )
    
    streaming_movies = st.selectbox(
      "Streaming Movies",
      ["Yes", "No", "No internet service"]
    )
    
  st.divider()
  st.subheader("4. Billing and Payment Information")
  
  col1, col2 = st.columns(2)
  
  with col1:
    paperless_billing = st.selectbox(
      "Paperless Billing",
      ["Yes", "No"]
    )
    
    payment_method = st.selectbox(
      "Payment Method",
      [
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)"
      ]
    )
    
  with col2:
    monthly_charges = st.number_input(
      "Monthly Charges ($)",
      min_value=0.0,
      value=70.0,
      step=1.0
    )
    
    total_charges = st.number_input(
      "Total Charge ($)",
      min_value=0.0,
      value=840.0,
      step=10.0
    )
    
  st.divider()
  
  submitted = st.form_submit_button(
    "Predict Customer Churn",
    use_container_width=True
  )
  
if submitted:
  
  customer_data = {
    "gender": gender,
    "SeniorCitizen": senior_citizen,
    "Partner": partner,
    "Dependents": dependents,
    "tenure": tenure,
    "PhoneService": phone_service,
    "MultipleLines": multiple_lines,
    "InternetService": internet_service,
    "OnlineSecurity": online_security,
    "OnlineBackup": online_backup,
    "DeviceProtection": device_protection,
    "TechSupport": tech_support,
    "StreamingTV": streaming_tv,
    "StreamingMovies": streaming_movies,
    "Contract": contract,
    "PaperlessBilling": paperless_billing,
    "PaymentMethod": payment_method,
    "MonthlyCharges": monthly_charges,
    "TotalCharges": total_charges
  }
  
  try:
    result = predict_customer(customer_data)
    
    prediction = result["prediction"]
    churn_probability = float(result["churn_probability"])
    
    customer_result = customer_data.copy()
    
    customer_result["Churn Prediction"] = prediction
    customer_result["Churn Probability"] = churn_probability
    
    customer_result["Risk Segment"] = (
      "High Risk" if churn_probability >= 0.06
      else "Medium Risk" if churn_probability >= 0.3
      else "Low Risk" 
    )
    
    st.session_state["retention_results"] = pd.DataFrame(
      [customer_result]
    )
    
    st.divider()
    st.subheader("Prediction Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
      st.metric(
        "Prediction Churn Probability",
        f"{churn_probability:.1%}"
      )
      
    with col2:
      st.metric(
        "Model Prediction",
        "Likely to Churn" if prediction == "Yes"
        else "Likely to Stay"
      )
      
    st.progress(churn_probability)
    
    if prediction == "Yes":
      st.warning(
        "This customer has been classified likely to churn. "
        "Consider reviewing their subscription and service experience."
      )
    else:
      st.success(
        "This customer has been classified as likely to stay."
      )
      
    st.caption(
      "This is a model prediction, not a guarantee of future customer behaviour."
    )
    
  except Exception as error:
    st.error("The prediction could not be completed.")
    st.exception(error) 