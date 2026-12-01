import os
from dotenv import load_dotenv
from google import genai

load_dotenv(override=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Text generation model
GEMINI_MODEL = "gemini-3.5-flash-lite"

# Text embedding model for RAG
EMBEDDING_MODEL = "gemini-embedding-001"


def get_gemini_client():

    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing. Please add it to .env"
        )

    print("CONFIG FILE:", __file__)
    print("SELECTED GEMINI MODEL:", GEMINI_MODEL)
    print("SELECTED EMBEDDING MODEL:", EMBEDDING_MODEL)

    client = genai.Client(api_key=GEMINI_API_KEY)

    return client