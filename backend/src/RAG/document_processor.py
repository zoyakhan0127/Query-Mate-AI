import re
from pathlib import Path
from pypdf import PdfReader

def extract_text_from_pdf(pdf_path: str):
    """
    Reads a PDF file and extracts text page by page.
    Returns a list of dictionaries containing text, page number, and source file name.
    """
    reader = PdfReader(pdf_path)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text:
            # Clean up extra spaces and multiple blank lines for better chunking
            text = re.sub(r"[ \t]+", " ", text)
            text = re.sub(r"\n{3,}", "\n\n", text)
            text = text.strip()

            if text:
                pages.append({
                    "text": text,
                    "page": page_number,
                    "source": Path(pdf_path).name
                })

    return pages

def split_text_into_chunks(text: str, chunk_size=200, overlap=30):
    """
    Divides text into smaller, overlapping semantic chunks using word count.
    This ensures context isn't lost at the boundaries.
    """
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        if end >= len(words):
            break

        # Move the start pointer back slightly to create an overlap between chunks
        start = end - overlap

    return chunks

def process_pdf(pdf_path: str):
    """
    Main orchestrator function to extract text from a PDF and break it into 
    manageable chunks, attaching source and page metadata to each chunk.
    """
    print(f"Processing PDF: {Path(pdf_path).name}")

    pages = extract_text_from_pdf(pdf_path)
    all_chunks = []

    for page_data in pages:
        text_chunks = split_text_into_chunks(page_data["text"])

        for chunk_number, chunk_text in enumerate(text_chunks):
            all_chunks.append({
                "text": chunk_text,
                "metadata": {
                    "source": page_data["source"],
                    "page": page_data["page"],
                    "chunk": chunk_number
                }
            })

    print(f"Total chunks created: {len(all_chunks)}")
    return all_chunks