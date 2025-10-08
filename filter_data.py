import pandas as pd
import os

# --- Configuration ---
DATA_DIR = os.path.join("..", "..", "data")
CORE_INDEX_FILE = os.path.join(DATA_DIR, "ar_index_global_prof.txt.gz")
BGC_INDEX_FILE = os.path.join(DATA_DIR, "argo_bio-profile_index.txt.gz")
OUTPUT_FILE = os.path.join(DATA_DIR, "indian_ocean_files.txt")

# --- Bounding Box for the Indian Ocean ---
LAT_MIN, LAT_MAX = -50, 30
LON_MIN, LON_MAX = 20, 120

# Column names
PROFILE_COLUMNS = [
    "file", "date", "latitude", "longitude", "ocean",
    "profiler_type", "institution", "date_update"
]
BGC_COLUMNS = [
    "file", "date", "latitude", "longitude", "ocean", "profiler_type",
    "institution", "update_date", "bgc_parameters", "profile_parameters"
]

def clean_and_filter(filepath, columns):
    """Loads, cleans, and filters an index DataFrame for the Indian Ocean."""
    try:
        df = pd.read_csv(
            filepath, compression='gzip', comment='#', header=None,
            names=columns, sep=',', low_memory=False
        )
        
        # Drop the first row which contains the old headers
        df = df.iloc[1:].reset_index(drop=True)
        # Convert latitude and longitude to numeric types for comparison
        df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
        df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')
        df.dropna(subset=['latitude', 'longitude'], inplace=True)

        print(f"Filtering {len(df):,} profiles for the Indian Ocean...")
        indian_ocean_df = df[
            (df['latitude'] >= LAT_MIN) & (df['latitude'] <= LAT_MAX) &
            (df['longitude'] >= LON_MIN) & (df['longitude'] <= LON_MAX)
        ]
        
        count = len(indian_ocean_df)
        print(f"Found {count:,} profiles in the specified region.")
        return indian_ocean_df['file']

    except FileNotFoundError:
        print(f"ERROR: File not found at {filepath}.")
        return None

# --- Run the script ---
if __name__ == "__main__":
    core_files = clean_and_filter(CORE_INDEX_FILE, PROFILE_COLUMNS)
    bgc_files = clean_and_filter(BGC_INDEX_FILE, BGC_COLUMNS)

    if core_files is not None and bgc_files is not None:
        # Combine the lists of files
        all_files = pd.concat([core_files, bgc_files], ignore_index=True)
        # Save the list to a text file
        all_files.to_csv(OUTPUT_FILE, index=False, header=False)
        print(f"\nSuccessfully saved {len(all_files):,} file paths to '{OUTPUT_FILE}'.")