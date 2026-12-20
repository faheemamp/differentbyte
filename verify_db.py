import chromadb

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="exam_documents"
)

print("Database connected successfully!")
print("Collection name:", collection.name)
print("Number of stored documents:", collection.count())