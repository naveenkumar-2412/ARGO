import xarray as xr
import pandas as pd
import os
from tqdm import tqdm

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# --- Configuration ---
NETCDF_DIR = os.path.join(project_root, "data", "netcdf_files")

def parse_all_variables_to_dataframe(filepath):
    """
    Opens a single Argo NetCDF file, extracts all its variables,
    and returns a clean pandas DataFrame.
    """
    try:
        with xr.open_dataset(filepath) as ds:
            df = ds.to_dataframe().reset_index()
            
            df['source_file'] = os.path.basename(filepath)
            df.dropna(subset=['PRES', 'TEMP', 'PSAL'], inplace=True)
            return df
            
    except Exception as e:
        print(f"Skipping file {os.path.basename(filepath)} due to error: {e}")
        return None

# --- Run the script ---
if __name__ == "__main__":
    netcdf_files = [os.path.join(NETCDF_DIR, f) for f in os.listdir(NETCDF_DIR) if f.endswith('.nc')]
    
    all_profiles_list = []

    print(f"Processing {len(netcdf_files)} sample NetCDF files (unfiltered)...")

    for filepath in tqdm(netcdf_files, desc="Parsing files"):
        df = parse_all_variables_to_dataframe(filepath)
        if df is not None:
            all_profiles_list.append(df)

    if all_profiles_list:
        master_df = pd.concat(all_profiles_list, ignore_index=True)

        print("\n--- Processing Complete ---")
        print(f"Successfully combined {len(all_profiles_list)} profiles.")
        print(f"Total measurements in master DataFrame: {len(master_df):,}")
        
        print(f"\nTotal columns extracted: {len(master_df.columns)}")
        print("\n--- Full List of All Column Names ---")
        print(list(master_df.columns))

    else:
        print("No files were successfully processed.")