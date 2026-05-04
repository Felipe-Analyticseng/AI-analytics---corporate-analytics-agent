# core/logger.py

from core.database import execute_command


def save_agent_log(
    user_question: str,
    detected_intent: str,
    sql_executed: str,
    response_text: str,
    status: str,
    error_message: str | None = None
):
    execute_command(
        """
        INSERT INTO ai_agent.agent_logs
        (
            user_question,
            detected_intent,
            sql_executed,
            response_text,
            status,
            error_message
        )
        VALUES
        (
            :user_question,
            :detected_intent,
            :sql_executed,
            :response_text,
            :status,
            :error_message
        )
        """,
        {
            "user_question": user_question,
            "detected_intent": detected_intent,
            "sql_executed": sql_executed,
            "response_text": response_text,
            "status": status,
            "error_message": error_message,
        },
    )