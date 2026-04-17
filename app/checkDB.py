import chromadb
from app.config import CHROMA_PATH

client = chromadb.PersistentClient(path=CHROMA_PATH)

print("Collections:", client.list_collections())

collection = client.get_or_create_collection("docs")
print("Docs in 'docs':", collection.count())

# Show a few stored chunks
print("Sample docs:", collection.peek())