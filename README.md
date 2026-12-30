# Zero AI Backend

Backend API for **Zero AI**, a Bengali textbook RAG (Retrieval-Augmented Generation) chatbot built by Shahadat Hossain from Bangladesh.

## What it does
Students ask questions in Bengali; the service embeds the question, retrieves the most relevant passages from a Pinecone vector index of Bengali textbook content, and uses Gemini to answer in Bengali based only on the retrieved context — returning the answer together with its sources (page/source metadata), so answers stay grounded in the book instead of being invented.

## Tech stack
- Python, FastAPI, Uvicorn, Pydantic
- Pinecone (vector search)
- Google Gemini (answer generation)
- Sentence Transformers / LangChain HuggingFace embeddings, PyTorch, NumPy

## Project structure
- `app/main.py` — FastAPI app entry point
- `app/routers/chat.py` — RAG chat endpoint
- `app/services/embedder.py` — query embedding
- `app/services/pinecone_client.py` — vector search
- `app/services/gemini_client.py` — Gemini answer generation
- `app/config.py`, `app/models.py` — configuration and models

## Configuration
Copy `.env.example` to `.env` and fill in your own Pinecone and Gemini API keys. Never commit real keys.

## Why this exists
Quality Bengali learning tools are scarce. This backend is part of a wider effort — alongside a Bangla language model trained from scratch (Zero Mini: 400+ hours, 1 billion tokens of open-source Bangla data) and Start With Zero, an EdTech platform with animated lessons and Bengali voiceover for students across Bangladesh — to make grounded, source-cited Bengali answers available to every student.

## Licence
MIT
