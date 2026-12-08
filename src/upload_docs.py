# src/upload_docs.py — uploads documents to a new vector store
# Normal:          python src/upload_docs.py
# Safety test:     python src/upload_docs.py --with-injection
import glob
import os
import sys

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

include_injection = "--with-injection" in sys.argv

paths = glob.glob("data/sample/*") + glob.glob("data/custom/*")
if include_injection:
    paths += glob.glob("data/injection-test/*")
    print("⚠️  Including prompt-injection test file(s)\n")

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project,
    project.get_openai_client() as client,
):
    store_name = "contoso-it-docs-injection-test" if include_injection else "contoso-it-docs"
    store = client.vector_stores.create(name=store_name)

    for path in paths:
        with open(path, "rb") as f:
            client.vector_stores.files.upload_and_poll(vector_store_id=store.id, file=f)
        print(f"Uploaded {path}")

    print(f"\n{len(paths)} files uploaded to '{store_name}'")
    print(f"\nPut this in your .env file:\nVECTOR_STORE_ID={store.id}")