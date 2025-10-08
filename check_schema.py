import pandas as pd
from sqlalchemy import create_engine
import os
import sys

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

# Now, you can use absolute imports from the project root
from config.settings import DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME, TABLE_NAME

def check_actual_schema():
    """Connects to the DB and prints the exact column names."""
    db_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(db_url)
    
    print(f"--- Checking actual columns for table: '{TABLE_NAME}' ---\n")
    
    try:
        with engine.connect() as connection:
            query = f"SELECT column_name FROM information_schema.columns WHERE table_name = '{TABLE_NAME}';"
            schema_df = pd.read_sql(query, connection)
            
            print("Found the following columns:")
            for col in schema_df['column_name']:
                print(f"- {col}")
                
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    check_actual_schema()