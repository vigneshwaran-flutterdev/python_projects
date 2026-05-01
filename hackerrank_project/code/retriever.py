"""
retriever.py
------------
TF-IDF based document retrieval system.

Steps:
  1. Load all .txt documents from the data/ directory
  2. Chunk each document into overlapping paragraphs
  3. Build a TF-IDF matrix over all chunks
  4. At query time: vectorize the ticket and compute cosine similarity
  5. Return top-k most relevant chunks with their scores
"""

import os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# How many top chunks to return per query
TOP_K = 3

# Minimum characters for a chunk to be considered valid
MIN_CHUNK_LENGTH = 40


def load_documents(data_dir: str) -> list[dict]:
    """
    Recursively loads all .txt files from data_dir.
    Returns list of dicts: {filename, content, product}
    Product is inferred from the subdirectory name.
    """
    documents = []
    for root, _, files in os.walk(data_dir):
        for fname in files:
            if fname.endswith(".txt"):
                filepath = os.path.join(root, fname)
                # Infer product from parent folder name
                product = os.path.basename(root).replace("_docs", "").replace("_", " ").title()
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
                documents.append({
                    "filename": fname,
                    "product": product,
                    "content": content,
                })
    return documents


def chunk_document(doc: dict, chunk_size: int = 5) -> list[dict]:
    """
    Splits document content into overlapping paragraph chunks.
    chunk_size = number of lines per chunk (with 2-line overlap).
    Returns list of chunk dicts: {text, source, product}
    """
    lines = [line.strip() for line in doc["content"].split("\n") if line.strip()]
    chunks = []
    step = max(1, chunk_size - 2)  # 2-line overlap

    for i in range(0, len(lines), step):
        chunk_lines = lines[i: i + chunk_size]
        chunk_text = " ".join(chunk_lines)
        if len(chunk_text) >= MIN_CHUNK_LENGTH:
            chunks.append({
                "text": chunk_text,
                "source": doc["filename"],
                "product": doc["product"],
            })

    return chunks


class Retriever:
    """
    TF-IDF retrieval engine built over the support corpus.
    """

    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self.chunks = []          # list of chunk dicts
        self.chunk_texts = []     # parallel list of raw strings
        self.vectorizer = None
        self.tfidf_matrix = None

        self._build_index()

    def _build_index(self):
        """Load docs, chunk them, and build the TF-IDF index."""
        documents = load_documents(self.data_dir)

        for doc in documents:
            self.chunks.extend(chunk_document(doc))

        self.chunk_texts = [c["text"] for c in self.chunks]

        if not self.chunk_texts:
            raise ValueError(f"No documents found in {self.data_dir}. Check your data/ directory.")

        # TF-IDF with unigrams + bigrams, ignoring very common/rare terms
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            max_df=0.95,
            min_df=1,
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(self.chunk_texts)

    def query(self, text: str, product_area: str = None) -> list[dict]:
        """
        Query the corpus with a ticket's text.

        Parameters:
            text         : combined subject + description of the ticket
            product_area : optional filter — only retrieve chunks from this product

        Returns:
            list of top-k dicts: {text, source, product, score}
            sorted by descending similarity score
        """
        if not text.strip():
            return []

        query_vec = self.vectorizer.transform([text])
        scores = cosine_similarity(query_vec, self.tfidf_matrix).flatten()

        # If product filter is specified, zero out scores for other products
        if product_area and product_area != "Unknown":
            product_lower = product_area.lower()
            for idx, chunk in enumerate(self.chunks):
                if product_lower not in chunk["product"].lower():
                    scores[idx] = 0.0

        # Get top-k indices sorted by score (descending)
        top_indices = np.argsort(scores)[::-1][:TOP_K]

        results = []
        for idx in top_indices:
            if scores[idx] > 0:
                results.append({
                    "text": self.chunks[idx]["text"],
                    "source": self.chunks[idx]["source"],
                    "product": self.chunks[idx]["product"],
                    "score": float(scores[idx]),
                })

        return results
