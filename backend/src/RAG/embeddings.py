from config import get_gemini_client, EMBEDDING_MODEL

client = get_gemini_client()

def generate_document_embedding(text: str):
    """Generate an embedding for a PDF text chunk using the new SDK."""
    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
    )
    return response.embeddings[0].values

def generate_query_embedding(question: str):
    """Generate an embedding for a user's question using the new SDK."""
    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=question,
    )
    return response.embeddings[0].values