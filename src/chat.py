# src/chat.py — terminal chat with the helpdesk agent
import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

AGENT = {"agent_reference": {"name": os.environ["FOUNDRY_AGENT_NAME"], "type": "agent_reference"}}


def ask(client, conversation_id, user_input):
    response = client.responses.create(
        conversation=conversation_id,
        input=[{"role": "user", "content": user_input}],
        extra_body=AGENT,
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
        while True:
            question = input("You: ").strip()
            if not question:
                continue                      # ignore empty lines
            if question.lower() == "quit":
                break
            print(f"Agent: {ask(client, conversation.id, question)}\n")