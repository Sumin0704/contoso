# Contoso IT Helpdesk Agent

An AI-powered IT helpdesk agent built on **Microsoft Foundry**. It answers employee IT questions from company documents (RAG) and can take actions — reset a password, create a support ticket, check service status — asking for confirmation before anything risky.

Built as hands-on practice for the **Microsoft AI-103: Developing AI Apps and Agents on Azure** certification.

> ⚠️ **All company data in this project is fictional.** "Contoso Corp" is a made-up company used in Microsoft's samples. No real company, employee or system data is used, and the agent's actions call fake functions, not real systems.

---

## What it does

- 💬 **Answers IT questions** using company policy documents, with citations
- 🔧 **Calls functions** to reset passwords, create tickets and check service status
- ✋ **Asks for confirmation** before risky actions (human-in-the-loop)
- 🙅 **Says "I don't know"** when the answer isn't in the documents
- 🛡️ **Blocks unsafe content and prompt injection** using Foundry safety features
- 🔐 **Keyless authentication** with Microsoft Entra ID / managed identity — no API keys in code

---

## Architecture

```
User question
     │
     ▼
┌───────────────────────────┐
│  Foundry Agent            │
│  (system prompt + model)  │
└─────┬───────────────┬─────┘
      │               │
      ▼               ▼
┌────────────┐  ┌─────────────────────────┐
│ File search│  │ Custom functions (fake) │
│ (Contoso   │  │ • reset_password        │
│  docs)     │  │ • create_ticket         │
└────────────┘  │ • check_service_status  │
                └─────────────────────────┘
      │
      ▼
Answer with citations  /  confirmation request  /  "I don't know"
```

**Azure services used**

| Service | Purpose |
|---|---|
| Microsoft Foundry (project + model deployment) | Hosts the model and agent |
| Foundry Agent Service | Runs the agent, tools and conversation threads |
| Azure AI Search *(optional, v2+)* | Vector/hybrid search over documents |
| Microsoft Entra ID + RBAC | Keyless authentication |
| Application Insights *(v5)* | Tracing and monitoring |

---

## Project structure

```
contoso-it-helpdesk-agent/
├── data/
│   ├── sample/                      # From Microsoft foundry-samples (see Data sources)
│   │   ├── remote-work-policy.docx
│   │   ├── security-guidelines.docx
│   │   ├── data-governance-policy.docx
│   │   └── collaboration-standards.docx
│   └── custom/                      # My own fictional Contoso IT docs
├── eval/
│   ├── questions.jsonl              # From Microsoft foundry-samples
│   └── my-questions.jsonl           # My own test questions
├── src/
│   ├── agent.py                     # Creates and runs the agent
│   └── functions.py                 # Fake helpdesk functions
├── .env.example                     # Template for settings (no secrets)
├── .gitignore
├── requirements.txt
├── LICENSE
└── README.md
```

---

## Data sources and attribution

### Microsoft sample data

The four Contoso Corp policy documents and `questions.jsonl` come from Microsoft's official Foundry samples:

- **Repository:** [microsoft-foundry/foundry-samples](https://github.com/microsoft-foundry/foundry-samples)
- **Path:** `samples/python/enterprise-agent-tutorial/1-idea-to-prototype/`
  - `sharepoint-sample-data/*.docx` → copied to `data/sample/`
  - `questions.jsonl` → copied to `eval/`
- **Tutorial:** [Microsoft Foundry developer journey: idea to prototype](https://learn.microsoft.com/azure/foundry/tutorials/developer-journey-idea-to-prototype)
- **License:** MIT License, Copyright (c) 2025 Microsoft Corporation

| File | Content |
|---|---|
| `remote-work-policy.docx` | Remote work eligibility, VPN/MFA requirements, security protocols |
| `security-guidelines.docx` | RBAC, PIM, Key Vault, conditional access, incident response |
| `data-governance-policy.docx` | Data classification levels and storage requirements |
| `collaboration-standards.docx` | Teams/email usage, SharePoint structure, development standards |

**About the test questions:** the original tutorial uses two tools (SharePoint + Microsoft Learn MCP), so its questions fall into three types:

| `test_type` | Count | Used in this project |
|---|---|---|
| `sharepoint_only` | 4 | ✅ Yes — answered from the Contoso documents |
| `mcp_only` | 4 | ⏳ Later — needs a Microsoft Learn / web tool |
| `hybrid` | 4 | ⏳ Later — needs both sources |

### My own additions

Documents in `data/custom/` and questions in `eval/my-questions.jsonl` were written by me for this project, in the same fictional Contoso style, to cover IT helpdesk topics the Microsoft samples don't (password resets, VPN troubleshooting, service desk hours and ticket priorities).

---

## Setup

### Prerequisites

- Azure subscription with a Microsoft Foundry project and a deployed chat model
- Role **Azure AI User** on the Foundry resource (needed for keyless auth)
- Python 3.11+, Azure CLI

### Install

```bash
git clone <this-repo-url>
cd contoso-it-helpdesk-agent

python -m venv .venv
# Windows: .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate

pip install -r requirements.txt
```

### Configure

Copy the template and fill in your values (from the Foundry project Overview page):

```bash
cp .env.example .env
```

```
FOUNDRY_PROJECT_ENDPOINT=https://<resource>.services.ai.azure.com/api/projects/<project>
MODEL_DEPLOYMENT=<your-deployment-name>
```

Sign in (used by `DefaultAzureCredential`):

```bash
az login
```

### Run

```bash
python src/agent.py
```

---

## Example conversations

| You ask | Agent does |
|---|---|
| "Who is eligible for remote work?" | Answers from `remote-work-policy.docx` with citation |
| "Where should I store confidential data?" | Answers from `data-governance-policy.docx` |
| "Is the VPN down?" | Calls `check_service_status("vpn")` |
| "Reset my password" | **Asks for confirmation**, then calls `reset_password` |
| "What's the CEO's salary?" | Says it doesn't have that information |

---

## Security and responsible AI

- **No API keys** — authentication uses Microsoft Entra ID (`DefaultAzureCredential`); managed identity when deployed to Azure
- **Least privilege** — the app identity only has the Azure AI User role
- **Secrets never committed** — `.env` is in `.gitignore`; only `.env.example` is committed
- **Grounded answers** — system prompt restricts answers to the provided documents and requires citations
- **Human-in-the-loop** — risky actions require explicit user confirmation
- **Content safety** — Foundry content filters and prompt shields enabled
- **Fake actions only** — functions return mock data and never touch real systems

---

## Evaluation

Run the test questions and score answers with Foundry evaluators:

| Metric | What it checks |
|---|---|
| Groundedness | Is the answer supported by the documents? |
| Relevance | Does it answer the question asked? |
| Tool call accuracy | Did the agent call the right function with the right parameters? |

Results are recorded in `eval/results.md` after each major change.

---

## Roadmap

- [ ] **v1** — Agent answers from Contoso documents (file search)
- [ ] **v2** — Azure AI Search index with hybrid/vector search
- [ ] **v3** — Custom functions: reset password, create ticket, check status
- [ ] **v4** — Content filters, prompt shields, evaluations
- [ ] **v5** — Web UI on App Service with managed identity + Application Insights
- [ ] **Bonus** — Microsoft Learn tool for `mcp_only` and `hybrid` questions

---

## What I learned (AI-103 skills)

| Exam area | Covered by |
|---|---|
| Plan and manage an Azure AI solution | Foundry setup, deployment, RBAC, managed identity, monitoring |
| Implement generative AI and agentic solutions | Agent, RAG, function calling, human-in-the-loop, evaluation |
| Implement information extraction solutions | Document ingestion and search |

---

## License

- **My code and custom documents:** MIT License (see `LICENSE`)
- **Microsoft sample documents and questions:** MIT License, Copyright (c) 2025 Microsoft Corporation, from [microsoft-foundry/foundry-samples](https://github.com/microsoft-foundry/foundry-samples)

## Disclaimer

This is a personal learning project and is not affiliated with or endorsed by Microsoft. Contoso Corp is a fictional company. Do not use this project with real company data or connect the functions to real systems without proper security review.
