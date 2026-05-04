from dataclasses import dataclass


@dataclass
class RoutedQuery:
    intent: str
    sql: str
    retrieval_query: str
    description: str


def route_question(question: str) -> RoutedQuery:
    """
    Routes a natural language question to a controlled analytical SQL query.

    This router intentionally avoids free-form SQL generation.
    It maps user questions to predefined trusted queries over the Gold layer.
    """
    q = question.lower()

    if any(term in q for term in ["estado", "state", "uf", "região", "region"]):
        return RoutedQuery(
            intent="sales_by_state",
            sql="""
                SELECT
                    state,
                    total_orders,
                    total_revenue,
                    gold_processed_at
                FROM gold_sales_by_state
                ORDER BY total_revenue DESC;
            """,
            retrieval_query=(
                "Revenue by state, geographical revenue distribution, "
                "Gold table gold_sales_by_state, KPI interpretation"
            ),
            description="Revenue and order volume grouped by customer state.",
        )

    if any(term in q for term in ["categoria", "category", "produto", "product"]):
        return RoutedQuery(
            intent="sales_by_category",
            sql="""
                SELECT
                    category,
                    total_orders,
                    total_revenue,
                    gold_processed_at
                FROM gold_sales_by_category
                ORDER BY total_revenue DESC;
            """,
            retrieval_query=(
                "Revenue by category, product category performance, "
                "Gold table gold_sales_by_category, KPI interpretation"
            ),
            description="Revenue and order volume grouped by product category.",
        )

    if any(
        term in q
        for term in [
            "mês",
            "mes",
            "mensal",
            "month",
            "monthly",
            "evolução",
            "evolucao",
            "trend",
            "tendência",
            "tendencia",
        ]
    ):
        return RoutedQuery(
            intent="monthly_revenue",
            sql="""
                SELECT
                    year_month,
                    total_orders,
                    total_revenue,
                    gold_processed_at
                FROM gold_monthly_revenue
                ORDER BY year_month;
            """,
            retrieval_query=(
                "Monthly revenue, revenue trend, month over month analysis, "
                "Gold table gold_monthly_revenue"
            ),
            description="Monthly revenue and completed order volume.",
        )

    if any(
        term in q
        for term in [
            "cliente",
            "customer",
            "clientes",
            "customers",
            "top cliente",
            "maior cliente",
        ]
    ):
        return RoutedQuery(
            intent="customer_revenue",
            sql="""
                SELECT
                    customer_id,
                    customer_name,
                    state,
                    total_orders,
                    total_revenue,
                    gold_processed_at
                FROM gold_customer_revenue
                ORDER BY total_revenue DESC;
            """,
            retrieval_query=(
                "Customer revenue, most valuable customers, "
                "Gold table gold_customer_revenue, customer prioritization"
            ),
            description="Revenue and order volume grouped by customer.",
        )

    if any(
        term in q
        for term in [
            "resumo",
            "summary",
            "executivo",
            "executive",
            "insight",
            "análise geral",
            "analise geral",
            "overview",
        ]
    ):
        return RoutedQuery(
            intent="executive_summary",
            sql="""
                WITH best_state AS (
                    SELECT
                        'Best state' AS metric,
                        state AS dimension,
                        total_orders,
                        total_revenue
                    FROM gold_sales_by_state
                    ORDER BY total_revenue DESC
                    LIMIT 1
                ),
                best_category AS (
                    SELECT
                        'Best category' AS metric,
                        category AS dimension,
                        total_orders,
                        total_revenue
                    FROM gold_sales_by_category
                    ORDER BY total_revenue DESC
                    LIMIT 1
                ),
                best_month AS (
                    SELECT
                        'Best month' AS metric,
                        year_month AS dimension,
                        total_orders,
                        total_revenue
                    FROM gold_monthly_revenue
                    ORDER BY total_revenue DESC
                    LIMIT 1
                ),
                best_customer AS (
                    SELECT
                        'Best customer' AS metric,
                        customer_name AS dimension,
                        total_orders,
                        total_revenue
                    FROM gold_customer_revenue
                    ORDER BY total_revenue DESC
                    LIMIT 1
                )
                SELECT * FROM best_state
                UNION ALL
                SELECT * FROM best_category
                UNION ALL
                SELECT * FROM best_month
                UNION ALL
                SELECT * FROM best_customer;
            """,
            retrieval_query=(
                "Executive summary, best-performing state, category, month, "
                "top customer, Gold layer interpretation and response guidelines"
            ),
            description="Executive summary using the main Gold KPIs.",
        )

    return RoutedQuery(
        intent="default_executive_summary",
        sql="""
            WITH best_state AS (
                SELECT
                    'Best state' AS metric,
                    state AS dimension,
                    total_orders,
                    total_revenue
                FROM gold_sales_by_state
                ORDER BY total_revenue DESC
                LIMIT 1
            ),
            best_category AS (
                SELECT
                    'Best category' AS metric,
                    category AS dimension,
                    total_orders,
                    total_revenue
                FROM gold_sales_by_category
                ORDER BY total_revenue DESC
                LIMIT 1
            ),
            best_month AS (
                SELECT
                    'Best month' AS metric,
                    year_month AS dimension,
                    total_orders,
                    total_revenue
                FROM gold_monthly_revenue
                ORDER BY total_revenue DESC
                LIMIT 1
            ),
            best_customer AS (
                SELECT
                    'Best customer' AS metric,
                    customer_name AS dimension,
                    total_orders,
                    total_revenue
                FROM gold_customer_revenue
                ORDER BY total_revenue DESC
                LIMIT 1
            )
            SELECT * FROM best_state
            UNION ALL
            SELECT * FROM best_category
            UNION ALL
            SELECT * FROM best_month
            UNION ALL
            SELECT * FROM best_customer;
        """,
        retrieval_query=(
            "Agent response guidelines, executive summary, available Gold tables, "
            "business rules and KPI interpretation"
        ),
        description="Default executive summary when the intent is not specific.",
    )