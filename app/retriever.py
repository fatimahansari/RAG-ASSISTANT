"""
LangChain-based retriever: Chroma vectorstore + as_retriever().
"""

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from app.config import CHROMA_PATH, RETRIEVAL_TOP_K

COLLECTION_NAME = "docs"

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
)


def get_vectorstore():
    """Return Chroma vectorstore (persisted)."""
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=CHROMA_PATH,
    )


def get_retriever(k: int | None = None):
    """Return a LangChain retriever over the docs collection."""
    if k is None:
        k = RETRIEVAL_TOP_K
    return get_vectorstore().as_retriever(search_kwargs={"k": k})


def retrieve(query: str, top_k: int | None = None):
    """
    Retrieve top_k chunks for a query. Returns dict with "documents" and "distances"
    for compatibility; also usable with LangChain chains via get_retriever().invoke().
    """
    if top_k is None:
        top_k = RETRIEVAL_TOP_K
    vectorstore = get_vectorstore()
    docs = vectorstore.similarity_search_with_score(query, k=top_k)
    # docs is list of (Document, score)
    documents = [doc.page_content for doc, _ in docs]
    distances = [float(score) for _, score in docs]
    return {"documents": [documents], "distances": [distances]}


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print('Usage: python -m app.retriever "your question here"')
    else:
        query = " ".join(sys.argv[1:])
        res = retrieve(query)
        docs = res["documents"][0]
        dists = res["distances"][0]
        for i, (doc, dist) in enumerate(zip(docs, dists), start=1):
            print(f"\nResult {i} (distance={dist:.4f}):\n{doc}\n" + "-" * 40)

