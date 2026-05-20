"""Text-to-SQL logic for Shirt Happens (LangChain 1.x, SQLite).

Hand-rolled LCEL pipeline (no deprecated SQLDatabaseChain):
  question -> LLM writes a SELECT -> safety check -> run on SQLite -> LLM phrases answer

Returns the SQL, raw result, and answer so the UI can show all three.
"""
from __future__ import annotations

import os
import re

from langchain_community.utilities import SQLDatabase
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from few_shots import few_shots

HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(HERE, "shirthappens.db")

# ---------------------------------------------------------------------------
# Safety: only allow a single read-only SELECT/CTE statement to execute.
# This makes the public text-to-SQL demo safe from destructive prompts.
# ---------------------------------------------------------------------------
_FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|replace|attach|"
    r"detach|pragma|grant|revoke|vacuum)\b",
    re.IGNORECASE,
)


def is_safe_select(sql: str) -> bool:
    s = sql.strip().rstrip(";").strip()
    if not s:
        return False
    if ";" in s:  # reject multiple statements
        return False
    if not s.lower().startswith(("select", "with")):
        return False
    if _FORBIDDEN.search(s):
        return False
    return True


def clean_sql(raw: str) -> str:
    """Strip markdown fences and 'SQLQuery:' prefixes the model may add."""
    s = raw.strip()
    s = re.sub(r"^```(?:sql)?", "", s, flags=re.IGNORECASE).strip()
    s = re.sub(r"```$", "", s).strip()
    s = re.sub(r"^SQLQuery:\s*", "", s, flags=re.IGNORECASE).strip()
    return s


# ---------------------------------------------------------------------------
# Models / DB
# ---------------------------------------------------------------------------
def get_db() -> SQLDatabase:
    return SQLDatabase.from_uri(f"sqlite:///{DB_PATH}", sample_rows_in_table_info=3)


def get_llm(model: str = "gpt-4o-mini", temperature: float = 0.0):
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model=model, temperature=temperature)


def _format_examples() -> str:
    return "\n\n".join(
        f"Question: {ex['Question']}\nSQLQuery: {ex['SQLQuery']}" for ex in few_shots
    )


SQL_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a SQLite expert. Given a question, write ONE syntactically "
            "correct SQLite SELECT query that answers it.\n"
            "Rules:\n"
            "- Output ONLY the SQL. No prose, no markdown fences.\n"
            "- SELECT only; never modify data.\n"
            "- Use only the tables/columns in the schema.\n"
            "- Add LIMIT 100 unless the question asks for an aggregate/count.\n\n"
            "Schema:\n{schema}\n\nExamples:\n{examples}",
        ),
        ("human", "Question: {question}\nSQLQuery:"),
    ]
)

ANSWER_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Given a user question, the SQL that was run, and its result, write a "
            "concise, friendly answer in plain English. If the result is empty, say "
            "no matching records were found.",
        ),
        (
            "human",
            "Question: {question}\nSQL: {sql}\nResult: {result}\n\nAnswer:",
        ),
    ]
)


def answer_question(question: str, llm=None) -> dict:
    """Run the full pipeline. Returns {sql, result, answer}."""
    db = get_db()
    llm = llm or get_llm()

    sql_chain = SQL_PROMPT | llm | StrOutputParser()
    sql = clean_sql(
        sql_chain.invoke(
            {
                "schema": db.get_table_info(),
                "examples": _format_examples(),
                "question": question,
            }
        )
    )

    if not is_safe_select(sql):
        raise ValueError(f"Refused to run a non-read-only query:\n{sql}")

    result = db.run(sql)

    answer_chain = ANSWER_PROMPT | llm | StrOutputParser()
    answer = answer_chain.invoke({"question": question, "sql": sql, "result": result})

    return {"sql": sql, "result": result, "answer": answer}


if __name__ == "__main__":
    out = answer_question("How many black t-shirts do we have in total?")
    print("SQL:", out["sql"])
    print("Result:", out["result"])
    print("Answer:", out["answer"])
