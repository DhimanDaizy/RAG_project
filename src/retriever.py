from typing import List

from src.embeddings import Embeddings
from src.vector_store import VectorStore
from src.config import TOP_K


class Retriever:
    """
    Handles retrieval of relevant documents from FAISS vector store.
    """

    def __init__(self, vector_store: VectorStore):
        self.embedder = Embeddings()
        self.vector_store = vector_store

    def get_relevant_docs(self, query: str, top_k: int = TOP_K):
        """
        Retrieve top-k similar documents for a query.
        """

        # Step 1: Convert query into vector
        query_vector = self.embedder.embed_query(query)

        # Step 2: Search FAISS
        results = self.vector_store.search(query_vector, top_k)

        return results

    def build_context(self, docs: List):
        """
        Convert retrieved docs into single context string for LLM.
        """

        context = ""

        for doc in docs:
            content = doc.page_content
            metadata = doc.metadata

            source = metadata.get("source", "Unknown")
            page = metadata.get("page", "Unknown")

            context += f"\n\nSOURCE: {source} | PAGE: {page}\n{content}"

        return context