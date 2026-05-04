from pathlib import Path

import pandas as pd
import yaml

from ai.rag_engine import retrieve_context, rebuild_rag_index
from core.query_router import route_question


PROJECT_ROOT = Path(__file__).resolve().parents[1]
QUESTIONS_PATH = PROJECT_ROOT / "evaluation" / "questions.yaml"
RESULTS_PATH = PROJECT_ROOT / "evaluation" / "results"
RESULTS_PATH.mkdir(parents=True, exist_ok=True)


COLLECTION_CONFIGS = [
    {
        "name": "recursive_900_150",
        "chunk_size": 900,
        "chunk_overlap": 150,
    },
    {
        "name": "recursive_500_100",
        "chunk_size": 500,
        "chunk_overlap": 100,
    },
    {
        "name": "recursive_256_64",
        "chunk_size": 256,
        "chunk_overlap": 64,
    },
    {
        "name": "token_256_64",
        "chunk_size": 256,
        "chunk_overlap": 64,
    },
]


STRATEGIES = [
    "semantic_baseline",
    "hyde",
]


def load_questions() -> list[dict]:
    with open(QUESTIONS_PATH, "r", encoding="utf-8") as file:
        payload = yaml.safe_load(file)

    return payload["questions"]


def calculate_hits(
    retrieved_sources: list[str],
    expected_sources: list[str],
) -> int:
    return len(set(retrieved_sources).intersection(set(expected_sources)))


def calculate_true_rate(
    retrieved_sources: list[str],
    expected_sources: list[str],
) -> str:
    if not expected_sources:
        return "0/0"

    hits = calculate_hits(
        retrieved_sources=retrieved_sources,
        expected_sources=expected_sources,
    )

    return f"{hits}/{len(expected_sources)}"


def calculate_true_rate_pct(
    retrieved_sources: list[str],
    expected_sources: list[str],
) -> float:
    if not expected_sources:
        return 0.0

    hits = calculate_hits(
        retrieved_sources=retrieved_sources,
        expected_sources=expected_sources,
    )

    return round(hits / len(expected_sources), 4)


def strategy_label(strategy: str) -> str:
    labels = {
        "semantic_baseline": "padrão",
        "hyde": "hyde",
    }

    return labels.get(strategy, strategy)


def run_experiments() -> pd.DataFrame:
    questions = load_questions()
    rows = []

    for collection_config in COLLECTION_CONFIGS:
        rebuild_rag_index(collection_config=collection_config)

        for strategy in STRATEGIES:
            for item in questions:
                question = item["question"]
                expected_sources = item.get("expected_sources", [])
                expected_intent = item.get("expected_intent")

                routed_query = route_question(question)

                result = retrieve_context(
                    question=question,
                    k=5,
                    strategy=strategy,
                    intent=routed_query.intent,
                    collection_config=collection_config,
                )

                retrieved_sources = result["sources"]

                rows.append(
                    {
                        "question_id": item["id"],
                        "question": question,
                        "experiment": f"{strategy}_{collection_config['name']}",
                        "strategy": strategy,
                        "strategy_ptbr": strategy_label(strategy),
                        "collection": collection_config["name"],
                        "threshold": 0.70,
                        "count": 5,
                        "hyde": strategy == "hyde",
                        "score": result["avg_score"],
                        "true_rate": calculate_true_rate(
                            retrieved_sources=retrieved_sources,
                            expected_sources=expected_sources,
                        ),
                        "true_rate_pct": calculate_true_rate_pct(
                            retrieved_sources=retrieved_sources,
                            expected_sources=expected_sources,
                        ),
                        "expected_intent": expected_intent,
                        "detected_intent": routed_query.intent,
                        "intent_match": expected_intent == routed_query.intent,
                        "retrieved_sources": ", ".join(retrieved_sources),
                        "expected_sources": ", ".join(expected_sources),
                    }
                )

    return pd.DataFrame(rows)


def build_summary_table(results_df: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        results_df
        .groupby(
            [
                "experiment",
                "strategy_ptbr",
                "collection",
                "threshold",
                "count",
                "hyde",
            ],
            as_index=False,
        )
        .agg(
            score=("score", "mean"),
            true_rate_pct=("true_rate_pct", "mean"),
            intent_accuracy=("intent_match", "mean"),
        )
    )

    grouped["score"] = grouped["score"].round(2)

    grouped["true_rate_as_fraction"] = grouped["true_rate_pct"].apply(
        lambda value: f"{round(value * 5)}/5"
    )

    summary = grouped.rename(
        columns={
            "experiment": "Experimento",
            "strategy_ptbr": "Estratégia",
            "collection": "Coleção",
            "threshold": "Threshold",
            "count": "Count",
            "hyde": "HyDE",
            "score": "Score",
            "true_rate_as_fraction": "Taxa de Acerto",
        }
    )

    summary = summary[
        [
            "Experimento",
            "Estratégia",
            "Coleção",
            "Threshold",
            "Count",
            "HyDE",
            "Score",
            "Taxa de Acerto",
        ]
    ]

    return summary.sort_values(
        by=["Taxa de Acerto", "Score"],
        ascending=False,
    )


def build_detailed_table(results_df: pd.DataFrame) -> pd.DataFrame:
    detailed = results_df.rename(
        columns={
            "question_id": "ID Pergunta",
            "question": "Pergunta",
            "experiment": "Experimento",
            "strategy_ptbr": "Estratégia",
            "collection": "Coleção",
            "threshold": "Threshold",
            "count": "Count",
            "hyde": "HyDE",
            "score": "Score",
            "true_rate": "Taxa de Acerto",
            "expected_intent": "Intenção Esperada",
            "detected_intent": "Intenção Detectada",
            "intent_match": "Intenção Correta",
            "retrieved_sources": "Fontes Recuperadas",
            "expected_sources": "Fontes Esperadas",
        }
    )

    return detailed[
        [
            "ID Pergunta",
            "Pergunta",
            "Experimento",
            "Estratégia",
            "Coleção",
            "Threshold",
            "Count",
            "HyDE",
            "Score",
            "Taxa de Acerto",
            "Intenção Esperada",
            "Intenção Detectada",
            "Intenção Correta",
            "Fontes Recuperadas",
            "Fontes Esperadas",
        ]
    ]


def main() -> None:
    results_df = run_experiments()
    summary_df = build_summary_table(results_df)
    detailed_df = build_detailed_table(results_df)

    detailed_path = RESULTS_PATH / "rag_experiment_detalhado.csv"
    summary_path = RESULTS_PATH / "rag_experiment_resumo.csv"

    detailed_df.to_csv(detailed_path, index=False, encoding="utf-8-sig")
    summary_df.to_csv(summary_path, index=False, encoding="utf-8-sig")

    print("\n" + "=" * 100)
    print("COMPARAÇÃO DAS ESTRATÉGIAS DE RECUPERAÇÃO")
    print("=" * 100)
    print(summary_df.to_markdown(index=False))

    print("\n" + "=" * 100)
    print("RESULTADOS DETALHADOS")
    print("=" * 100)
    print(detailed_df.to_markdown(index=False))

    print("\nArquivos gerados:")
    print(detailed_path)
    print(summary_path)


if __name__ == "__main__":
    main()