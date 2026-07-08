import chromadb

# Persistent database stored on disk
client = chromadb.PersistentClient(
    path="memory/chroma_db"
)

collection = client.get_or_create_collection(
    name="interview_memory"
)   