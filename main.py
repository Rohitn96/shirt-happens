"""Shirt Happens - natural-language Q&A over a T-shirt inventory (text-to-SQL).

Run locally:  python build_db.py && streamlit run main.py
Deploy:       Hugging Face Spaces (see README.md)
"""
from __future__ import annotations

import os

import streamlit as st

import sql_helper

st.set_page_config(page_title="Shirt Happens: Inventory Q&A", page_icon="📦")


# --- Secrets / API key (prefer st.secrets, fall back to env) ---------------
def _get_secret(name: str):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.environ.get(name)


_key = _get_secret("OPENAI_API_KEY")
if _key:
    os.environ["OPENAI_API_KEY"] = _key


# --- Header ----------------------------------------------------------------
st.title("📦 Shirt Happens: Inventory Q&A")
st.write(
    "Ask plain-English questions about the T-shirt inventory — the app writes "
    "and runs the SQL for you, then explains the result."
)

if not os.path.exists(sql_helper.DB_PATH):
    st.error("Database not found. Run `python build_db.py` first.")
    st.stop()

if not os.environ.get("OPENAI_API_KEY"):
    st.warning("OPENAI_API_KEY is not set. Add it in Settings → Secrets (or a .env file).")

SAMPLES = [
    "How many black t-shirts do we have in total?",
    "What is the total inventory value for all large size t-shirts?",
    "Which brand has the most stock?",
    "How many Marimekko t-shirts are available per color?",
]

st.caption("Try one of these:")
cols = st.columns(2)
clicked = None
for i, s in enumerate(SAMPLES):
    if cols[i % 2].button(s, use_container_width=True):
        clicked = s

question = st.text_input(
    "Your question:",
    value=clicked or "",
    placeholder="e.g., How many red t-shirts are in stock?",
)

if st.button("Ask", type="primary") and question:
    if not os.environ.get("OPENAI_API_KEY"):
        st.error("Set OPENAI_API_KEY first.")
        st.stop()
    try:
        with st.spinner("Writing SQL and querying the database..."):
            out = sql_helper.answer_question(question)
        st.subheader("Answer")
        st.write(out["answer"])
        with st.expander("🔍 See the SQL and raw result"):
            st.code(out["sql"], language="sql")
            st.text(out["result"] or "(no rows)")
    except ValueError as exc:  # safety guard tripped
        st.error(f"⚠️ {exc}")
    except Exception as exc:  # noqa: BLE001
        st.error(f"Something went wrong: {exc}")

st.markdown("---")
st.caption(
    "Read-only demo over a bundled SQLite database. Only SELECT queries are "
    "executed; the data is synthetic."
)
