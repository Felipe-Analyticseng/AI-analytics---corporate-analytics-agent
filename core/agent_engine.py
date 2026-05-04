from typing import Any

import pandas as pd

from ai.llm_client import generate_executive_answer
from ai.rag_engine import retrieve_context
from core.database import run_query
from core.query_router import route_question


def dataframe_to_markdown(df: pd.DataFrame) -> str:
    if df.empty:
        return "No records returned from the SQL query."

    return df.to_markdown(index=False)


def ask_agent(
    question: str,
    rag_strategy: str = "semantic_baseline",
) -> dict[str, Any]:
    routed_query = None
    df = pd.DataFrame()
    rag_result: dict[str, Any] = {}

    try:
        routed_query = route_question(question)

        df = run_query(routed_query.sql)
        sql_result = dataframe_to_markdown(df)

        rag_question = (
            f"User question: {question}\n"
            f"Detected intent: {routed_query.intent}\n"
            f"Retrieval query: {routed_query.retrieval_query}"
        )

        rag_result = retrieve_context(
            question=rag_question,
            k=4,
            strategy=rag_strategy,
            intent=routed_query.intent,
        )

        business_context = rag_result.get("context", "")

        response = generate_executive_answer(
            question=question,
            sql_result=sql_result,
            business_context=business_context,
        )

        return {
            "success": True,
            "response": response,
            "data": df,
            "intent": routed_query.intent,
            "sql": routed_query.sql,
            "retrieval_query": rag_result.get("retrieval_query"),
            "business_context": business_context,
            "rag_sources": rag_result.get("sources", []),
            "rag_strategy": rag_strategy,
            "hyde_document": rag_result.get("hyde_document"),

            # Campos técnicos para o Streamlit
            "retrieval_score": rag_result.get("avg_score"),
            "retrieval_collection": rag_result.get("collection"),
            "retrieval_diagnostics": rag_result.get(
                "diagnostics",
                pd.DataFrame(),
            ),

            "error": None,
        }

    except Exception as exc:
        return {
            "success": False,
            "response": (
                "Não foi possível processar sua pergunta. "
                "Verifique a conexão com o banco, o Ollama e o índice RAG."
            ),
            "data": df,
            "intent": routed_query.intent if routed_query else None,
            "sql": routed_query.sql if routed_query else None,
            "retrieval_query": rag_result.get("retrieval_query"),
            "business_context": rag_result.get("context"),
            "rag_sources": rag_result.get("sources", []),
            "rag_strategy": rag_strategy,
            "hyde_document": rag_result.get("hyde_document"),

            # Campos técnicos também no erro
            "retrieval_score": rag_result.get("avg_score"),
            "retrieval_collection": rag_result.get("collection"),
            "retrieval_diagnostics": rag_result.get(
                "diagnostics",
                pd.DataFrame(),
            ),

            "error": str(exc),
        }