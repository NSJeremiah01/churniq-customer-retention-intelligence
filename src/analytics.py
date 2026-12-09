import pandas as pd
import streamlit as st

from src.config import DATA_PATH

@st.cache_data
def load_customer_data():
  df = pd.read_csv(DATA_PATH)
  return df