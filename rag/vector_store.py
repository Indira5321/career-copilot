"""
vector_store.py
The 'librarian' — stores text and finds text similar to a query.
Used by both RAG agents (Skill Gap Agent, Interview Prep Agent).
"""

import chromadb
from chromadb.utils import embedding_functions


class VectorStore:
    def __init__(self, collection_name: str):
        self.client = chromadb.Client()
        self.embedder = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedder
        )

    def add_documents(self, documents, ids, metadatas=None):
        """Store text documents in the vector database."""
        self.collection.add(documents=documents, ids=ids, metadatas=metadatas)

    def query(self, text: str, n_results: int = 3):
        """Find the most relevant stored documents for a given text query."""
        results = self.collection.query(query_texts=[text], n_results=n_results)
        return results
