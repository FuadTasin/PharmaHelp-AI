from google import genai
from google.genai import types

EMBEDDING_DIMENSION = 768


class EmbeddingClient:
    def __init__(
        self,
        api_key: str,
        model: str = "gemini-embedding-001",
    ) -> None:
        self.client = genai.Client(api_key=api_key)
        self.model = model

    async def embed_text(self, text: str) -> list[float]:
        response = await self.client.aio.models.embed_content(
            model=self.model,
            contents=text,
            config=types.EmbedContentConfig(
                output_dimensionality=EMBEDDING_DIMENSION
            ),
        )
        if not response.embeddings or not response.embeddings[0].values:
            raise ValueError("Embedding API returned an empty vector.")
        return list(response.embeddings[0].values)

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for text in texts:
            vectors.append(await self.embed_text(text))
        return vectors