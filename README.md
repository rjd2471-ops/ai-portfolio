# Rajveer Dukiya: AI Portfolio

A portfolio website with an AI assistant and a private dashboard for updating content without editing code.

**Live site:** https://rajveer-ai-portfolio.vercel.app/

## What you can do
- **Visitors:** view projects and a live résumé, and ask the AI about my work.
- **Me:** log in to add, edit or delete content and upload files.

## How it works
```mermaid
flowchart LR
    V[Visitor] --> W[Website]
    W --> A[Server: FastAPI]
    A --> D[(Database: Supabase)]
    A --> G[Gemini AI]
    W -->|login| S[Supabase Auth]
```
The **website** is what you see. The **server** fetches information and checks permissions. The **database** stores it.

## How admin login works
```mermaid
sequenceDiagram
    participant Me
    participant Auth as Supabase Auth
    participant API as Server
    participant DB as Database
    Me->>Auth: Email and password
    Auth-->>Me: Temporary pass (token)
    Me->>API: Request with token
    API->>Auth: Is this token valid?
    API->>API: Is it the owner's email?
    API->>DB: Make the change
    API-->>Me: Done
```

## Security
| Protection | Why it matters |
|---|---|
| Server checks every admin request | Finding the admin page isn't enough |
| Only one email is allowed | Other accounts are refused |
| Secret keys stay on the server | Visitors can't read them |
| Private files use a private bucket | Links expire after 60 seconds |
| Upload type and size checks | Blocks unexpected files |
| Row level security | Blocks direct database access from browsers |
| Chat rate limit | Reduces abuse of the AI quota |

## Project files
| Path | Job |
|---|---|
| `frontend/` | Pages, styles and browser code |
| `frontend/assets/js/main.js` | Loads and shows public content |
| `frontend/assets/js/admin.js`, `manage.js` | Login and editing |
| `frontend/assets/js/resume.js` | Builds the live résumé |
| `features/` | One folder per feature of the server |
| `features/admin/` | Protected endpoints |
| `features/ai_assistant/` | Chatbot |
| `portfolio/main.py` | Starts the server |

## Run locally
```bash
pip install -r requirements.txt
PYTHONPATH=. uvicorn main:app --app-dir portfolio
python -m http.server 5500 -d frontend
```
Run the last two in separate terminals. A `.env` file with your own keys is required.

## Limitations
The assistant can make mistakes, and free hosting may be slow on the first visit.
