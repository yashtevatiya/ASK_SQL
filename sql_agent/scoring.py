import numpy as np
from collections import Counter
import json
import sqlite3

class ScoringUtils:
    def __init__(self, db_path):
        self.db_path = db_path

    def compute_bm25_score(self, query_terms, document_text, k1=1.2, b=0.75, avg_doc_length=50):
        if not document_text or not query_terms:
            return 0.0
        doc_terms = document_text.lower().split()
        doc_length = len(doc_terms)
        if doc_length == 0:
            return 0.0
        term_freq = Counter(doc_terms)
        score = 0.0
        for term in query_terms:
            term_lower = term.lower()
            tf = term_freq.get(term_lower, 0)
            if tf > 0:
                idf_component = 1.0
                tf_component = (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * (doc_length / avg_doc_length)))
                score += idf_component * tf_component
        return score

    def compute_multi_field_scores(self, query_text, query_terms, candidates):
        bm25_weights = {'embedding_text': 0.30, 'short_summary': 0.25, 'long_description': 0.20, 'keywords': 0.15, 'tags': 0.10}
        bm25_scores = []
        for video_id, embedding_text, short_summary, long_description in candidates:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.execute("SELECT keywords, tags FROM videos WHERE camera_media_id = ?", (str(video_id),))
            row = cursor.fetchone()
            conn.close()
            keywords_json = row[0] if row else "[]"
            tags_json = row[1] if row else "[]"
            try:
                keywords_list = json.loads(keywords_json) if keywords_json else []
                tags_list = json.loads(tags_json) if tags_json else []
            except json.JSONDecodeError:
                keywords_list = []
                tags_list = []
            keywords_text = " ".join(keywords_list) if keywords_list else ""
            tags_text = " ".join(tags_list) if tags_list else ""
            field_bm25 = {
                'embedding_text': self.compute_bm25_score(query_terms, embedding_text or ""),
                'short_summary': self.compute_bm25_score(query_terms, short_summary or ""),
                'long_description': self.compute_bm25_score(query_terms, long_description or ""),
                'keywords': self.compute_bm25_score(query_terms, keywords_text),
                'tags': self.compute_bm25_score(query_terms, tags_text)
            }
            bm25_score = sum(field_bm25[field] * bm25_weights[field] for field in field_bm25)
            bm25_scores.append(bm25_score)
        return np.array(bm25_scores)

    def soft_max_normalize(self, scores):
        if len(scores) <= 1:
            return scores * 0.8
        max_score = np.max(scores)
        if max_score == 0:
            return np.zeros_like(scores)
        normalized = scores / max_score
        soft_normalized = np.zeros_like(normalized)
        for i, score in enumerate(normalized):
            if score >= 0.7:
                compressed = 0.7 + (score - 0.7) * (0.95 - 0.7) / (1.0 - 0.7)
                soft_normalized[i] = compressed
            else:
                soft_normalized[i] = score
        return soft_normalized
