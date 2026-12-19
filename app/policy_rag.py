import os
import glob
import jieba
from rank_bm25 import BM25Okapi

POLICY_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "policies")

class PolicyRetriever:
    def __init__(self):
        self.docs = []
        self.sources = []
        self.bm25 = None
        self._load()

    def _load(self):
        for path in glob.glob(os.path.join(POLICY_DIR, "*.txt")):
            with open(path, encoding="utf-8") as f:
                text = f.read().strip()
            for para in [p.strip() for p in text.split("\n\n") if p.strip()]:
                self.docs.append(para)
                self.sources.append(os.path.basename(path))
        tokenized = [list(jieba.cut(d)) for d in self.docs]
        self.bm25 = BM25Okapi(tokenized)

    def search(self, query: str, top_k: int = 3):
        tokens = list(jieba.cut(query))
        scores = self.bm25.get_scores(tokens)
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        results = []
        for i in ranked:
            if scores[i] <= 0:
                continue
            results.append({
                "text": self.docs[i],
                "source": self.sources[i],
                "score": round(float(scores[i]), 3),
            })
        return results

_retriever = None

def get_retriever():
    global _retriever
    if _retriever is None:
        _retriever = PolicyRetriever()
    return _retriever

def search_policy(query: str, top_k: int = 3):
    return get_retriever().search(query, top_k)