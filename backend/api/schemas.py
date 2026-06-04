from pydantic import BaseModel
from typing import List, Optional


class ChatRequest(BaseModel):
    question: str


class CitationSchema(BaseModel):
    index: int
    title: str
    source: str
    snippet: str
    type: str = "local"


class ChatResponse(BaseModel):
    answer: str
    status: str
    citations: List[CitationSchema] = []
    web_search_used: bool = False


class UploadResponse(BaseModel):
    filename: str
    chunks: int
    message: str
    status: str


class DocumentInfo(BaseModel):
    title: str
    source: str
    chunks: int


class DocumentListResponse(BaseModel):
    documents: List[DocumentInfo]
    total: int