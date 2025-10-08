import ftplib
import os

# --- Configuration ---
FTP_HOST = "ftp.ifremer.fr"
FTP_USER = "anonymous"
FTP_PASS = ""
FTP_ROOT_PATH = "/ifremer/argo/dac/"

DATA_DIR = os.path.join("..", "..", "data")
FILE_LIST = os.path.join(DATA_DIR, "indian_ocean_files.txt")
OUTPUT_DIR = os.path.join(DATA_DIR, "netcdf_files")
SAMPLE_SIZE = 20

# --- Main Script Logic ---
def download_sample_netcdf():
    """
    Connects to the FTP server and downloads a small sample of NetCDF files.
    """
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    try:
        with open(FILE_LIST, 'r') as f:
            files_to_download = [line.strip() for line in f.readlines()][:SAMPLE_SIZE]
        print(f"Read {len(files_to_download)} file paths from '{FILE_LIST}'.")
    except FileNotFoundError:
        print(f"ERROR: '{FILE_LIST}' not found. Make sure it's in the project folder.")
        return

    print(f"Connecting to {FTP_HOST}...")
    try:
        ftp = ftplib.FTP(FTP_HOST, user=FTP_USER, passwd=FTP_PASS, timeout=60)
        ftp.cwd(FTP_ROOT_PATH)
        print("Successfully connected to the FTP server.")

        for i, remote_filepath in enumerate(files_to_download):
            filename = os.path.basename(remote_filepath)
            local_filepath = os.path.join(OUTPUT_DIR, filename)
            
            print(f"Downloading [{i+1}/{SAMPLE_SIZE}]: {remote_filepath}")
            
            with open(local_filepath, 'wb') as local_file:
                ftp.retrbinary(f"RETR {remote_filepath}", local_file.write)

        ftp.quit()
        print(f"\nSuccessfully downloaded {SAMPLE_SIZE} sample files to '{OUTPUT_DIR}'.")

    except Exception as e:
        print(f"An error occurred: {e}")

# --- Run the script ---
if __name__ == "__main__":
    download_sample_netcdf()