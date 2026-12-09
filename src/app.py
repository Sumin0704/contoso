# src/app.py — Streamlit chat page
import os

import streamlit as st
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

from chat import ask

load_dotenv()


@st.cache_resource
def get_client():
    project = AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=DefaultAzureCredential()
    )
    return project.get_openai_client()


client = get_client()
st.title("Contoso IT Helpdesk")
st.caption("Demo with fictional data. Actions are simulated.")

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = client.conversations.create().id
    st.session_state.messages = []

for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

if prompt := st.chat_input("Ask an IT question"):
    st.chat_message("user").write(prompt)
    with st.spinner("Thinking..."):
        answer = ask(client, st.session_state.conversation_id, prompt)
    st.chat_message("assistant").write(answer)
    st.session_state.messages += [
        {"role": "user", "content": prompt},
        {"role": "assistant", "content": answer},
    ]