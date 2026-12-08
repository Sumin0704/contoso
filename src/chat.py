# src/chat.py — terminal chat with the helpdesk agent (handles function calls)
import json
import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv
from openai import BadRequestError
from openai.types.responses.response_input_param import FunctionCallOutput

from functions import FUNCTIONS

load_dotenv()

AGENT = {"agent_reference": {"name": os.environ["FOUNDRY_AGENT_NAME"], "type": "agent_reference"}}


def ask(client, conversation_id, user_input):
    response = client.responses.create(
        conversation=conversation_id,
        input=[{"role": "user", "content": user_input}],
        extra_body=AGENT,
    )
    # Keep going while the model asks for functions to be run
    while True:
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return response.output_text
        outputs = []
        for call in calls:
            args = json.loads(call.arguments)
            print(f"  [calling {call.name}({args})]")
            result = FUNCTIONS[call.name](**args)
            outputs.append(
                FunctionCallOutput(
                    type="function_call_output",
                    call_id=call.call_id,
                    output=json.dumps(result),
                )
            )
        response = client.responses.create(
            conversation=conversation_id, input=outputs, extra_body=AGENT
        )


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
                continue
            if question.lower() == "quit":
                break
            try:
                print(f"Agent: {ask(client, conversation.id, question)}\n")
            except BadRequestError as e:
                print(f"[Blocked by guardrail] {e.message}\n")