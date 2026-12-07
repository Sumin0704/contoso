# src/upload_docs.py — run once, and again whenever documents change
import glob
import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project,
    project.get_openai_client() as client,
):
    store = client.vector_stores.create(name="contoso-it-docs")
    paths = glob.glob("data/sample/*") + glob.glob("data/custom/*")
    for path in paths:
        with open(path, "rb") as f:
            client.vector_stores.files.upload_and_poll(vector_store_id=store.id, file=f)
        print(f"Uploaded {path}")

    print(f"\nAdd this line to your .env file:\nVECTOR_STORE_ID={store.id}")