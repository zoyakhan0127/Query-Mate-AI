from pathlib import Path

# Absolute imports are now possible since this script resides in the project root.
from src.RAG.document_processor import process_pdf
from src.RAG.vector_store import store_chunks

# Define absolute paths to ensure the script can locate the documents folder reliably.
PROJECT_ROOT = Path(__file__).resolve().parent
DOCUMENTS_FOLDER = PROJECT_ROOT / "documents"

def build_knowledge_base():
    """
    Master orchestrator function. It locates the target PDF files, 
    processes them into chunks, generates embeddings, and stores them in ChromaDB.
    """
    print("\nStarting RAG Ingestion Pipeline...\n")

    pdf_files = [
        DOCUMENTS_FOLDER / "CVU_Academic_Policies.pdf",
        DOCUMENTS_FOLDER / "CVU_Administrative_Policies.pdf"
    ]

    for pdf_path in pdf_files:
        if not pdf_path.exists():
            print(f"PDF not found: {pdf_path}")
            continue

        print(f"\n--- Processing: {pdf_path.name} ---")

        # Step 1: Extract text and segment it into manageable chunks
        chunks = process_pdf(str(pdf_path))

        # Step 2: Generate vector embeddings and persist the chunks in the database
        try:
            store_chunks(chunks)
        except Exception as e:
            print(f"Error during embedding generation or storage: {e}")
            print("Please verify your API key, network connection, or model quota.")

    print("\n✅ RAG Knowledge Base creation completed successfully!")

if __name__ == "__main__":
    build_knowledge_base()