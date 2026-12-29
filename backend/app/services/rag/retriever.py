from sqlalchemy.orm import Session

from app.models import DocumentChunk
from app.services.rag.embeddings import cosine_similarity, embed_query


def retrieve_chunks(db: Session, document_id: str, question: str, top_k: int = 5) -> list[dict]:
    chunks = db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).all()
    if not chunks:
        return []
    query_vector = embed_query(question)
    scored = []
    question_terms = {term.lower() for term in question.split() if len(term) > 2}
    for chunk in chunks:
        semantic = cosine_similarity(query_vector, chunk.embedding or [])
        lexical = _lexical_score(chunk.chunk_text, question_terms)
        score = (0.7 * semantic) + (0.3 * lexical)
        scored.append((score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    results = []
    for score, chunk in scored[:top_k]:
        if score <= 0 and not question_terms:
            continue
        results.append(
            {
                "chunk_id": chunk.id,
                "page_number": chunk.page_number,
                "excerpt": chunk.chunk_text[:500],
                "text": chunk.chunk_text,
                "score": round(float(score), 4),
            }
        )
    return results


def _lexical_score(text: str, terms: set[str]) -> float:
    if not terms:
        return 0.0
    lowered = text.lower()
    hits = sum(1 for term in terms if term in lowered)
    return hits / len(terms)
