from google import genai

from core.config import get_settings


# Create the Gemini client using the configured API key.
settings = get_settings()

client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)


# Convert text into an embedding vector.
def generate_embedding(text: str) -> list[float]:

    response = client.models.embed_content(
        model=settings.GEMINI_EMBEDDING_MODEL,
        contents=text
    )

    return response.embeddings[0].values