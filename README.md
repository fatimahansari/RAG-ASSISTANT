# RAG Assistant

A simple Retrieval-Augmented Generation (RAG) assistant with:
- a Python/FastAPI backend for document ingestion and Q&A
- a Vite frontend for uploading files and asking questions
- a Chroma vector database for persistent embeddings
- Groq (`llama-3.1-8b-instant`) as the answer-generation model

The app ingests `.txt` and `.pdf` files, chunks and embeds them, stores them in Chroma, then retrieves relevant chunks to answer user questions.

## Tech Stack

- **Backend:** Python, FastAPI, LangChain, Chroma, SentenceTransformers
- **LLM provider:** Groq (`langchain-groq`)
- **Frontend:** Vanilla JavaScript + Vite
- **Document support:** text files and PDFs

## Project Structure

```text
RAG Assistant/
  app/
    api.py         # FastAPI routes: health, upload, ask
    ingest.py      # Document loading/chunking/embedding into Chroma
    retriever.py   # Vector retrieval logic
    ask.py         # RAG chain execution
    config.py      # Environment-based configuration
    checkDB.py     # Quick script to inspect Chroma collections
  frontend/
    src/main.js    # Frontend logic (upload + ask flows)
    src/style.css
    index.html
    package.json
  requirements.txt
  geminitest.py    # Optional Gemini API smoke test script
```

## Prerequisites

- Python 3.10+ (recommended)
- Node.js 18+ and npm
- A Groq API key


```

Notes:
- `CHROMA_PATH` controls where vector data is stored.
- `UPLOAD_MAX_MB` enforces max upload size per file.
- `RETRIEVAL_TOP_K` is clamped between 1 and 20.

## Backend Setup and Run

From the project root:


Install dependencies:

```bash
pip install -r requirements.txt
```

Run the API server:

```bash
uvicorn app.api:app --reload --host 0.0.0.0 --port 8000
```

Health check:

- Open: `http://localhost:8000/api/health`

## Frontend Setup and Run

From the `frontend` folder:

```bash
npm install
npm run dev
```

Default Vite URL is usually:

- `http://localhost:5173`

If the frontend is hosted separately, define:

```env
VITE_API_BASE=http://localhost:8000
```

When `VITE_API_BASE` is empty, frontend requests use relative paths (same-origin).

## How to Use

1. Start backend and frontend.
2. Open the frontend in your browser.
3. Click **Add documents** and upload `.txt`/`.pdf` files.
4. Click **Ask a question** and submit your query.
5. The backend retrieves top chunks from Chroma and returns an answer.

## API Endpoints

- `GET /api/health`
  - Checks service status, config visibility, and Chroma path writability.
- `POST /api/upload`
  - Multipart upload with field name `files` (supports multiple files).
  - Accepts only `.txt` and `.pdf`.
  - Ingests uploaded files into Chroma.
- `POST /api/ask`
  - JSON body:
    ```json
    { "question": "Your question here" }
    ```
  - Returns:
    ```json
    { "answer": "..." }
    ```

## CLI Utilities

From project root:

- Ingest files:
  ```bash
  python -m app.ingest file1.txt file2.pdf
  ```
- Ask a question from terminal:
  ```bash
  python -m app.ask "What is this document about?"
  ```
- Inspect vector DB:
  ```bash
  python -m app.checkDB
  ```

## Troubleshooting

- **`GROQ_API_KEY is not set on the server.`**
  - Add `GROQ_API_KEY` to `.env` and restart backend.
- **Upload returns zero chunks**
  - File may be empty/unreadable, or unsupported content format.
- **Frontend cannot reach API**
  - Verify backend is running on port `8000`.
  - If deployed separately, set `VITE_API_BASE`.
  - Ensure frontend origin is listed in `FRONTEND_ORIGINS`.
- **Ephemeral Chroma path warning in health check**
  - Set `CHROMA_PATH` to a persistent directory.

## Optional Script

`geminitest.py` is a standalone key/model smoke test for Gemini and is not part of the FastAPI RAG flow.
