from src.RAG.embeddings import generate_query_embedding
from src.RAG.vector_store import get_vector_collection

def retrieve_policy_information(query: str, top_k: int = 3) -> str:
    """
    Takes a natural language query, generates its embedding, and searches 
    the ChromaDB collection for the most relevant university policy rules.
    Returns a formatted string containing the retrieved context.
    """
    collection = get_vector_collection()
    
    # 1. Generate an embedding vector for the user's question
    query_embedding = generate_query_embedding(query)
    
    # 2. Query ChromaDB to find the most similar chunks
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )
    
    # 3. Format the results into a single context string
    retrieved_context = ""
    
    if results['documents'] and len(results['documents'][0]) > 0:
        for i in range(len(results['documents'][0])):
            text = results['documents'][0][i]
            source = results['metadatas'][0][i]['source']
            page = results['metadatas'][0][i]['page']
            
            retrieved_context += f"[Source: {source}, Page: {page}]\nRule: {text}\n\n"
    else:
        retrieved_context = "No relevant policy information found."
        
    return retrieved_context.strip()