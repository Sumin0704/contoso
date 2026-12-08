# src/run_tests.py — asks every test question in a fresh conversation
import json
import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

from chat import ask

load_dotenv()

questions = []
for path in ["eval/questions.jsonl", "eval/my-questions.jsonl"]:
    with open(path, encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            if item.get("test_type", "docs") in ("sharepoint_only", "docs") or "type" in item:
                questions.append(item)

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project,
    project.get_openai_client() as client,
    open("eval/results.md", "w", encoding="utf-8") as out,
):
    out.write("| Question | Expected | Answer | Pass? |\n| --- | --- | --- | --- |\n")
    for item in questions:
        conversation = client.conversations.create()
        answer = ask(client, conversation.id, item["question"]).replace("\n", " ")
        expected = item.get("expected", item.get("explanation", ""))
        out.write(f"| {item['question']} | {expected} | {answer} |  |\n")
        print(f"Done: {item['question']}")