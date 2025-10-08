import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# --- Database and API Configuration ---
DB_USER = "postgres"
DB_PASS = "Naveen%40123"  # Your PostgreSQL password
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "argo_db"
TABLE_NAME = "argo_data"

# Get API key from environment variable
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found in environment variables. Please set it in the .env file.")