"""Find the passages that may answer a question, best one first.

1. Search by meaning.
2. If the question has a code like ND-403, also search by keyword.
3. Let the reranker sort everything that was found, and keep the best ones.
"""
import re

from pinecone import Pinecone
from pinecone.errors import PineconeError

from . import config
from .indexer import SearchIndex


class Retriever:
    def __init__(self, index=None, client=None):
        self.index = index or SearchIndex()
        self.client = client or Pinecone(api_key=config.get_key("PINECONE_API_KEY"))

    def find(self, question):
        chunks = self.index.search_meaning(question, config.CANDIDATES)
        if re.search(r"\b[A-Z]+-\d+\b", question.upper()):
            by_keyword = self.index.search_keywords(question, limit=3)
            chunks += [chunk for chunk in by_keyword if chunk not in chunks]
        return self.rerank(question, chunks)[:config.TOP_K]

    def rerank(self, question, chunks):
        """Sort the chunks by how well they answer the question."""
        if not chunks:
            return []
        try:
            result = self.client.inference.rerank(
                model=config.RERANK_MODEL,
                query=question,
                documents=[{"text": chunk.search_text} for chunk in chunks],
                top_n=len(chunks),
                return_documents=False,
            )
        except PineconeError as error:  # for example: the free requests are used up
            print(f"WARNING: not reranked: {error}")
            return chunks
        return [chunks[row.index] for row in result.data]
