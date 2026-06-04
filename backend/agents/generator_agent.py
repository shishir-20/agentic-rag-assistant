"""
agents/generator_agent.py
--------------------------------
Generator with:
✅ source citations
✅ conversation memory
"""

from dataclasses import dataclass
from typing import List, Tuple
import os
import re
import sys

from langchain_core.documents import Document
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from memory.conversation_memory import memory


# ─────────────────────────────────────────────
# Citation object
# ─────────────────────────────────────────────

@dataclass
class Citation:
    index: int
    source: str
    title: str
    snippet: str
    type: str = "local"


# ─────────────────────────────────────────────
# Prompt
# ─────────────────────────────────────────────

GENERATION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """
You are an expert assistant.

Answer ONLY using provided context.

Rules:
- Use inline citations like [1], [2]
- Do not hallucinate
- Use conversation history if needed

Conversation history:
{history}

Context documents:
{context}
"""),
    ("human", "{question}")
])

FALLBACK_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant."),
    ("human", "{question}")
])


# ─────────────────────────────────────────────
# Build context
# ─────────────────────────────────────────────

def _build_context(documents: List[Document]):

    context_parts = []
    citations = []

    for i, doc in enumerate(documents, start=1):
        meta = doc.metadata

        source = meta.get("source", "unknown")
        title = meta.get("title", "unknown")
        page = meta.get("page")
        dtype = meta.get("type", "local")

        label = f"[{i}] {title}"

        if page:
            label += f" (page {page})"

        context_parts.append(f"{label}\n{doc.page_content}")

        citations.append(
            Citation(
                index=i,
                source=source,
                title=title,
                snippet=doc.page_content[:200],
                type=dtype
            )
        )

    return "\n\n---\n\n".join(context_parts), citations


# ─────────────────────────────────────────────
# Parse citations
# ─────────────────────────────────────────────

def _parse_citations(answer, all_citations):
    found = re.findall(r"\[(\d+)\]", answer)

    used = {int(x) for x in found}

    citations = [
        c for c in all_citations
        if c.index in used
    ]

    if not citations:
        citations = all_citations

    return citations


# ─────────────────────────────────────────────
# Main generator
# ─────────────────────────────────────────────

def generate_with_citations(question, documents):

    llm = ChatOllama(
        model=config.LLM_MODEL,
        temperature=0.2
    )

    if not documents:
        chain = FALLBACK_PROMPT | llm | StrOutputParser()

        answer = chain.invoke({
            "question": question
        })

        return answer, []

    context, all_citations = _build_context(documents)

    history = memory.get_context()

    chain = GENERATION_PROMPT | llm | StrOutputParser()

    answer = chain.invoke({
        "question": question,
        "context": context,
        "history": history
    })

    citations = _parse_citations(answer, all_citations)

    print(f"[generator] ✅ Answer generated | {len(citations)} source(s) cited")

    return answer, citations


# backward compatibility
def generate(question, documents):
    answer, _ = generate_with_citations(question, documents)
    return answer