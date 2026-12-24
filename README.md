# Grove | Agentic workforce assistant

Single-user portfolio demo with fictional data. Use Python 3.12. The compiled React client is included.

## Quick start

Extract the ZIP. Open a terminal inside workforce beside main.py.

    python -m venv .venv

Activate on Windows PowerShell with .\.venv\Scripts\Activate.ps1 or on macOS/Linux with source .venv/bin/activate. Then run

    python -m pip install -r requirements.txt
    python -m uvicorn main:app --reload

Open http://127.0.0.1:8000 or http://127.0.0.1:8000/docs for the interactive API.
The first install needs internet. Default mode runs locally without credentials.

## Demo

1. Ask “When can I work from home?” Expand H03 to check the source.
2. Select AI Engineer and ask “Recommend courses and explain the learning budget.” The planner combines H04 with Mira's missing skills. Expect two courses totaling seven hours.
3. Add a course and reload. SQLite retains the plan. Remove it to reset.
4. Switch to Backend Engineer and ask “Which skills am I missing?” Expect Redis.
5. Ask about the cafeteria menu to demonstrate missing evidence.

## Local generative AI

Install Ollama separately and start its local service. Download models in a terminal.

    ollama pull llama3.2:3b
    ollama pull nomic-embed-text

Stop the Python server. Set these variables in the same terminal before restarting it.

    export CHAT_MODEL=llama3.2:3b
    export EMBED_MODEL=nomic-embed-text

On PowerShell use

    $env:CHAT_MODEL="llama3.2:3b"
    $env:EMBED_MODEL="nomic-embed-text"

Run python -m uvicorn main:app. Each variable works independently. The header shows the configured chat model. Check result notes for fallback messages. The model receives the question and relevant facts on localhost. Review generated claims against excerpts. This integration was tested with mocks, not live weights.

## Architecture and files

- web/main.jsx and web/style.css implement the responsive React client. static/ contains HTML and built JS, CSS and notices. To edit, install Node 22+, run npm ci, edit web/ and run npm run build. Refresh the browser.
- main.py serves the client, validates requests with FastAPI/Pydantic and persists the plan in plan.sqlite3. Delete this generated database with the server stopped to reset.
- workflow.py builds a LangGraph state machine. The planner selects an ordered subset of HR, Talent and Learning. Learning depends on Talent. Explicit role names override the dropdown. Questions are independent.
- HR ranks handbook sections with TF-IDF cosine similarity. Optional dense similarity adds a weighted score for matches above 0.55. The top two results scoring at least 0.14 are eligible. Tune these heuristics against labeled queries before scaling.
- Talent subtracts known skills from role requirements. Learning joins missing skills with courses. These specialists are deterministic Python tools. Optional Ollama chat adds tool selection and retrieval-augmented answer generation. Model output cannot invoke a database write.
- data/catalog.json holds a profile, role requirements, courses [title, skill, hours] and handbook rows [ID, title, aliases, excerpt]. Edit and restart to reindex.
- requirements.txt pins direct Python dependencies. package.json and package-lock.json define the frontend build.

## REST API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /api/context | Load profile, catalog and saved IDs |
| POST | /api/ask | Return route, answer, notes and applicable evidence, gaps and course IDs |
| PUT | /api/plan/rag | Save the rag course once |
| DELETE | /api/plan/rag | Remove that course |

Example POST body

    {"question":"Recommend courses and explain the learning budget.","role":"AI Engineer"}

## Verification

Run python -m unittest -v for test_app.py. Tests use temporary storage and simulate model success and outages. For optional browser testing use a fresh empty demo plan with the default server running and no model variables. Run in another activated terminal

    python -m pip install playwright
    python -m playwright install chromium
    python smoke.py

The browser test adds and removes a course and checks the mobile policy view.

## Scope

All visitors share one demo profile and plan. Keep the server on localhost. It has no login, HR integrations or real course enrollment. Use fictional records only. Before hosting, add authentication, per-user access checks and storage, audit logging, rate limits, data retention controls and retrieval evaluation. The small catalog uses in-memory similarity search.
