def chunk_pages(pages: list[dict], max_chars: int = 900, overlap: int = 120) -> list[dict]:
    chunks: list[dict] = []
    for page in pages:
        text = (page.get("text") or "").strip()
        page_number = page.get("page_number") or 1
        if not text:
            continue
        paragraphs = [part.strip() for part in text.split("\n") if part.strip()]
        buffer = ""
        chunk_index = 0
        for paragraph in paragraphs:
            candidate = f"{buffer}\n{paragraph}".strip() if buffer else paragraph
            if len(candidate) <= max_chars:
                buffer = candidate
                continue
            if buffer:
                chunks.append(
                    {
                        "page_number": page_number,
                        "chunk_index": chunk_index,
                        "chunk_text": buffer,
                    }
                )
                chunk_index += 1
                buffer = (buffer[-overlap:] + "\n" + paragraph).strip() if overlap else paragraph
            else:
                start = 0
                while start < len(paragraph):
                    piece = paragraph[start : start + max_chars]
                    chunks.append(
                        {
                            "page_number": page_number,
                            "chunk_index": chunk_index,
                            "chunk_text": piece,
                        }
                    )
                    chunk_index += 1
                    start += max_chars - overlap
                buffer = ""
        if buffer:
            chunks.append(
                {
                    "page_number": page_number,
                    "chunk_index": chunk_index,
                    "chunk_text": buffer,
                }
            )
    return chunks
