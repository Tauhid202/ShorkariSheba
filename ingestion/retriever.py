import os
import json
import numpy as np
from typing import List, Dict, Any
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

CHUNKS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "processed_chunks.json")

class HybridRetriever:
    def __init__(self, chunks_path: str = CHUNKS_FILE):
        if not os.path.exists(chunks_path):
            from ingestion.ingest import build_knowledge_chunks
            self.chunks = build_knowledge_chunks()
        else:
            with open(chunks_path, 'r', encoding='utf-8') as f:
                self.chunks = json.load(f)

        self.corpus_texts = [c["text"] for c in self.chunks]
        
        # 1. Initialize BM25 Sparse Search
        tokenized_corpus = [self._tokenize(text) for text in self.corpus_texts]
        self.bm25 = BM25Okapi(tokenized_corpus)

        # 2. Initialize Dense Vector Representation (TF-IDF Cosine Similarity for robust local search)
        self.vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        self.dense_matrix = self.vectorizer.fit_transform(self.corpus_texts)

    def _tokenize(self, text: str) -> List[str]:
        # Clean & tokenize for keyword match
        cleaned = "".join([c.lower() if c.isalnum() else " " for c in text])
        return [w for w in cleaned.split() if len(w) > 1]

    def dense_search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.dense_matrix)[0]
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            score = float(similarities[idx])
            chunk_copy = dict(self.chunks[idx])
            chunk_copy["dense_score"] = round(score, 4)
            results.append(chunk_copy)
        return results

    def bm25_search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        tokenized_query = self._tokenize(query)
        scores = self.bm25.get_scores(tokenized_query)
        top_indices = np.argsort(scores)[::-1][:top_k]

        results = []
        for idx in top_indices:
            score = float(scores[idx])
            chunk_copy = dict(self.chunks[idx])
            chunk_copy["bm25_score"] = round(score, 4)
            results.append(chunk_copy)
        return results

    def hybrid_search(self, query: str, service_filter: str = None, top_k: int = 4, k_rrf: int = 60) -> List[Dict[str, Any]]:
        dense_results = self.dense_search(query, top_k=10)
        bm25_results = self.bm25_search(query, top_k=10)

        # Reciprocal Rank Fusion (RRF)
        rrf_scores = {}

        for rank, item in enumerate(dense_results):
            cid = item["chunk_id"]
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + (1.0 / (k_rrf + rank + 1))

        for rank, item in enumerate(bm25_results):
            cid = item["chunk_id"]
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + (1.0 / (k_rrf + rank + 1))

        # Sort chunks by fusion score
        chunk_map = {c["chunk_id"]: c for c in self.chunks}
        sorted_ids = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)

        final_chunks = []
        for cid, score in sorted_ids:
            chunk_data = dict(chunk_map[cid])
            
            # Optional service category filtering
            if service_filter and service_filter != "Out-of-Scope":
                if chunk_data["service_type"].lower() != service_filter.lower():
                    continue

            chunk_data["rrf_score"] = round(score, 6)
            final_chunks.append(chunk_data)

            if len(final_chunks) >= top_k:
                break

        return final_chunks

_retriever_instance = None

def get_retriever() -> HybridRetriever:
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = HybridRetriever()
    return _retriever_instance
