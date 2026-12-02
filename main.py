import logging

from dotenv import load_dotenv
from fastapi import FastAPI, Depends
from pydantic import BaseModel, Field

from auth import authenticate
from database import save_document, retrieve_documents
from rag import embed, generate_answer
from security import redact

load_dotenv()

app = FastAPI(title="Secure RAG API")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("security")


class Document(BaseModel):
    content: str = Field(min_length=1, max_length=4000)


class Query(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/documents", status_code=201)
def create_document(
    document: Document,
    identity: dict = Depends(authenticate)
):
    content = redact(document.content)
    embedding = embed(content)

    document_id = save_document(
        identity["tenant"],
        identity["user"],
        content,
        embedding
    )

    logger.info(
        "Document created: user=%s tenant=%s id=%s",
        identity["user"],
        identity["tenant"],
        document_id
    )

    return {"document_id": document_id}


@app.post("/query")
def query_documents(
    query: Query,
    identity: dict = Depends(authenticate)
):
    question = redact(query.question)

    rows = retrieve_documents(
        identity["tenant"],
        identity["user"],
        embed(question)
    )

    logger.info(
        "Retrieval: user=%s tenant=%s documents=%s",
        identity["user"],
        identity["tenant"],
        len(rows)
    )

    if not rows:
        return {
            "answer": "No accessible documents found.",
            "sources": []
        }

    documents = [row[1] for row in rows]
    answer = generate_answer(question, documents)

    return {
        "answer": redact(answer),
        "sources": [row[0] for row in rows]
    }

