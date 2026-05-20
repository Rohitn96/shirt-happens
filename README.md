---
title: Shirt Happens Inventory QA
emoji: 📦
colorFrom: indigo
colorTo: purple
sdk: streamlit
app_file: main.py
python_version: "3.12"
pinned: false
---

# 📦 Shirt Happens: Inventory Q&A

A **text-to-SQL** app: ask plain-English questions about a T-shirt inventory and
get answers. The app writes a SQL query, runs it against the database, and
explains the result — showing you the SQL it used.

> Rebuilt in 2026 from a MySQL/`SQLDatabaseChain` prototype: migrated to current
> LangChain (LCEL), swapped MySQL for a self-contained SQLite database, added a
> read-only safety guard, and removed hardcoded credentials.

![Output 1](Output%201.png)
![Output 2](Output%202.png)

## How it works

```
question ─► LLM writes a SELECT (few-shot prompted with the schema)
        ─► safety check (SELECT-only, single statement)
        ─► run on SQLite ─► LLM phrases the result as an answer
```

## Features

- **Natural-language → SQL** over an inventory database (`t_shirts`, `discounts`).
- **Self-contained** — bundled **SQLite** database, no server or credentials.
- **Safe for public use** — a guard rejects anything but a single read-only
  `SELECT`, so prompt-injected `DROP`/`DELETE` can't run.
- **Transparent** — every answer shows the generated SQL and raw result.
- **Modern stack** — LangChain 1.x LCEL, `gpt-4o-mini`, SQLAlchemy/SQLite.

## Project layout

| File | Purpose |
|------|---------|
| `main.py` | Streamlit UI |
| `sql_helper.py` | Text-to-SQL pipeline + safety guard (unit-tested) |
| `few_shots.py` | Few-shot example queries |
| `build_db.py` | Generates the bundled `shirthappens.db` (seeded, reproducible) |
| `shirthappens.db` | The committed SQLite demo database |
| `reference/schema_mysql.sql` | Original MySQL schema (for reference) |
| `tests/` | Offline unit tests |

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python build_db.py           # creates shirthappens.db
cp .env.example .env         # add your OPENAI_API_KEY
streamlit run main.py
```

## Deploy (Hugging Face Spaces)

1. Create a Space → SDK **Streamlit**, hardware **CPU basic**.
2. Push this repo to the Space's git remote.
3. **Settings → Variables and secrets** → add `OPENAI_API_KEY`.
4. Open the app and ask a question.

(`shirthappens.db` is committed, so nothing needs to be built at deploy time.)

## Tests

```bash
pip install pytest
pytest -q     # offline, no API key required
```

## Notes

- Data is **synthetic** (seeded random generation in `build_db.py`).
- The OpenAI key powers query generation; questions run on **your** key, so set a
  spend limit before sharing a public link.
