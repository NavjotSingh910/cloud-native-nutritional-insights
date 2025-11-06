# backend/lambda_function.py
from azure.storage.blob import BlobServiceClient
import pandas as pd, io, json, os, time, subprocess

# connection string (use env var or fallback)
CONNECT_STR = os.environ.get("AZURE_STORAGE_CONNECTION_STRING") or (
    "DefaultEndpointsProtocol=http;"
    "AccountName=devstoreaccount1;"
    "AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/"
    "K1SZFPTOtr/KBHBeksoGMGw==;"
    "BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;"
)

LOCAL_OUTPUT = "../simulated_nosql"    # where simulated NoSQL JSON will be written
BACKEND_OUTPUT = "output"             # data_analysis.py writes here

def download_csv_bytes():
    bs = BlobServiceClient.from_connection_string(CONNECT_STR)
    container = bs.get_container_client('datasets')
    blob = container.get_blob_client('All_Diets.csv')
    data = blob.download_blob().readall()
    return data

def upload_artifact_file(local_path, blob_name):
    bs = BlobServiceClient.from_connection_string(CONNECT_STR)
    container = bs.get_container_client('artifacts')
    try:
        container.create_container()
    except Exception:
        pass
    blob_client = container.get_blob_client(blob_name)
    with open(local_path, 'rb') as fd:
        blob_client.upload_blob(fd, overwrite=True)
    # Azurite serves blobs at this URL
    return f"http://127.0.0.1:10000/devstoreaccount1/artifacts/{blob_name}"

def run_analysis_with_downloaded_csv():
    # write CSV temporarily so data_analysis can read it (or modify data_analysis to accept bytes)
    csv_bytes = download_csv_bytes()
    tmp_csv = "All_Diets_from_azurite.csv"
    with open(tmp_csv, "wb") as f:
        f.write(csv_bytes)
    # copy temporary CSV over the expected name
    os.replace(tmp_csv, "All_Diets.csv")
    # run data_analysis.py which writes backend/output/
    subprocess.run(["python3", "data_analysis.py"], check=True)
    # read results_full.json produced by data_analysis.py
    res_json_path = os.path.join(BACKEND_OUTPUT, "results_full.json")
    with open(res_json_path, "r") as f:
        results = json.load(f)
    return results

def upload_output_artifacts():
    artifacts = []
    for fname in ['avg_macros_bar.png','protein_vs_carbs_scatter.png','correlation_heatmap.png','recipe_distribution_pie.png']:
        local_path = os.path.join(BACKEND_OUTPUT, fname)
        if os.path.exists(local_path):
            url = upload_artifact_file(local_path, fname)
            artifacts.append({'name': fname, 'url': url})
    return artifacts

def main():
    start = time.time()
    print("Starting serverless simulation: downloading CSV from Azurite...")
    results = run_analysis_with_downloaded_csv()
    print("Analysis finished locally, uploading artifacts to Azurite (artifacts container)...")
    artifacts = upload_output_artifacts()
    results['artifacts'] = artifacts
    results['execution_time_seconds'] = round(time.time() - start, 4)
    os.makedirs(LOCAL_OUTPUT, exist_ok=True)
    out_path = os.path.join(LOCAL_OUTPUT, "results.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print("Wrote", out_path)
    if artifacts:
        print("Uploaded artifacts:", artifacts)
    return results

if __name__ == "__main__":
    r = main()
    print(json.dumps(r, indent=2))
