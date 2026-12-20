import chromadb

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="exam_documents"
)

# Manually provide sample embeddings
collection.upsert(
    ids=["doc1", "doc2", "doc3"],
    documents=[
        "Artificial Intelligence enables machines to perform intelligent tasks.",
        "Machine Learning allows computers to learn from data.",
        "Deep Learning uses neural networks with multiple layers."
    ],
    embeddings=[
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0]
    ]
)

results = collection.query(
    query_embeddings=[[0.0, 1.0, 0.0]],
    n_results=2
)

print("ChromaDB connected successfully!")
print("Search results:")

for document in results["documents"][0]:
    print(document)