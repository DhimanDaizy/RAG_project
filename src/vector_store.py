import os
import pickle
import faiss
import numpy as np

from src.config import VECTOR_DB_DIR


class VectorStore:
    def __init__(self):
        self.index_path = os.path.join(VECTOR_DB_DIR, "faiss.index")
        self.meta_path = os.path.join(VECTOR_DB_DIR, "metadata.pkl")

        self.index = None
        self.metadata = []

    def create_index(self, embeddings):
        embeddings = np.asarray(embeddings, dtype="float32")

        if embeddings.ndim != 2 or embeddings.shape[0] == 0:
            raise ValueError("Cannot create a FAISS index because there are no embeddings.")

        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)

    def save(self, documents):
        faiss.write_index(self.index, self.index_path)

        with open(self.meta_path, "wb") as f:
            pickle.dump(documents, f)

    def load(self):
        self.index = faiss.read_index(self.index_path)

        with open(self.meta_path, "rb") as f:
            self.metadata = pickle.load(f)

    def search(self, query_vector, top_k=4):
        query_vector = np.array([query_vector]).astype("float32")

        distances, indices = self.index.search(query_vector, top_k)

        results = []
        for idx in indices[0]:
            if 0 <= idx < len(self.metadata):
                results.append(self.metadata[idx])

        return results