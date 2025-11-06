
from azure.storage.blob import BlobServiceClient
import os
conn = os.environ.get("AZURE_STORAGE_CONNECTION_STRING") or ("DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;")
bs = BlobServiceClient.from_connection_string(conn)
for b in bs.get_container_client('datasets').list_blobs():
    print('-', b.name)
