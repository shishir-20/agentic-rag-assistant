from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import router
from memory.persistent_memory import init_memory

app = FastAPI(
    title="Agentic RAG API",
    version="2.0.0",
    description="Production-grade Agentic RAG with hybrid retrieval, citations, PDF upload, and persistent memory."
)

# Allow React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Init SQLite memory DB on startup
@app.on_event("startup")
def startup():
    init_memory()
    print("✅ Agentic RAG API started — memory DB initialized.")

app.include_router(router)