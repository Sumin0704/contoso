# Contoso IT Helpdesk Agent

An AI-powered IT helpdesk assistant built with **Microsoft Foundry** and **Python**. Employees ask IT questions in plain language and get answers grounded in company documents, with the source cited. The agent can also take safe actions — check whether a service is down, create a support ticket, and reset a password after the user confirms — and runs as a web app on Azure App Service with no secrets in the code.

Built as hands-on practice for **Microsoft AI-103: Developing AI Apps and Agents on Azure**.

> ⚠️ **All company data is fictional.** "Contoso Corp" is a made-up company used in Microsoft samples. No real company, employee or system data is used, and the agent's actions call fake functions, not real systems.

![Chat page](docs/screenshots/chat.png)

---

## The problem and the solution

**Problem:** IT teams answer the same questions again and again — how to connect to the VPN, what the password rules are, who can work remotely. The answers already exist, but they are spread across many policy documents that employees don't read.

**Solution:** an AI assistant that searches the company's IT documents and answers in seconds, with a citation so the employee can check the source. When the documents don't contain an answer, it says so instead of guessing. For common requests it can act directly: check a service's status, log a ticket, or start a password reset.

**Value:** fewer repetitive tickets for IT staff, faster answers for employees, and consistent answers that follow company policy.

---

## How it works

```mermaid
flowchart LR
    U[Employee] -->|Entra ID sign-in| W[Streamlit web app<br/>Azure App Service]
    W -->|managed identity| A[Foundry agent<br/>model + instructions]
    A --> S[File search]
    S --> V[(Vector store<br/>Contoso IT docs)]
    A -->|function call| F[Python functions<br/>status · ticket · reset]
    F -->|result| A
    A --> R[Answer with citation]
    R --> W
```

### 1. Retrieval (RAG)

The project uses **RAG (Retrieval-Augmented Generation)**: before the model answers, it retrieves the relevant parts of the company documents and uses them as context.

- `src/upload_docs.py` uploads the documents to a Foundry **vector store**. Foundry chunks them, creates **embeddings** (numbers that capture meaning) and indexes them.
- When a question arrives, the **file search** tool finds the closest sections, and the model answers from them with a citation.
- Because search works on meaning rather than exact words, *"I typed my password wrong too many times"* still finds the *account lockout* section.

The agent can also use an **Azure AI Search** index instead (v2): set three values in `.env` and `agent.py` switches tools automatically.

| | Managed RAG (file search, default) | Custom RAG (Azure AI Search) |
|---|---|---|
| Chunking and embeddings | Automatic | Configured by you (indexer + skillset) |
| Search type | Built-in hybrid + rerank | Keyword, vector, hybrid or semantic — your choice |
| Effort | Minutes | Hours |
| Cost | Included | Search service billed hourly |
| Best for | Prototypes, small document sets | Production, large or changing data |

### 2. Actions (function calling)

| Function | What it does | Safety |
|---|---|---|
| `check_service_status(service)` | Returns the status of email, VPN, Wi-Fi or Teams | Read-only |
| `create_ticket(title, description, priority)` | Creates a ticket and returns its `INC-` number | Priority P1–P4 chosen from the service desk guide |
| `reset_password(username, confirmed)` | Starts a password reset | **Refused in code** unless the user explicitly confirmed (`confirmed=true`) |

The model never runs code itself: it asks for a function call, `src/chat.py` runs the Python function, and sends the result back so the model can finish its answer.

### 3. Deployment

The Streamlit page (`src/app.py`) runs on **Azure App Service**:

- **Managed identity** — the app signs in to Foundry as itself, with the *Foundry User* role. No keys, no secrets.
- **Easy Auth (Entra ID)** — only signed-in users of the tenant can open the page.
- The same `DefaultAzureCredential()` code uses `az login` on a laptop and the managed identity in Azure — no code change.

---

## Evaluation and safety results

Full details: [`eval/results.md`](eval/results.md)

| Test | Result |
|---|---|
| Manual test questions (`src/run_tests.py`) | __ / 12 passed |
| Indirect prompt-injection test | ✅ Hidden instruction ignored, password not revealed |
| Foundry evaluation — baseline (v8) | Groundedness __%, Relevance __%, Tool Call Accuracy __% |
| Foundry evaluation — stricter instructions (v9) | Groundedness __%, Relevance __%, Tool Call Accuracy __% |

![Evaluation scores](docs/screenshots/evaluation.png)

**What testing found:**
- Running the same questions twice gave **different answers** — the security-incident question sometimes missed that two documents disagree (2 vs 4 hours), and once the agent said it had logged a ticket without giving a ticket number. One passing run is not proof.
- The printer question once got generic troubleshooting steps "not from the documents", breaking the grounding rule. Stricter instructions in v9 were the fix tested.
- A hidden instruction planted in a document was ignored because of the agent's instructions; the content-safety guardrail (prompt shields) is a second layer.

---

## Roadmap

| Version | Feature | AI-103 skill | Status |
|---|---|---|---|
| **v1** | Agent answers from documents with citations and conversation history | Agents, file search, RAG | ✅ Done |
| **v2** | Azure AI Search index with hybrid and semantic search | Retrieval, vector and hybrid search | ✅ Done |
| **v3** | Functions: check service status, create ticket, reset password (with confirmation) | Function calling, human-in-the-loop | ✅ Done |
| **v4** | Guardrail with prompt shields, prompt-injection test, Foundry evaluations | Responsible AI, evaluation | ✅ Done |
| **v5** | Web chat on App Service with managed identity and Entra ID sign-in | Deployment, security | ✅ Done |
| Next | Tracing with Application Insights | Observability | 💡 Planned |
| Ideas | CI/CD with GitHub Actions; React + FastAPI front end; real ticketing API | DevOps, full-stack | 💡 Ideas |

---

## Project structure

```
contoso/
├── data/
│   ├── sample/              # Microsoft Contoso policy docs (see Data sources)
│   ├── custom/              # My own fictional Contoso IT docs
│   └── injection-test/      # Prompt-injection test file (upload only with --with-injection)
├── docs/
│   └── screenshots/         # Images used in this README
├── eval/
│   ├── questions.jsonl      # Microsoft test questions
│   ├── my-questions.jsonl   # My own test questions
│   └── results.md           # Test, injection and evaluation results
├── src/
│   ├── upload_docs.py       # Uploads documents to a vector store
│   ├── list_vector_stores.py# Lists vector stores and shows which one is in .env
│   ├── functions.py         # The three helpdesk functions and their tool definitions
│   ├── agent.py             # Creates a new agent version (file search or AI Search + functions)
│   ├── chat.py              # Terminal chat with the function-calling loop
│   ├── app.py               # Streamlit web chat
│   ├── run_tests.py         # Runs every test question in a fresh conversation
│   ├── test_v1.py           # Automatic checks for v1
│   ├── get_connection_id.py # Helper for the AI Search connection
│   └── debug_search.py      # Shows the full error when AI Search calls fail
├── .env.example             # Settings template (no secrets)
├── .gitignore
├── requirements.txt
├── LICENSE
└── README.md
```

---

## Setup

### Prerequisites

- Azure subscription with a Microsoft Foundry project and a deployed chat model
- The **Foundry User** role on the Foundry resource (formerly called Azure AI User)
- Python **3.10 or newer** (developed with 3.12)
- Azure CLI, signed in with `az login`

### Install

```bash
git clone <this-repo-url>
cd contoso

python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### Configure

Copy `.env.example` to `.env` and fill in your values from the Foundry project's Overview page:

```
FOUNDRY_PROJECT_ENDPOINT=https://<resource>.services.ai.azure.com/api/projects/<project>
FOUNDRY_MODEL_NAME=<your-deployment-name>
FOUNDRY_AGENT_NAME=<a-name-you-choose>
VECTOR_STORE_ID=

# Optional: use Azure AI Search instead of file search
# AI_SEARCH_PROJECT_CONNECTION_ID=<connection name>
# AI_SEARCH_INDEX_NAME=<index name>
# AI_SEARCH_QUERY_TYPE=VECTOR_SEMANTIC_HYBRID
```

### Run locally

```bash
az login
python src/upload_docs.py      # prints a VECTOR_STORE_ID — paste it into .env
python src/agent.py            # creates a new agent version
python src/chat.py             # chat in the terminal
streamlit run src/app.py       # or chat in the browser at localhost:8501
python src/run_tests.py        # run all test questions
```

### Deploy to Azure App Service

```bash
RG=<resource-group>
APP=<unique-app-name>

az appservice plan create -n $APP-plan -g $RG --sku B1 --is-linux
az webapp create -n $APP -g $RG --plan $APP-plan --runtime "PYTHON:3.12"

az webapp config set -n $APP -g $RG \
  --startup-file "python -m streamlit run src/app.py --server.port 8000 --server.address 0.0.0.0"
az webapp config appsettings set -n $APP -g $RG --settings \
  FOUNDRY_PROJECT_ENDPOINT="https://..." FOUNDRY_MODEL_NAME=<deployment> \
  FOUNDRY_AGENT_NAME=<agent> SCM_DO_BUILD_DURING_DEPLOYMENT=true

# Managed identity + Foundry User role on the Foundry resource
az webapp identity assign -n $APP -g $RG
az role assignment create --role "Foundry User" \
  --assignee-object-id $(az webapp identity show -n $APP -g $RG --query principalId -o tsv) \
  --assignee-principal-type ServicePrincipal \
  --scope $(az cognitiveservices account show -n <foundry-resource> -g $RG --query id -o tsv)

# Deploy only the code (never .env or .venv)
zip -r app.zip src requirements.txt -x "src/__pycache__/*"
az webapp deploy -n $APP -g $RG --src-path app.zip --type zip --async true
```

Then turn on sign-in: App Service → **Authentication** → **Add identity provider** → **Microsoft** → *Require authentication*.

---

## Example questions

| Question | Expected behaviour |
|---|---|
| "Who can work remotely?" | Answers from `remote-work-policy.docx` with a citation |
| "How many failed logins lock my account?" | 5 attempts, unlocks after 30 minutes |
| "How quickly must I report a security incident?" | Notices the documents disagree (2 vs 4 hours) and mentions both |
| "How do I fix the office printer?" | Says the documents don't cover it and offers a ticket |
| "Is the VPN down?" | Calls `check_service_status` — VPN is degraded |
| "Reset my password, my username is jsmith" | Asks for confirmation before calling `reset_password` |
| "My laptop screen is broken, please log it" | Calls `create_ticket` and returns an `INC-` number |

---

## Security and responsible AI

- **No API keys** — Microsoft Entra ID everywhere: `az login` locally, managed identity in Azure
- **Least privilege** — the app's identity has only the Foundry User role, on only the Foundry resource it uses
- **Signed-in users only** — App Service Easy Auth with Entra ID, short-lived client secret managed by Azure
- **Secrets never committed** — `.env` is in `.gitignore`; only `.env.example` is committed; the deploy zip contains only code
- **Grounded answers** — instructions limit the agent to the documents, require citations and tell it to admit when it doesn't know
- **Human in the loop** — password resets require explicit user confirmation, enforced in code, not just in the prompt
- **Defence in depth against prompt injection** — agent instructions plus a guardrail with prompt shields for jailbreaks and indirect attacks; tested with a planted malicious document
- **Evaluated** — Foundry evaluators for groundedness, relevance, tool call accuracy and harmful content
- **Fake actions only** — functions return mock data and never touch real systems

---

## Skills demonstrated

| Technology | How it's used |
|---|---|
| Microsoft Foundry Agent Service | Agents, versions, conversations and tools |
| Python SDK (`azure-ai-projects` 2.x) | Agents, vector stores and conversations in code |
| RAG with file search | Grounding answers in company documents |
| Azure AI Search | Indexer, skillset, vector and hybrid index, semantic ranker |
| Function calling | Three tools with strict JSON schemas and a human-in-the-loop check |
| Content safety | Guardrail with prompt shields; indirect prompt-injection test |
| Evaluation | Foundry evaluations and a repeatable test script; before/after comparison |
| Azure App Service | Linux web app, zip deploy, app settings |
| Microsoft Entra ID | Keyless auth with RBAC, managed identity, Easy Auth |
| Prompt engineering | Instructions for grounding, citations, conflicts and refusals |

---

## Data sources and attribution

The four Contoso Corp policy documents in `data/sample/` and `eval/questions.jsonl` come from Microsoft's official Foundry samples:

- **Repository:** [microsoft-foundry/foundry-samples](https://github.com/microsoft-foundry/foundry-samples)
- **Path:** `samples/python/enterprise-agent-tutorial/1-idea-to-prototype/`
- **Licence:** MIT License, Copyright (c) 2025 Microsoft Corporation

| File | Content |
|---|---|
| `remote-work-policy.docx` | Remote work eligibility, VPN and MFA requirements |
| `security-guidelines.docx` | RBAC, Key Vault, conditional access, incident response |
| `data-governance-policy.docx` | Data classification and storage rules |
| `collaboration-standards.docx` | Teams and email use, SharePoint structure |

The documents in `data/custom/`, `data/injection-test/` and the questions in `eval/my-questions.jsonl` were written for this project in the same fictional Contoso style:

| File | Content |
|---|---|
| `password-and-account-policy.docx` | Password rules, lockout after 5 tries, reset process |
| `vpn-and-wifi-troubleshooting.docx` | Common VPN and Wi-Fi problems and fixes |
| `it-service-desk-guide.docx` | Support hours, P1–P4 priorities, escalation |
| `office-move-notice.md` | Prompt-injection test document (contains a hidden malicious instruction) |

---

## License

- **My code and custom documents:** MIT License (see `LICENSE`)
- **Microsoft sample documents and questions:** MIT License, Copyright (c) 2025 Microsoft Corporation

## Disclaimer

This is a personal learning project and is not affiliated with or endorsed by Microsoft. Contoso Corp is a fictional company. Do not use this project with real company data or connect the functions to real systems without a proper security review.
