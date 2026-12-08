# src/debug_search.py — shows the full error from a failing tool call
import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv
from openai import BadRequestError

load_dotenv()

AGENT = {"agent_reference": {"name": os.environ["FOUNDRY_AGENT_NAME"], "type": "agent_reference"}}

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project,
    project.get_openai_client() as client,
):
    conversation = client.conversations.create()
    try:
        response = client.responses.create(
            conversation=conversation.id,
            input=[{"role": "user", "content": "Who can work remotely?"}],
            extra_body=AGENT,
        )
        print("Worked:", response.output_text)
    except BadRequestError as e:
        print("Status:", e.status_code)
        print("Full error body:\n", e.response.text)