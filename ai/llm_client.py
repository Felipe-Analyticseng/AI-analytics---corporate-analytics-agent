import os

from dotenv import load_dotenv
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_core.prompts import ChatPromptTemplate


load_dotenv()


OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_EMBEDDING_MODEL = os.getenv(
    "OLLAMA_EMBEDDING_MODEL",
    "nomic-embed-text:latest",
)


def get_llm():
    """
    Retorna o cliente LLM local via Ollama.
    """
    return ChatOllama(
        model=OLLAMA_MODEL,
        temperature=0.2,
    )


def get_embeddings_model():
    """
    Retorna o modelo de embeddings usado pelo motor RAG.
    """
    return OllamaEmbeddings(
        model=OLLAMA_EMBEDDING_MODEL,
    )


def generate_executive_answer(
    question: str,
    sql_result: str,
    business_context: str,
) -> str:
    """
    Gera uma resposta executiva usando:
    - resultado estruturado vindo das tabelas Gold no PostgreSQL;
    - contexto recuperado via RAG;
    - regras de negócio documentadas.
    """
    llm = get_llm()

    prompt = ChatPromptTemplate.from_template(
        """
Você é um Agente de Análise Corporativa Sênior.

Seu papel é responder perguntas de negócio usando duas fontes:

1. Dados estruturados consultados nas tabelas Gold do PostgreSQL.
2. Contexto metodológico recuperado via RAG.

Regras obrigatórias:
- Responda em português do Brasil.
- Não invente métricas.
- Não invente causas.
- Não crie recomendações sem base nos dados.
- O resultado SQL é a fonte principal da verdade.
- O contexto RAG deve ser usado apenas para explicar metodologia, regras de negócio, definições e interpretação.
- Seja objetivo, executivo e profissional.
- Separe claramente fatos, interpretação e próximos passos.
- Se a informação não estiver disponível nos dados, diga isso claramente.

Estrutura recomendada da resposta:

1. Resposta direta
2. Evidência nos dados
3. Interpretação executiva
4. Próximo passo recomendado, quando aplicável

Pergunta do usuário:
{question}

Resultado SQL:
{sql_result}

Contexto de negócio recuperado via RAG:
{business_context}

Resposta em português do Brasil:
"""
    )

    chain = prompt | llm

    response = chain.invoke(
        {
            "question": question,
            "sql_result": sql_result,
            "business_context": business_context,
        }
    )

    return response.content