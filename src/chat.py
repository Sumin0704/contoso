# src/chat.py — terminal chat
import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

AGENT = {"agent_reference": {"name": os.environ["FOUNDRY_AGENT_NAME"], "type": "agent_reference"}}


def ask(client, conversation_id, user_input):
    response = client.responses.create(
        conversation=conversation_id, input=user_input, extra_body=AGENT
    )
    return response.output_text


if __name__ == "__main__":
    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project,
        project.get_openai_client() as client,
    ):
        conversation = client.conversations.create()
        print("Contoso IT Helpdesk (type 'quit' to exit)\n")
        while (question := input("You: Who can work remotely?")).lower() != "quit":
            print(f"Agent: {ask(client, conversation.id, question)}\n")