
import streamlit as st

from src.config import APP_NAME, APP_DESCRIPTION



# Page Configuration

st.set_page_config(
    page_title=APP_NAME,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)



# Custom Styling


st.markdown("""
<style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stSidebar"] {
        background-color: #0F172A;
    }

    h1, h2, h3 {
        color: #F1F5F9;
    }

    .main-subtitle {
        color: #94A3B8;
        font-size: 16px;
        margin-top: -12px;
    }

    [data-testid="stMetric"] {
        background-color: #172338;
        border: 1px solid #26364F;
        padding: 18px;
        border-radius: 10px;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    [data-testid="stMetricValue"] {
        color: #F1F5F9;
    }

</style>
""", unsafe_allow_html=True)



# Application Navigation

pages = {

    "OVERVIEW": [

        st.Page(
            "pages/dashboard.py",
            title="Dashboard",
            icon="📊",
            default=True
        ),

        st.Page(
            "pages/customer_analytics.py",
            title="Customer Analytics",
            icon="👥"
        ),

        st.Page(
            "pages/churn_insights.py",
            title="Churn Insights",
            icon="📈"
        ),

    ],

    "CUSTOMER MANAGEMENT": [

        st.Page(
            "pages/predict_churn.py",
            title="Predict Churn",
            icon="🎯"
        ),

        st.Page(
            "pages/bulk_prediction.py",
            title="Bulk Prediction",
            icon="📂"
        ),

        st.Page(
            "pages/retention_strategy.py",
            title="Retention Strategy",
            icon="💡"
        ),

        st.Page(
            "pages/risk_segments.py",
            title="Customer Risk Segments",
            icon="⚠️"
        ),

    ],

    "MODEL INTELLIGENCE": [

        st.Page(
            "pages/model_performance.py",
            title="Model Performance",
            icon="🤖"
        ),

        st.Page(
            "pages/feature_importance.py",
            title="Feature Importance",
            icon="🔍"
        ),

    ],

    "QUICK TOOLS": [

        st.Page(
            "pages/quick_churn_prediction.py",
            title="Quick Churn Prediction",
            icon="⚡"
        ),

        st.Page(
            "pages/customer_profile_summary.py",
            title="Customer Profile Summary",
            icon="👤"
        ),

        st.Page(
            "pages/retention_recommendations.py",
            title="Retention Recommendations",
            icon="💡"
        ),

        st.Page(
            "pages/visual_prediction_dashboard.py",
            title="Visual Prediction Dashboard",
            icon="📊"
        ),

        st.Page(
            "pages/customer_assessment_report.py",
            title="Customer Assessment Report",
            icon="📄"
        ),

    ],

}



# Sidebar Branding


with st.sidebar:

    st.divider()

    st.title("📊 ChurnIQ")

    st.caption("Customer Retention Intelligence")

    st.divider()

    st.caption("Powered by Machine Learning")



# Run Application


pg = st.navigation(
    pages,
    position="sidebar"
)

pg.run()
