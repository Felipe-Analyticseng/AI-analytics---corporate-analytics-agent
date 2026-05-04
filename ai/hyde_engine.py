from langchain_core.prompts import ChatPromptTemplate

from ai.llm_client import get_llm


def generate_hypothetical_document(question: str, intent: str | None = None) -> str:
    """
    Gera um documento hipotético para recuperação via HyDE.

    Importante:
    - Este documento NÃO é a resposta final ao usuário.
    - Ele serve apenas como consulta semântica enriquecida para recuperar contexto no RAG.
    - Deve ser gerado em PT-BR para manter consistência com a interface.
    """
    llm = get_llm()

    prompt = ChatPromptTemplate.from_template(
        """
Você é um especialista em recuperação semântica para um agente corporativo de análise de dados.

Sua tarefa é gerar um DOCUMENTO HIPOTÉTICO em português do Brasil para melhorar a busca RAG.

Esse documento deve descrever o que um conteúdo relevante deveria conter para responder à pergunta do usuário, usando a terminologia do projeto:

- Arquitetura Medalhão
- PySpark
- Camada Bronze
- Camada Silver
- Camada Gold
- PostgreSQL como camada de serving
- Tabelas Gold
- KPIs analíticos
- Regras de negócio
- Interpretação executiva

Regras obrigatórias:
- Não responda diretamente à pergunta do usuário.
- Não invente números.
- Não crie métricas que não existam.
- Não afirme conclusões de negócio sem dados.
- Use português do Brasil.
- Foque em conceitos, nomes de tabelas, regras de negócio e interpretação dos KPIs.

Pergunta do usuário:
{question}

Intenção detectada:
{intent}

Documento hipotético para recuperação semântica:
"""
    )

    chain = prompt | llm

    response = chain.invoke(
        {
            "question": question,
            "intent": intent or "desconhecida",
        }
    )

    return response.content