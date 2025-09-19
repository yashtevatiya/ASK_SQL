import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

class SemanticUtils:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)

    def compute_semantic_similarity(self, query_text, candidate_texts):
        if not query_text or not candidate_texts:
            return np.array([])
        query_embedding = self.model.encode([query_text])
        candidate_embeddings = self.model.encode(candidate_texts)
        similarities = cosine_similarity(query_embedding, candidate_embeddings)[0]
        return similarities
