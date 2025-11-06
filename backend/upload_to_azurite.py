# backend/upload_to_azurite.py
from azure.storage.blob import BlobServiceClient
import os, sys

# Use env var if set; fallback to hardcoded connection string for Azurite
CONNECT_STR = os.environ.get("AZURE_STORAGE_CONNECTION_STRING") or (
    "DefaultEndpointsProtocol=http;"
    "AccountName=devstoreaccount1;"
    "AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/"
    "K1SZFPTOtr/KBHBeksoGMGw==;"
    "BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;"
)

blob_service = BlobServiceClient.from_connection_string(CONNECT_STR)
container_name = "datasets"
container_client = blob_service.get_container_client(container_name)
try:
    container_client.create_container()
    print("Created container:", container_name)
except Exception as e:
    print("Container exists or create failed (likely already exists):", str(e))

local_file = "All_Diets.csv"
if not os.path.exists(local_file):
    print(f"ERROR: {local_file} not found in backend/. Put your dataset there.")
    sys.exit(1)

blob_client = container_client.get_blob_client("All_Diets.csv")
with open(local_file, "rb") as data:
    blob_client.upload_blob(data, overwrite=True)
print("Uploaded All_Diets.csv to Azurite container 'datasets'")
