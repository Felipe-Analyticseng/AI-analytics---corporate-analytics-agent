import pandas as pd
import streamlit as st

from core.agent_engine import ask_agent


st.set_page_config(
    page_title="Agente de Análise Corporativa",
    page_icon="🤖",
    layout="wide",
)


def montar_tabela_comparacao(result: dict) -> pd.DataFrame:
    """
    Monta a tabela de comparação no padrão técnico de avaliação RAG.
    Para uma execução individual no Streamlit, a Taxa de Acerto fica como N/A,
    pois ela só é calculada no benchmark completo em evaluation/rag_experiments.py.
    """
    rag_strategy = result.get("rag_strategy", "não_informado")
    retrieval_collection = result.get("retrieval_collection") or "não_informado"
    retrieval_score = result.get("retrieval_score")

    estrategia_ptbr = {
        "semantic_baseline": "padrão",
        "hyde": "hyde",
    }.get(rag_strategy, rag_strategy)

    score = 0.0
    if retrieval_score is not None:
        try:
            score = round(float(retrieval_score), 2)
        except (TypeError, ValueError):
            score = 0.0

    return pd.DataFrame(
        [
            {
                "Experimento": f"{rag_strategy}_{retrieval_collection}",
                "Estratégia": estrategia_ptbr,
                "Coleção": retrieval_collection,
                "Threshold": 0.70,
                "Count": 4,
                "HyDE": rag_strategy == "hyde",
                "Score": score,
                "Taxa de Acerto": "N/A",
            }
        ]
    )


def montar_tabela_chunks(result: dict) -> pd.DataFrame:
    """
    Monta a tabela técnica dos chunks recuperados sem prévia textual,
    mantendo somente informações objetivas de recuperação.
    """
    diagnostics_df = result.get("retrieval_diagnostics")

    if diagnostics_df is None or diagnostics_df.empty:
        return pd.DataFrame(
            columns=[
                "Ranking",
                "Fonte",
                "Chunk",
                "Score Bruto",
                "Score Normalizado",
            ]
        )

    chunks_df = diagnostics_df.rename(
        columns={
            "rank": "Ranking",
            "source": "Fonte",
            "chunk_id": "Chunk",
            "raw_score": "Score Bruto",
            "normalized_score": "Score Normalizado",
        }
    )

    chunks_df = chunks_df[
        [
            "Ranking",
            "Fonte",
            "Chunk",
            "Score Bruto",
            "Score Normalizado",
        ]
    ].copy()

    chunks_df["Score Bruto"] = chunks_df["Score Bruto"].astype(float).round(4)
    chunks_df["Score Normalizado"] = chunks_df["Score Normalizado"].astype(float).round(4)

    return chunks_df.sort_values("Ranking")


def renderizar_tabela_terminal(titulo: str, df: pd.DataFrame) -> None:
    """
    Renderiza uma tabela em formato parecido com saída de benchmark no terminal.
    """
    st.markdown(f"### {titulo}")

    if df.empty:
        st.info("Nenhum dado disponível para exibição.")
        return

    tabela_markdown = df.to_markdown(index=False)

    bloco = (
        "=" * 100
        + f"\n{titulo.upper()}\n"
        + "=" * 100
        + "\n"
        + tabela_markdown
    )

    st.code(bloco, language="text")


st.title("🤖 Agente de Análise Corporativa")
st.caption(
    "Assistente de análise com inteligência artificial conectado a um pipeline PySpark com Arquitetura Medalhão."
)


with st.sidebar:
    st.header("Configuração")

    st.write("**Projeto integrado**")
    st.write("**Pipeline:** PySpark Medallion Architecture")
    st.write("**Camada:** Gold / Serving Layer")
    st.write("**Banco:** PostgreSQL")
    st.write("**Interface:** Streamlit")
    st.write("**Modo atual:** SQL controlado + RAG: Semântica de Base | HyDE")

    st.divider()

    rag_strategy = st.selectbox(
        "Estratégia RAG",
        options=["semantic_baseline", "hyde"],
        format_func=lambda x: {
            "semantic_baseline": "Baseline Semântico",
            "hyde": "HyDE",
        }.get(x, x),
        help=(
            "Baseline Semântico usa a pergunta original para recuperar contexto. "
            "HyDE gera primeiro um documento hipotético e usa esse documento para melhorar a busca semântica."
        ),
    )

    st.divider()

    st.markdown("### Perguntas sugeridas")

    suggested_questions = [
        "Qual estado teve maior receita?",
        "Qual categoria teve melhor desempenho?",
        "Como foi a evolução mensal da receita?",
        "Quais clientes geraram mais receita?",
        "Faça um resumo executivo da camada Gold.",
    ]

    selected_question = st.selectbox(
        "Escolha uma pergunta de teste",
        options=[""] + suggested_questions,
    )

    st.caption(
        "O agente consulta dados reais das tabelas Gold no PostgreSQL e usa RAG para explicar metodologia, regras e contexto."
    )


if "messages" not in st.session_state:
    st.session_state.messages = []


if "selected_question_buffer" not in st.session_state:
    st.session_state.selected_question_buffer = ""


if selected_question and selected_question != st.session_state.selected_question_buffer:
    st.session_state.selected_question_buffer = selected_question


for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])


typed_question = st.chat_input(
    "Pergunte sobre receita por estado, categoria, evolução mensal, clientes ou resumo executivo."
)


question = typed_question or st.session_state.selected_question_buffer


if question:
    st.session_state.selected_question_buffer = ""

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner(
            "Consultando a camada Gold no PostgreSQL, recuperando contexto RAG e gerando resposta executiva..."
        ):
            result = ask_agent(
                question,
                rag_strategy=rag_strategy,
            )

        if result["success"]:
            st.write(result["response"])

            data = result.get("data")

            if data is not None and not data.empty:
                st.markdown("### Dados consultados")
                st.dataframe(
                    data,
                    use_container_width=True,
                    hide_index=True,
                )

            with st.expander("Ver detalhes técnicos da execução", expanded=False):
                st.markdown("## Detalhes Técnicos da Execução")

                st.markdown("### Intenção identificada")
                st.code(result.get("intent", "Não informado"), language="text")

                st.markdown("### Estratégia RAG utilizada")
                estrategia_exibicao = {
                    "semantic_baseline": "Baseline Semântico",
                    "hyde": "HyDE",
                }.get(result.get("rag_strategy"), result.get("rag_strategy", "Não informado"))

                st.code(estrategia_exibicao, language="text")

                tabela_comparacao = montar_tabela_comparacao(result)
                renderizar_tabela_terminal(
                    titulo="Comparação das Estratégias de Recuperação",
                    df=tabela_comparacao,
                )

                tabela_chunks = montar_tabela_chunks(result)
                renderizar_tabela_terminal(
                    titulo="Diagnóstico dos Chunks Recuperados",
                    df=tabela_chunks,
                )

                st.markdown("### Fontes recuperadas")
                sources = result.get("rag_sources", [])
                if sources:
                    st.write(sources)
                else:
                    st.write("Nenhuma fonte recuperada.")

                st.markdown("### Consulta utilizada na recuperação semântica")
                st.write(result.get("retrieval_query", "Não informado."))

                st.markdown("### SQL executado")
                st.code(
                    result.get("sql", "Nenhum SQL disponível."),
                    language="sql",
                )

                hyde_document = result.get("hyde_document")

                if hyde_document:
                    st.markdown("### Documento hipotético gerado pelo HyDE")
                    st.write(hyde_document)

                st.markdown("### Contexto RAG utilizado")
                context = result.get(
                    "business_context",
                    "Nenhum contexto utilizado.",
                )
                st.write(context)

        else:
            st.error(result["response"])

            with st.expander("Ver detalhes técnicos da execução", expanded=True):
                st.markdown("## Detalhes Técnicos da Execução")

                st.markdown("### Erro técnico")
                st.code(result.get("error", "Erro não informado."), language="text")

                st.markdown("### Intenção identificada")
                st.code(result.get("intent", "Não informado"), language="text")

                tabela_comparacao = montar_tabela_comparacao(result)
                renderizar_tabela_terminal(
                    titulo="Comparação das Estratégias de Recuperação",
                    df=tabela_comparacao,
                )

                tabela_chunks = montar_tabela_chunks(result)
                renderizar_tabela_terminal(
                    titulo="Diagnóstico dos Chunks Recuperados",
                    df=tabela_chunks,
                )

                st.markdown("### SQL que tentou executar")
                st.code(
                    result.get("sql", "Nenhum SQL disponível."),
                    language="sql",
                )

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["response"],
        }
    )