# src/list_vector_stores.py — shows every vector store in the project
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
    current = os.environ.get("VECTOR_STORE_ID")
    for store in client.vector_stores.list():
        marker = "  ← in .env now" if store.id == current else ""
        print(f"{store.id}  |  {store.name}  |  {store.file_counts.completed} files{marker}")