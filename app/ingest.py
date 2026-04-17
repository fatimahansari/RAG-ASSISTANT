"""
LangChain-based ingest: load documents, split into chunks, embed and store in Chroma.
Run: python -m app.ingest <file1> [file2 ...]
"""

import sys
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

from app.config import CHROMA_PATH

# Chunk size in characters; overlap keeps context across boundaries
CHUNK_SIZE = 512
CHUNK_OVERLAP = 50
COLLECTION_NAME = "docs"

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
)
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=["\n\n", "\n", ". ", " ", ""],
)


def _load_documents(path: Path) -> list:
    """Load a single .txt or .pdf file into LangChain Documents."""
    suffix = path.suffix.lower()
    if suffix == ".txt":
        return TextLoader(str(path), encoding="utf-8").load()
    if suffix == ".pdf":
        return PyPDFLoader(str(path)).load()
    print(f"Skip (only .txt and .pdf are supported): {path}")
    return []


def load_and_split_documents(paths: list[str]):
    """Load .txt / .pdf files as LangChain Documents and split into chunks."""
    all_docs = []
    for path in paths:
        path = Path(path)
        if not path.exists():
            print(f"Skip (not found): {path}")
            continue
        all_docs.extend(_load_documents(path))
    if not all_docs:
        return []
    return text_splitter.split_documents(all_docs)


def ingest_files(paths: list[str], collection_name: str = COLLECTION_NAME) -> int:
    """Load, split, embed and append chunks to Chroma. Returns number of chunks added."""
    splits = load_and_split_documents(paths)
    if not splits:
        return 0

    vectorstore = Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=CHROMA_PATH,
    )
    vectorstore.add_documents(splits)
    return len(splits)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m app.ingest <file1> [file2 ...]")
    else:
        total = ingest_files(sys.argv[1:])
        for path in sys.argv[1:]:
            print(f"Ingested: {path}")
        print(f"Total chunks added: {total}")
