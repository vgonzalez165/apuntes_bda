import os
from dotenv import load_dotenv


load_dotenv("../.env")

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_SESSION_TOKEN = os.getenv("AWS_SESSION_TOKEN")
AWS_DEFAULT_REGION = os.getenv("AWS_DEFAULT_REGION", "us-east-1")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
AEMET_API_KEY = os.getenv("AEMET_API_KEY")

AEMET_BASE_URL = "https://opendata.aemet.es/opendata/api/prediccion/especifica/playa"
MAX_PLAYAS = 15

RUTA_PLAYAS_MITECO = "../data/playas.csv"
RUTA_PLAYAS_AEMET = "../data/playas_codigos.csv"

KEY_MITECO = "bronce/catalogos/miteco_playas/v1/playas.csv"
KEY_AEMET_CODIGOS = "bronce/catalogos/aemet_codigos/v1/playas_codigos.csv"
PREFIJO_PREDICCIONES = "bronce/meteorologia/aemet_prediccion_playas"