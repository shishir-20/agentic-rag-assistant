"""
graph/rag_graph.py  (v2 — web search fallback + citations)
-----------------------------------------------------------
Self-correcting RAG graph with two new capabilities:

  1. Web search fallback  — triggered when local retrieval returns
                            no relevant documents.
  2. Source citations     — every answer carries Citation objects
                            that are surfaced to the user.

Updated flow:
  retrieve
    ↓
  grade_documents
    ↓
  ┌─ enough relevant docs? ──────────────────────────┐
  │ YES                                              │ NO
  ↓                                                  ↓
  generate ←─────────────────────── web_search_node
    ↓
  grade_generation
    ├── ✅ grounded + useful  → END
    └── ❌ retry needed       → rewrite_query → retrieve (loop)

Max retries guard prevents infinite loops.
"""

import os
import sys
from typing import List, TypedDict

from langchain_core.documents import Document
from langgraph.graph import StateGraph, END

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

from agents.retriever_agent   import retrieve_docs
from agents.grader_agent      import grade_documents, grade_answer, grade_hallucination
from agents.generator_agent   import generate_with_citations, Citation
from agents.rewriter_agent    import rewrite_query
from agents.web_search_agent  import web_search


# ── Graph State ────────────────────────────────────────────────────────────────

class RAGState(TypedDict):
    question:          str
    original_question: str
    documents:         List[Document]
    generation:        str
    citations:         List[Citation]
    iterations:        int
    web_search_used:   bool
    retrieval_grade:   str


# ── Nodes ──────────────────────────────────────────────────────────────────────

def node_retrieve(state: RAGState) -> dict:
    print(f"\n{'='*60}")
    print(f"[RETRIEVE] iter={state['iterations']+1}  query: {state['question'][:70]}")
    docs = retrieve_docs(state["question"])
    return {"documents": docs, "iterations": state["iterations"] + 1}


def node_grade_documents(state: RAGState) -> dict:
    print("\n[GRADE DOCS] Checking relevance ...")
    relevant = grade_documents(state["question"], state["documents"])
    grade = "pass" if relevant else "fail"
    print(f"[GRADE DOCS] {len(relevant)}/{len(state['documents'])} relevant → {grade}")
    return {"documents": relevant, "retrieval_grade": grade}


def node_web_search(state: RAGState) -> dict:
    print("\n[WEB SEARCH] Falling back to web ...")
    web_docs = web_search(state["question"], max_results=3)
    return {"documents": state["documents"] + web_docs, "web_search_used": True}


def node_generate(state: RAGState) -> dict:
    print("\n[GENERATE] Building answer with citations ...")
    answer, citations = generate_with_citations(
        question=state["original_question"],
        documents=state["documents"],
    )
    return {"generation": answer, "citations": citations}


def node_rewrite_query(state: RAGState) -> dict:
    print("\n[REWRITE] Improving query ...")
    better = rewrite_query(state["question"])
    print(f"[REWRITE] '{state['question']}' → '{better}'")
    return {"question": better}


# ── Conditional Edges ──────────────────────────────────────────────────────────

def route_after_doc_grading(state: RAGState) -> str:
    return "generate" if state["retrieval_grade"] == "pass" else "web_search"


def route_after_generation(state: RAGState) -> str:
    if state["iterations"] >= config.MAX_RETRIES:
        print(f"[ROUTE] Max retries reached → returning best answer")
        return "end"
    if not grade_hallucination(state["documents"], state["generation"]):
        print("[ROUTE] ❌ Hallucination → retry")
        return "retry"
    if grade_answer(state["original_question"], state["generation"]):
        print("[ROUTE] ✅ Answer accepted → END")
        return "end"
    print("[ROUTE] ❌ Not useful → retry")
    return "retry"


# ── Build Graph ────────────────────────────────────────────────────────────────

def build_graph():
    g = StateGraph(RAGState)

    g.add_node("retrieve",      node_retrieve)
    g.add_node("grade_docs",    node_grade_documents)
    g.add_node("web_search",    node_web_search)
    g.add_node("generate",      node_generate)
    g.add_node("rewrite_query", node_rewrite_query)

    g.set_entry_point("retrieve")

    g.add_edge("retrieve",      "grade_docs")
    g.add_edge("web_search",    "generate")
    g.add_edge("rewrite_query", "retrieve")

    g.add_conditional_edges(
        "grade_docs",
        route_after_doc_grading,
        {"generate": "generate", "web_search": "web_search"},
    )
    g.add_conditional_edges(
        "generate",
        route_after_generation,
        {"end": END, "retry": "rewrite_query"},
    )

    return g.compile()


# ── Public API ─────────────────────────────────────────────────────────────────

def run_rag(question: str) -> dict:
    app = build_graph()

    initial: RAGState = {
        "question":          question,
        "original_question": question,
        "documents":         [],
        "generation":        "",
        "citations":         [],
        "iterations":        0,
        "web_search_used":   False,
        "retrieval_grade":   "",
    }

    print(f"\n{'#'*60}\n  AGENTIC RAG v2\n  Q: {question}\n{'#'*60}")
    final = app.invoke(initial)

    return {
        "answer":          final["generation"],
        "citations":       final["citations"],
        "iterations":      final["iterations"],
        "web_search_used": final["web_search_used"],
        "documents":       final["documents"],
    }