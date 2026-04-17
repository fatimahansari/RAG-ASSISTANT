"""CLI entry for asking the RAG chain."""

from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains import create_retrieval_chain
from langchain_groq import ChatGroq

from app.config import GROQ_API_KEY, RETRIEVAL_TOP_K
from app.retriever import get_retriever

RAG_PROMPT = """Use only the following context to answer the question. If the context does not contain the answer, say so briefly.

Context:
{context}

Question: {input}

Answer:"""


def get_rag_chain():
    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not set on the server.")
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        api_key=GROQ_API_KEY,
    )
    prompt = ChatPromptTemplate.from_template(RAG_PROMPT)
    retriever = get_retriever(k=RETRIEVAL_TOP_K)
    combine_docs_chain = create_stuff_documents_chain(llm, prompt)
    return create_retrieval_chain(retriever, combine_docs_chain)


def ask(question: str) -> str:
    chain = get_rag_chain()
    result = chain.invoke({"input": question})
    return (result.get("answer") or "No answer generated.").strip()


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print('Usage: python -m app.ask "Your question here"')
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    try:
        print(ask(question))
    except Exception as e:
        print(str(e))
        sys.exit(1)
