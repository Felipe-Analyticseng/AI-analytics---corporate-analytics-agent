from pathlib import Path
from typing import Any

import pandas as pd
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from ai.hyde_engine import generate_hypothetical_document
from ai.llm_client import get_embeddings_model


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAG_DOCS_PATH = PROJECT_ROOT / "rag_docs"
STORAGE_PATH = PROJECT_ROOT / "storage"


DEFAULT_COLLECTION_CONFIG = {
    "name": "recursive_900_150",
    "chunk_size": 900,
    "chunk_overlap": 150,
}


def load_markdown_documents() -> list[Document]:
    documents: list[Document] = []

    if not RAG_DOCS_PATH.exists():
        raise FileNotFoundError(f"RAG docs folder not found: {RAG_DOCS_PATH}")

    markdown_files = sorted(RAG_DOCS_PATH.glob("*.md"))

    if not markdown_files:
        raise FileNotFoundError(f"No markdown files found in: {RAG_DOCS_PATH}")

    for file_path in markdown_files:
        content = file_path.read_text(encoding="utf-8")

        documents.append(
            Document(
                page_content=content,
                metadata={
                    "source": file_path.name,
                    "path": str(file_path),
                },
            )
        )

    return documents


def split_documents(
    documents: list[Document],
    chunk_size: int,
    chunk_overlap: int,
) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""],
    )

    chunks = splitter.split_documents(documents)

    for idx, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = idx
        chunk.metadata["chunk_size"] = chunk_size
        chunk.metadata["chunk_overlap"] = chunk_overlap

    return chunks


def get_index_path(collection_name: str) -> Path:
    return STORAGE_PATH / "faiss_indexes" / collection_name


def build_vectorstore(
    collection_name: str = DEFAULT_COLLECTION_CONFIG["name"],
    chunk_size: int = DEFAULT_COLLECTION_CONFIG["chunk_size"],
    chunk_overlap: int = DEFAULT_COLLECTION_CONFIG["chunk_overlap"],
    force_rebuild: bool = False,
) -> FAISS:
    embeddings = get_embeddings_model()
    index_path = get_index_path(collection_name)

    if index_path.exists() and not force_rebuild:
        return FAISS.load_local(
            str(index_path),
            embeddings,
            allow_dangerous_deserialization=True,
        )

    documents = load_markdown_documents()
    chunks = split_documents(
        documents=documents,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    vectorstore = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings,
    )

    index_path.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(index_path))

    return vectorstore


def normalize_faiss_score(raw_score: float) -> float:
    """
    FAISS often returns distance-like scores where lower is better.
    This helper converts it into a simple 0-1 diagnostic score.

    It is not a scientific evaluation metric, but it is useful for comparing
    retrieval runs during local portfolio experiments.
    """
    return round(1 / (1 + float(raw_score)), 4)


def retrieve_context(
    question: str,
    k: int = 4,
    strategy: str = "semantic_baseline",
    intent: str | None = None,
    force_rebuild: bool = False,
    collection_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    config = collection_config or DEFAULT_COLLECTION_CONFIG

    vectorstore = build_vectorstore(
        collection_name=config["name"],
        chunk_size=config["chunk_size"],
        chunk_overlap=config["chunk_overlap"],
        force_rebuild=force_rebuild,
    )

    hyde_document = None

    if strategy == "hyde":
        hyde_document = generate_hypothetical_document(
            question=question,
            intent=intent,
        )
        retrieval_query = hyde_document
    else:
        retrieval_query = question

    docs_with_scores = vectorstore.similarity_search_with_score(
        query=retrieval_query,
        k=k,
    )

    retrieved_docs = [doc for doc, _score in docs_with_scores]

    context = "\n\n---\n\n".join(
        doc.page_content for doc in retrieved_docs
    )

    sources = []
    diagnostics_rows = []

    for rank, (doc, raw_score) in enumerate(docs_with_scores, start=1):
        source = doc.metadata.get("source", "unknown")

        if source not in sources:
            sources.append(source)

        diagnostics_rows.append(
            {
                "rank": rank,
                "source": source,
                "chunk_id": doc.metadata.get("chunk_id"),
                "raw_score": float(raw_score),
                "normalized_score": normalize_faiss_score(raw_score),
                "chunk_preview": doc.page_content[:280].replace("\n", " "),
            }
        )

    diagnostics_df = pd.DataFrame(diagnostics_rows)

    avg_score = 0.0
    if not diagnostics_df.empty:
        avg_score = round(float(diagnostics_df["normalized_score"].mean()), 4)

    return {
        "context": context,
        "sources": sources,
        "documents": retrieved_docs,
        "retrieval_query": retrieval_query,
        "hyde_document": hyde_document,
        "strategy": strategy,
        "collection": config["name"],
        "chunk_size": config["chunk_size"],
        "chunk_overlap": config["chunk_overlap"],
        "avg_score": avg_score,
        "diagnostics": diagnostics_df,
    }


def rebuild_rag_index(
    collection_config: dict[str, Any] | None = None,
) -> None:
    config = collection_config or DEFAULT_COLLECTION_CONFIG

    build_vectorstore(
        collection_name=config["name"],
        chunk_size=config["chunk_size"],
        chunk_overlap=config["chunk_overlap"],
        force_rebuild=True,
    )

    print(f"RAG index rebuilt successfully: {config['name']}")