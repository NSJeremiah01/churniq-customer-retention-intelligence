# ChurnIQ — Customer Retention Intelligence Platform

**Turn customer data into actionable retention decisions.**

ChurnIQ is an interactive customer churn analysis and retention platform built with Python and Streamlit. It helps businesses understand customer behaviour, identify customers who may leave, assess individual customer risk, and explore practical retention actions.

**Live application:** [Open ChurnIQ](https://churniq-customer-retention-intelligence-zw4afoskqfn6mcoufdcwcc.streamlit.app/)  
**Source code:** [GitHub repository](https://github.com/NSJeremiah01/churniq-customer-retention-intelligence)

---

## Project overview

Customer churn can reduce recurring revenue and increase the cost of acquiring replacement customers. ChurnIQ uses the Telco Customer Churn dataset to demonstrate how customer analytics and machine learning can support earlier identification of churn risk.

The application is organised into **two connected parts**. Each part serves a different workflow and uses the model selected for that purpose:

1. **Quick Tools** — lightweight assessments based on a small set of customer details, powered by Logistic Regression.
2. **Core Customer Retention Platform** — broader customer analysis and retention intelligence, powered by Random Forest.

These are two parts of one application, not separate projects.

## Application structure

### 1. Quick Tools

Quick Tools supports focused assessments when only a few customer details are available. Its simplified models use three inputs:

- Customer tenure
- Contract type
- Monthly charges

The Logistic Regression model was selected for this section because it achieved substantially stronger churn recall, F1-score, and ROC-AUC than the simplified Random Forest model.

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 71.89% | 72.82% |
| Churn precision | 48% | 49% |
| Churn recall | **79%** | 56% |
| Churn F1-score | **60%** | 52% |
| ROC-AUC | **0.823** | 0.7812 |

**Why Logistic Regression?** Random Forest had marginally higher accuracy and precision, but Logistic Regression identified a larger share of customers who actually churned. Its higher recall, F1-score, and ROC-AUC made it the preferred model for quick assessments.

Quick Tools includes:

- **Quick Churn Prediction:** estimates churn probability from tenure, contract type, and monthly charges.
- **Customer Profile Summary:** presents a concise summary of the assessed customer's profile and prediction.
- **Retention Recommendations:** provides suggested retention actions based on the assessment.
- **Visual Prediction Dashboard:** presents the assessment results visually.
- **Customer Assessment Report:** generates a downloadable PDF report containing the assessment and recommendations.

### 2. Core Customer Retention Platform

The Core Customer Retention Platform provides a more complete workflow for analysing customer behaviour, monitoring churn patterns, and supporting retention planning.

Its Random Forest model uses a broader set of customer attributes, including tenure, services, contract information, payment method, and billing details.

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 73% | 71% |
| Churn precision | 50% | 48% |
| Churn recall | 79% | **86%** |
| Churn F1-score | 61% | **62%** |
| ROC-AUC | Not reported in the displayed results | Not reported in the displayed results |

**Why Random Forest?** Random Forest achieved higher churn recall and F1-score in the reported evaluation. This makes it useful for a retention workflow where identifying as many potentially churning customers as possible is an important objective.

The Core Platform includes:

- **Dashboard:** provides an overview of customer numbers, churn distribution, and key business indicators.
- **Customer Analytics:** explores customer characteristics and service patterns.
- **Churn Insights:** examines churn trends and relationships between customer attributes and churn.
- **Predict Churn:** assesses an individual customer using the full feature set.
- **Bulk Prediction:** supports churn scoring for multiple customer records.
- **Retention Strategy:** helps translate churn findings into practical retention actions.
- **Customer Risk Segments:** groups customers according to their predicted churn risk.
- **Model Performance:** presents model evaluation results.
- **Feature Importance:** explores model drivers using built-in feature importance, permutation importance, and SHAP explanations, including individual-customer explanations.

> **Evaluation note:** The displayed Core Platform Logistic Regression results use the model's standard `predict()` output, while the Random Forest results shown use a 0.30 probability threshold. Because the thresholds differ, this is not a strictly like-for-like threshold comparison. The results are reported as produced in the project notebook.

## Dataset

ChurnIQ uses the **Telco Customer Churn** dataset.

- **Records:** 7,043 customers
- **Columns:** 21
- **Target variable:** `Churn`
- **Non-churn customers:** 5,174 (73.46%)
- **Churn customers:** 1,869 (26.54%)

The dataset contains customer demographics, account information, subscribed services, contract details, and billing information.

### Data preparation

The modelling workflow includes:

- Handling blank or whitespace values in `TotalCharges`.
- Preparing categorical and numerical features for modelling.
- Creating a `TenureGroup` feature from customer tenure.
- Splitting the data into training and testing sets using an 80/20 split.
- Using stratification to preserve the target-class distribution.

For the Core Platform model, the notebook reports 5,634 training records and 1,409 testing records.

## Model development

The project compares Logistic Regression and Random Forest models for the two application workflows.

### Quick Tools models

The simplified models use tenure, contract type, and monthly charges. Logistic Regression was selected based on its stronger churn recall, F1-score, and ROC-AUC in the reported test evaluation.

### Core Platform models

The Core Platform uses a wider set of customer features. The selected Random Forest pipeline uses:

- 300 decision trees (`n_estimators=300`)
- Balanced class weights (`class_weight="balanced"`)
- A fixed random state (`random_state=42`)
- A 0.30 probability threshold for the reported Random Forest churn predictions

The lower threshold was used to increase sensitivity to potential churn. It can increase the number of customers flagged for review, so businesses should consider the available retention resources and the cost of false positives when applying predictions.

### Evaluation metrics

The project reports classification metrics that are appropriate for a churn classification task:

- **Accuracy:** proportion of all predictions that are correct.
- **Precision:** proportion of customers predicted to churn who actually churn.
- **Recall:** proportion of actual churners identified by the model.
- **F1-score:** harmonic mean of precision and recall.
- **ROC-AUC:** measures how well the model separates the two classes across classification thresholds.


## Technology stack

- **Language:** Python
- **Application:** Streamlit
- **Data processing:** Pandas, NumPy
- **Machine learning:** Scikit-learn
- **Visualisation:** Plotly, Matplotlib
- **Model interpretation:** SHAP
- **PDF reporting:** ReportLab
- **Development:** Jupyter Notebook, Visual Studio Code
- **Deployment:** Streamlit Community Cloud

## Repository structure

The repository is organised around the Streamlit entry point, application pages, reusable source modules, data, saved models, and the analysis notebook.

```text
customer_churn_intelligence/
├── .streamlit/
├── assets/
├── data/
├── models/
├── notebooks/
│   └── customer_churn_analysis.ipynb
├── pages/
├── src/
├── .gitignore
├── README.md
├── requirements.txt
└── streamlit_app.py
```

The folders `pages/` and `src/` contain the application pages and reusable Python modules. The `notebooks/` folder contains the model development and evaluation workflow.

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/NSJeremiah01/churniq-customer-retention-intelligence.git
cd churniq-customer-retention-intelligence
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the application

```bash
streamlit run streamlit_app.py
```

Streamlit will provide a local URL in the terminal, usually `http://localhost:8501`.

## Business value

ChurnIQ demonstrates how customer data can support retention decisions by helping a business:

- Identify customers who may be at risk of leaving.
- Understand customer and service characteristics associated with churn.
- Prioritise customers for follow-up and retention efforts.
- Review churn patterns across customer segments.
- Turn model outputs into customer-level summaries and reports.

Predictions should be treated as decision-support signals, not guarantees that a customer will churn. Retention teams should validate customer circumstances before taking action.

## Limitations and future improvements

Potential next steps include:

- Evaluating both workflows at clearly documented, comparable probability thresholds.
- Adding threshold tuning based on business costs and retention capacity.
- Monitoring model performance as new customer data becomes available.
- Connecting the platform to live customer or CRM data.
- Tracking the outcomes of retention interventions.
- Adding model monitoring and retraining workflows.

## Author

**Sunday Ndubuisi**  
GitHub: [@NSJeremiah01](https://github.com/NSJeremiah01)

---

*ChurnIQ — Customer Retention Intelligence Platform*
