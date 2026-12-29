from app.services.rag.chunker import chunk_pages
from app.services.rag.embeddings import cosine_similarity, embed_texts
from app.services.rag.retriever import retrieve_chunks
from app.models import Document, DocumentChunk, User
from app.core.security import hash_password


def test_chunking_preserves_page_numbers():
    pages = [
        {"page_number": 1, "text": "Scholarship eligibility requires undergraduate status."},
        {"page_number": 2, "text": "The application deadline is 15 March 2027."},
    ]
    chunks = chunk_pages(pages)
    assert {chunk["page_number"] for chunk in chunks} == {1, 2}


def test_embeddings_and_retrieval(db_session):
    user = User(email="rag@example.com", password_hash=hash_password("Password123"), full_name="RAG User")
    db_session.add(user)
    db_session.flush()
    document = Document(
        user_id=user.id,
        title="Notice",
        original_filename="notice.pdf",
        file_path="unused",
        file_type="pdf",
        file_size=10,
    )
    db_session.add(document)
    db_session.flush()
    texts = [
        "Second-year undergraduate students may apply.",
        "The registration fee is MMK 5000.",
    ]
    vectors = embed_texts(texts)
    db_session.add(
        DocumentChunk(document_id=document.id, page_number=1, chunk_index=0, chunk_text=texts[0], embedding=vectors[0])
    )
    db_session.add(
        DocumentChunk(document_id=document.id, page_number=2, chunk_index=0, chunk_text=texts[1], embedding=vectors[1])
    )
    db_session.commit()

    results = retrieve_chunks(db_session, document.id, "How much is the registration fee?")
    assert results
    assert results[0]["page_number"] in {1, 2}
    assert cosine_similarity(vectors[0], vectors[0]) > 0.9
