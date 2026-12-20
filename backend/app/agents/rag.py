"""Lightweight BM25-inspired hybrid retriever over the Gold-layer RAG corpus."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from ..db import get_conn

_STOP_WORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "your",
    "are", "was", "will", "how", "what", "why", "can", "use", "our", "about",
    "need", "make", "team", "enterprise", "across", "build",
}


def _tokenize(text: str) -> list[str]:
    return [
        t for t in re.findall(r"[a-zA-Z0-9\-\+]{2,}", text.lower())
        if t not in _STOP_WORDS
    ]


def search_gold_corpus(
    query: str,
    top_k: int = 5,
    source_filter: str | None = None,
) -> list[dict[str, Any]]:
    """Rank Gold-layer chunks using BM25 term scoring plus title/role boost."""
    with get_conn() as conn:
        if source_filter and source_filter != "all":
            rows = conn.execute(
                "SELECT * FROM gold_rag_corpus WHERE source_type = ?",
                (source_filter,),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM gold_rag_corpus").fetchall()

    docs = [dict(r) for r in rows]
    if not docs:
        return []

    query_tokens = _tokenize(query)
    if not query_tokens:
        return docs[:top_k]

    tokenized_docs = [
        _tokenize(f"{d['title']} {d['role_tag']} {d['industry_tag']} {d['keywords']} {d['body']}")
        for d in docs
    ]
    n_docs = len(docs)
    avgdl = sum(len(td) for td in tokenized_docs) / max(1, n_docs)

    df: Counter[str] = Counter()
    for td in tokenized_docs:
        for tok in set(td):
            df[tok] += 1

    k1 = 1.4
    b = 0.72
    scored: list[tuple[float, dict[str, Any]]] = []

    for doc, td in zip(docs, tokenized_docs):
        tf = Counter(td)
        dl = len(td)
        score = 0.0
        for q in query_tokens:
            if tf[q] == 0:
                continue
            idf = math.log(1.0 + (n_docs - df[q] + 0.5) / (df[q] + 0.5))
            denom = tf[q] + k1 * (1.0 - b + b * (dl / max(1.0, avgdl)))
            score += idf * ((tf[q] * (k1 + 1.0)) / denom)

        title_role_text = f"{doc['title']} {doc['role_tag']}".lower()
        for q in set(query_tokens):
            if q in title_role_text:
                score += 0.65

        # Multiply lightly by Gold quality score
        score *= float(doc.get("quality_score", 0.95))
        if score > 0:
            item = dict(doc)
            item["score"] = round(score, 3)
            scored.append((score, item))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in scored[:top_k]]
