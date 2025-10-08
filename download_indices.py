import ftplib
import os

# --- Configuration ---
FTP_HOST = "ftp.ifremer.fr"
FTP_USER = "anonymous"
FTP_PASS = "" 
FTP_PATH = "/ifremer/argo/"
OUTPUT_DIR = os.path.join("..", "..", "data")  # Navigate up to the data directory

# --- Files to Download ---
FILES_TO_DOWNLOAD = [
    "ar_index_global_prof.txt.gz",
    "argo_bio-profile_index.txt.gz",
]

# --- Main Script Logic ---
def download_index_files():
    """
    Connects to the Argo FTP server and downloads the specified index files.
    """
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    print(f"Connecting to {FTP_HOST}...")
    try:
        ftp = ftplib.FTP(FTP_HOST, user=FTP_USER, passwd=FTP_PASS, timeout=30)
        ftp.cwd(FTP_PATH)
        print("Successfully connected and changed directory.")

        for filename in FILES_TO_DOWNLOAD:
            local_filepath = os.path.join(OUTPUT_DIR, filename)
            print(f"Downloading {filename} to {local_filepath}...")
            
            with open(local_filepath, 'wb') as local_file:
                ftp.retrbinary(f"RETR {filename}", local_file.write)
            
            print(f"Successfully downloaded {filename}.")

        ftp.quit()
        print("\nAll files downloaded. FTP connection closed.")

    except Exception as e:
        print(f"An error occurred: {e}")

# --- Run the script ---
if __name__ == "__main__":
    download_index_files()