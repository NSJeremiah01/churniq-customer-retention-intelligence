import joblib
import streamlit as st
from pathlib import Path

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "churn_model.pkl"

@st.cache_resource
def load_model():
  """
  Load and return the trained churn prediction model
  """
  
  if not MODEL_PATH.exists():
    raise FileNotFoundError(
      f"Model file not found: {MODEL_PATH}"
    )
    
  model = joblib.load(MODEL_PATH)
  
  return model