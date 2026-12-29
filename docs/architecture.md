# NOTICE2ACTION architecture

NOTICE2ACTION is a monorepo with a Next.js frontend and a FastAPI backend.

## Request flow

1. The user authenticates with JWT.
2. Documents are uploaded to user-scoped storage after type and size checks.
3. A background pipeline extracts text, classifies the document, analyzes content, stores chunks, and generates actions and deadlines.
4. The frontend polls processing status and renders analysis, citations, and checklists from the API.

## Analysis modes

- **Live mode** uses an OpenAI-compatible API when `OPENAI_API_KEY` is set and `DEMO_MODE=false`.
- **Demo/local mode** uses deterministic extraction, embeddings, and grounded retrieval. The UI labels these results as demo mode.

Uploaded document text is treated as untrusted data and is never used as system instructions.

## Retrieval

Document pages are chunked with page numbers preserved. Embeddings are stored as JSON vectors. Retrieval combines cosine similarity with lexical overlap. Answers cite retrieved pages and excerpts.
