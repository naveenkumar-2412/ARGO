import xarray as xr
import pandas as pd
import os
from tqdm import tqdm
from sqlalchemy import create_engine
import sys

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

# Now, you can use absolute imports from the project root
from config.settings import DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME, TABLE_NAME

# --- File Configuration ---
NETCDF_DIR = os.path.join(project_root, "data", "netcdf_files")

def parse_netcdf(filepath):
    """Opens a file, extracts all variables, and returns a DataFrame."""
    try:
        with xr.open_dataset(filepath) as ds:
            df = ds.to_dataframe().reset_index()
            df.dropna(subset=['PRES', 'TEMP', 'PSAL'], inplace=True)
            return df
    except Exception:
        return None

# --- Main script ---
if __name__ == "__main__":
    # --- Part 1: Process all files into a master DataFrame ---
    netcdf_files = [os.path.join(NETCDF_DIR, f) for f in os.listdir(NETCDF_DIR) if f.endswith('.nc')]
    all_profiles_list = []
    print(f"Processing {len(netcdf_files)} sample files...")
    for filepath in tqdm(netcdf_files, desc="Parsing files"):
        df = parse_netcdf(filepath)
        if df is not None:
            all_profiles_list.append(df)

    if not all_profiles_list:
        print("No files processed. Exiting.")
    else:
        master_df = pd.concat(all_profiles_list, ignore_index=True)
        print(f"\nProcessing complete. Master DataFrame has {len(master_df):,} rows and {len(master_df.columns)} columns.")

        # --- Part 2: Connect to PostgreSQL and load the data ---
        print("\nConnecting to the database...")
        try:
            db_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
            engine = create_engine(db_url)

            print(f"Loading {len(master_df):,} rows into the '{TABLE_NAME}' table...")
            master_df.to_sql(
                TABLE_NAME,
                con=engine,
                if_exists='replace',
                index=False,
                chunksize=1000
            )
            print("✅ Data successfully loaded into the PostgreSQL database!")

        except Exception as e:
            print(f"\n❌ An error occurred during the database operation: {e}")
            print("Please check your connection details and ensure the database server is running.")