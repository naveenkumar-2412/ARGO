import os
import sys
from sqlalchemy import create_engine

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

from config.settings import DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME

# Create database connection
connection_string = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(connection_string)

# Execute query
from sqlalchemy import text

# Execute query
with engine.connect() as connection:
    result = connection.execute(text('SELECT MAX("PSAL") as max_salinity FROM "argo_data"'))
    max_salinity = result.fetchone()[0]
    print(f"The highest salinity recorded is: {max_salinity}")