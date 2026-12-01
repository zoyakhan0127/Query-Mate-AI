
from pathlib import Path
import chromadb

from src.RAG.embeddings import generate_document_embedding


# Initialize persistent ChromaDB instance.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_PATH = PROJECT_ROOT / "chroma_db"

chroma_client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

# Create or retrieve the university policies collection.
collection = chroma_client.get_or_create_collection(
    name="university_policies",
    metadata={"hnsw:space": "cosine"}
)


def store_chunks(chunks: list):
    """
    Generate embeddings for document chunks
    and store them in ChromaDB.
    """

    if not chunks:
        print("No chunks available to store.")
        return

    documents = []
    embeddings = []
    metadatas = []
    ids = []

    print("Generating embeddings and preparing documents...")

    for item in chunks:

        text = item["text"]
        metadata = item["metadata"]

        print("Generating embedding for chunk:", metadata["chunk"])

        embedding = generate_document_embedding(text)

        print("Embedding generated for chunk:", metadata["chunk"])

        documents.append(text)
        embeddings.append(embedding)
        metadatas.append(metadata)

        chunk_id = (
            f"{metadata['source']}_"
            f"page{metadata['page']}_"
            f"chunk{metadata['chunk']}"
        )

        ids.append(chunk_id)

    print("Saving chunks to ChromaDB...")

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Successfully stored {len(documents)} chunks!")
    print("Total chunks in database:", collection.count())


def get_vector_collection():
    """
    Return the initialized ChromaDB collection.
    """

    return collection

