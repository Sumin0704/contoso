import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

CONNECTION_NAME = "helpdesksearchbasic4hsuve"   # ← the name shown in Connected resources

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project,
):
    connection = project.connections.get(CONNECTION_NAME)
    print(f"AI_SEARCH_PROJECT_CONNECTION_ID={connection.id}")