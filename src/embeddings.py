from sentence_transformers import SentenceTransformer
from src.config import EMBEDDING_MODEL


class Embeddings:
    """
    Converts text into vector embeddings using HuggingFace model.
    """

    def __init__(self):
        print(f"Loading Embedding Model: {EMBEDDING_MODEL}")
        self.model = SentenceTransformer(EMBEDDING_MODEL)

    def embed_documents(self, texts):
        """
        Convert list of texts into embeddings.
        """
        return self.model.encode(texts, show_progress_bar=True)

    def embed_query(self, text):
        """
        Convert single query into embedding.
        """
        return self.model.encode(text)