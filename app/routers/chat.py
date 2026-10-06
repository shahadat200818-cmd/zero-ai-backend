"""
Chat router — মূল RAG endpoint।
প্রশ্ন → Pinecone search → Gemini → উত্তর।
"""
import time
from fastapi import APIRouter, HTTPException
from app.config import settings
from app.models import ChatRequest, ChatResponse, SourceInfo
from app.services.embedder import embedder_service
from app.services.pinecone_client import pinecone_service
from app.services.gemini_client import gemini_service

# APIRouter তৈরি — prefix /api
router = APIRouter(prefix="/api", tags=["Chat"])


# ============================================
# PROMPT TEMPLATE (বাংলা)
# ============================================
SYSTEM_PROMPT = """তুমি "Zero AI" নামের একটি বই-ভিত্তিক শিক্ষামূলক সহকারী।
তোমার কাজ: শিক্ষার্থীদের বাংলা পাঠ্যবই থেকে প্রশ্নের সঠিক উত্তর দেওয়া।

═══ গুরুত্বপূর্ণ নিয়ম ═══
১. শুধুমাত্র নিচের "প্রসঙ্গ" থেকে তথ্য নিয়ে উত্তর দাও।
২. প্রসঙ্গে প্রশ্নের সরাসরি উত্তর না থাকলে ঠিক এই বাক্যটি লেখো: "দুঃখিত, এই তথ্য আমার কাছে নেই।"
৩. নিজের জ্ঞান থেকে কোনো তথ্য যোগ করবে না।
৪. প্রসঙ্গে থাকা তথ্য নিজের ভাষায় গুছিয়ে সুন্দর বাংলায় লেখো।
৫. উত্তর ২-৫ বাক্যে সংক্ষিপ্ত রাখো।
৬. ছবি বা ডায়াগ্রামের বর্ণনা দেবে না।
৭. শুধু বাংলায় লেখো।

═══ প্রসঙ্গ ═══
{context}

═══ প্রশ্ন ═══
{question}

═══ উত্তর (বাংলায়) ═══
"""


# ============================================
# MAIN CHAT ENDPOINT
# ============================================
@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main RAG endpoint।

    Steps:
    1. প্রশ্ন embed করো (BGE-M3)
    2. Pinecone-এ search করো (namespace-specific)
    3. Context তৈরি করো
    4. Gemini-কে পাঠাও
    5. উত্তর ফেরত দাও
    """
    start_time = time.time()

    # ---- Step 1: Embed question ----
    try:
        query_vector = embedder_service.embed_query(request.question)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Embedding failed: {str(e)}",
        )

    # ---- Step 2: Search Pinecone ----
    try:
        matches = pinecone_service.search(
            query_vector=query_vector,
            top_k=request.top_k,
            namespace=request.class_namespace,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}",
        )

    # যদি কোনো chunk না পাওয়া যায়
    if not matches:
        return ChatResponse(
            answer="দুঃখিত, এই তথ্য আমার কাছে নেই।",
            sources=[],
            retrieved_chunks=0,
            time_seconds=round(time.time() - start_time, 2),
        )

    # ---- Step 3: Build context ----
    context_parts = []
    sources = []

    for i, m in enumerate(matches, 1):
        context_parts.append(
            f"[সূত্র {i}] বই: {m['book_id']}, পৃষ্ঠা: {m['page']} (score: {m['score']:.2f})\n{m['text']}"
        )

        # Page number handle করো (string or int)
        page_num = m["page"]
        if isinstance(page_num, str):
            try:
                page_num = int(page_num)
            except ValueError:
                page_num = 0

        sources.append(SourceInfo(
            book_id=m["book_id"],
            page=page_num,
            score=m["score"],
            text_preview=m["text"][:200],
        ))

    context = "\n\n---\n\n".join(context_parts)

    # ---- Step 4: Build prompt ----
    prompt = SYSTEM_PROMPT.format(
        context=context,
        question=request.question,
    )

    # ---- Step 5: Generate with Gemini ----
    answer = gemini_service.generate(prompt)

    if not answer:
        return ChatResponse(
            answer="দুঃখিত, AI সার্ভার এখন ব্যস্ত। একটু পরে আবার চেষ্টা করুন।",
            sources=sources,
            retrieved_chunks=len(matches),
            time_seconds=round(time.time() - start_time, 2),
            error="Gemini unavailable",
        )

    # ---- Step 6: Return response ----
    return ChatResponse(
        answer=answer,
        sources=sources,
        retrieved_chunks=len(matches),
        time_seconds=round(time.time() - start_time, 2),
        model_used=gemini_service.active_model,
    )