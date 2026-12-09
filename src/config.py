from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

MODEL_DIR = BASE_DIR / "models"
ASSETS_DIR = BASE_DIR / "assets" 

MODEL_PATH = MODEL_DIR / "churn_model.pkl"

APP_NAME = "ChurnIQ"
APP_DESCRIPTION = "Customer Retention Intelligence Platform"
DATA_PATH = RAW_DATA_DIR / "WA_Fn-UseC_-Telco-Customer-Churn.csv"