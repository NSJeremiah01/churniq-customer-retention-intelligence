import  streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from pathlib import Path
from sklearn.metrics import (
  accuracy_score,
  precision_score,
  recall_score,
  f1_score,
  confusion_matrix,
  roc_auc_score,
  average_precision_score,
  roc_curve,
  precision_recall_curve
)

BASE_DIR = Path(__file__).resolve().parents[1]

evaluation_path = (
  BASE_DIR / "data" / "processed"
  / "random_forest_evaluation.csv"
)

st.title("📊 Model Performance")
st.caption(
  "Evaluate the Random Forest model, "
  "examine classification performance "
  "and explore probability thresholds."
)

if not evaluation_path.exists():
  st.error("Evaluation results file could not be found.")
  st.stop()
  
evaluation_results = pd.read_csv(evaluation_path)

required_columns = [
  "Actual Churn",
  "Churn Probability"
]

if not all(
  column in evaluation_results.columns
  for column in required_columns
):
  st.error("The evaluation file is missing required columns. ")
  st.stop()
  
st.success(
  f"Evaluation data loaded successfully: "
  f"{len(evaluation_results):,} test records."
)

st.divider()
st.header("📊 Random Forest Model Evaluation")

st.caption(
  "Evaluation how well the Random Forest model predicts"
  "customer churn using the held-out test dataset."
)

y_true = (
  evaluation_results["Actual Churn"]
  .astype(str)
  .str.strip()
)

churn_prob = pd.to_numeric(
  evaluation_results["Churn Probability"],
  errors="coerce"
)

valid_mask = (
  y_true.isin(["Yes", "No"])
  & churn_prob.notna()
)

y_true = y_true[valid_mask].reset_index(drop=True)
churn_prob = churn_prob[valid_mask].reset_index(drop=True)

y_true_binary = (y_true == "Yes").astype(int)

st.subheader("🎚️ Prediction Threshold")

st.write(
  "Adjust the probability threshold to control how the model "
  "classifies customer as likely to churn."
)

threshold = st.slider(
  "Churn Probability Threshold",
  min_value=0.10,
  max_value=0.90,
  value=0.30,
  step=0.05,
  format="%.2f"
)

st.info(
  f"Customer with a churn probability of **{threshold:.0%} "
  "or higher** are classified as likely to churn."
)

y_pred = np.where(churn_prob >= threshold, "Yes", "No")

accuracy = accuracy_score(y_true, y_pred)

precision = precision_score(
  y_true,
  y_pred,
  pos_label="Yes",
  zero_division=0
)

recall = recall_score(
  y_true,
  y_pred,
  pos_label="Yes",
  zero_division=0
)

f1 = f1_score(
  y_true,
  y_pred,
  pos_label="Yes",
  zero_division=0
)

st.subheader("Classification Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Accuracy", f"{accuracy:.2%}")
col2.metric("Precision", f"{precision:.2%}")
col3.metric("Recall", f"{recall:.2%}")
col4.metric("F1-score", f"{f1:.2%}")

st.subheader("Confusion Matrix")

cm = confusion_matrix(
  y_true,
  y_pred,
  labels=["No", "Yes"]
)

fig_cm = go.Figure(
  data=go.Heatmap(
    z=cm,
    x=["Predicted: No", "Predicted: Yes"],
    y=["Actual: No", "Actual: Yes"],
    colorscale="Blues",
    text=cm,
    texttemplate="%{text}",
    showscale=False
  )
)

fig_cm.update_layout(
  title="Actual vs Predicted Customer Churn",
  xaxis_title="Predicted Class",
  yaxis_title="Actual Class",
  height=450
)

st.plotly_chart(fig_cm, use_container_width=True)

st.caption(
  "True Negatives: correctly predicted non-churners. "
  "False Positives: non-churners incorrectly flagged. "
  "False Ngatives: churners the model missed. "
  "True Posiitves: correctly identified chruners."
)

st.subheader("ROC Curve")

if len(np.unique(y_true_binary)) == 2:
  
  fpr, tpr, _=roc_curve(
    y_true_binary,
    churn_prob
  )
  
  roc_auc = roc_auc_score(
    y_true_binary,
    churn_prob
  )
  
  fig_roc = go.Figure()
  
  fig_roc.add_trace(
    go.Scatter(
      x=fpr,
      y=tpr,
      mode="lines",
      name=f"Random Forest (AUC = {roc_auc:.3f})"
    )
  )
  
  fig_roc.add_trace(
    go.Scatter(
      x=[0, 1],
      y=[0, 1],
      mode="lines",
      name="Random Classifier",
      line=dict(dash="dash")
    )
  )
  
  fig_roc.update_layout(
    title="Receiver Operating Characteristic (ROC)",
    xaxis_title= "False Positive Rate",
    yaxis_title="True Positive Rate",
    height=450
  )
  
  st.plotly_chart(fig_roc, use_container_width=True)
  
  st.subheader("Precision-Recall Curve")
  
  pr_precision, pr_recall, _=precision_recall_curve(
    y_true_binary,
    churn_prob
  )
  
  pr_auc = average_precision_score(
    y_true_binary,
    churn_prob
  )
  
  fig_pr = go.Figure()
  
  fig_pr.add_trace(
    go.Scatter(
      x=pr_recall,
      y=pr_precision,
      mode="lines",
      name=f"Random Forest (AP = {pr_auc:.3f})"
    )
  )
  
  fig_pr.update_layout(
    title="Precision-Recall Curve",
    xaxis_title="Recall",
    yaxis_title="Precision",
    height=450
  )
  
  st.plotly_chart(fig_pr, use_container_width=True)
  
  col1, col2 = st.columns(2)
  col1.metric("ROC-AUC", f"{roc_auc:.3f}")
  col2.metric("PR-AUC (Average Precision)", f"{pr_auc:.3f}")
  
else:
  st.warning(
    "ROC and Precision-Recall curves require both "
    "churn classes in the evaluation data."
  )
  
st.subheader("💡 Understanding the Threshold")

st.markdown(
  """
  - **Lower threshold:** Isentifies more potential churners, but may incorrectly flag more customers.
  - **Higher threshold:** Reduces false alarms, but may miss more customers who are likely to churn.
  - **Recall:** Measures how many actual churners the model successfuly identifies.
  - **Precision:** Measures how many customers flagged as churners actually churned.
  """
)

st.info(
  "ChurnIQ uses 0.30 as its default prediction threshold "
  "to prioritise identifying more potential churners. "
  "The threshold on this page changes the evaluation view; "
  "it does not change the deployed predicition function."
) 

st.divider()

st.header("📡 Live Prediction Monitoring")

st.caption(
  "Monitor customer predictions generated through "
  "the Bulk Customer Churn Prediction page."
)

bulk_results = st.session_state.get("bulk_results")

if bulk_results is None or bulk_results.empty:
  
  st.info(
    "No bulk predicition results are currently available. "
    "Upload a customer CSV and generate predicitions "
    "through the Bulk Prediction page."
  )
  
else:
  
  live_df = bulk_results.copy()
  
  total_customers = len(live_df)
  
  predicted_churners = (
    live_df["Churn Prediction"] == "Yes"
  ).sum()
  
  predicted_churn_rate = (
    predicted_churners / total_customers
  )
  
  average_churn_probability = (
    live_df["Churn Probability"].mean()
  )
  
  expected_monthly_revenue_at_risk = (
    live_df["MonthlyCharges"]
    * live_df["Churn Probability"]
  ).sum()
  
  col1, col2 = st.columns(2)
  
  col1.metric(
    "Customers Analysed",
    f"{total_customers:,}"
  )
  
  col2.metric(
    "Predicted Churners",
    f"{predicted_churners:,}"
  )
  
  col3, col4 = st.columns(2)
  
  col3.metric(
    "Predicted Churn Rate",
    f"{predicted_churn_rate:.1%}"
  )
  
  col4.metric(
    "Average Churn Probability",
    f"{average_churn_probability:.1%}"
  )
  
  st.metric(
    "Expected Monthly Revenue at Risk",
    f"${expected_monthly_revenue_at_risk:,.2f}"
  )
  
  st.subheader("Customer Risk Distribution")
  
  risk_counts = (
    live_df["Risk Segment"]
    .value_counts()
    .reindex(
      ["Low Risk", "Medium Risk", "High Risk"],
      fill_value=0
    )
  )
  
  risk_df = risk_counts.reset_index()
  
  risk_df.columns = [
    "Risk Segment",
    "Customers"
  ]
  
  fig = px.pie(
    risk_df,
    names="Risk Segment",
    values="Customers",
    hole=0.55,
    title="Live Customer Risk Distribution"
  )
  
  st.plotly_chart(
    fig,
    use_container_width=True
  )