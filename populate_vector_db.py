import os
import sys
import xarray as xr
import chromadb
from chromadb.utils import embedding_functions
from tqdm import tqdm

# Get the absolute path to the project root directory
# Since this script is now in stage1_ingestion, we go up one directory level
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

# --- Configuration ---
VECTOR_DB_DIR = os.path.join(project_root, "vector_db")
DATA_DIR = os.path.join(project_root, "data")
NETCDF_DIR = os.path.join(DATA_DIR, "netcdf_files")

# Initialize ChromaDB client and collection
client = chromadb.PersistentClient(path=VECTOR_DB_DIR)
collection = client.get_or_create_collection(
    name="argo_metadata",
    embedding_function=embedding_functions.DefaultEmbeddingFunction()
)

def extract_metadata(filepath):
    """
    Opens a single Argo NetCDF file and extracts key metadata.
    Returns a dictionary of metadata.
    """
    print(f"Processing file: {filepath}")
    try:
        with xr.open_dataset(filepath, decode_times=False) as ds:
            platform_number = ds.attrs.get('platform_number', 'unknown')
            station_parameters = ds.attrs.get('station_parameters', 'unknown')
            cycle_number = ds['CYCLE_NUMBER'].values
            
            doc_string = (
                f"Argo float {platform_number} profile {cycle_number}. "
                f"Measures parameters: {', '.join(str(p) for p in station_parameters)}."
            )
            
            return {
                "document": doc_string,
                "metadata": {
                    "source_file": os.path.basename(filepath),
                    "platform_number": str(platform_number),
                    "cycle_number": str(cycle_number)
                }
            }
            
    except Exception as e:
        print(f"Skipping file {os.path.basename(filepath)} due to error: {e}")
        return None

def populate_db():
    """
    Iterates through local NetCDF files, extracts metadata, and populates ChromaDB.
    """
    netcdf_files = [os.path.join(NETCDF_DIR, f) for f in os.listdir(NETCDF_DIR) if f.endswith('.nc')]
    
    print(f"Found {len(netcdf_files)} local files to process.")
    
    documents = []
    metadatas = []
    ids = []

    for i, filepath in enumerate(tqdm(netcdf_files, desc="Parsing files")):
        metadata_dict = extract_metadata(filepath)
        if metadata_dict:
            documents.append(metadata_dict["document"])
            metadatas.append(metadata_dict["metadata"])
            ids.append(f"doc_{i}")

    print(f"\nAdding {len(documents)} documents to ChromaDB...")
    if documents:
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
    
    print(f"✅ ChromaDB has been populated with {collection.count()} entries.")

    if len(documents) != len(netcdf_files):
        print("Note: Some files were skipped due to errors during metadata extraction.")
    
    # Verify the data by performing a test query
    print("\nVerifying data with a test query...")
    result = collection.query(
        query_texts=["Show me any Argo float profile"],
        n_results=1
    )
    print(f"Sample query result:\nDocument: {result['documents'][0]}\nMetadata: {result['metadatas'][0]}")

if __name__ == "__main__":
    populate_db()