from sentence_transformers import SentenceTransformer
import numpy as np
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
        if not texts:
            raise ValueError("No text chunks were found. The PDF may contain only scanned images or no extractable text.")

        vectors = self.model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
        vectors = np.asarray(vectors, dtype="float32")

        if vectors.ndim != 2 or vectors.shape[0] == 0:
            raise ValueError("The embedding model did not generate any vectors.")

        return vectors

    def embed_query(self, text):
        """
        Convert single query into embedding.
        """
        return self.model.encode(text, convert_to_numpy=True)