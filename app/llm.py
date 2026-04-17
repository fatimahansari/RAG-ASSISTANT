"""
Call Groq to generate an answer given retrieved context chunks.
"""

from langchain_groq import ChatGroq

from app.config import GROQ_API_KEY


def answer_with_context(question: str, context_chunks: list[str]) -> str:
    """Generate an answer using only the provided context. Returns the model's text."""
    if not context_chunks:
        return "No relevant context found. Ingest some documents first."

    context = "\n\n---\n\n".join(context_chunks)
    prompt = f"""Use only the following context to answer the question. If the context does not contain the answer, say so briefly.

Context:
{context}

Question: {question}

Answer:"""

    model = ChatGroq(
        model="llama-3.1-8b-instant",
        api_key=GROQ_API_KEY,
    )
    response = model.invoke(prompt)
    return (response.content or "").strip()
