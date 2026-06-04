# agents/web_search_agent.py

import os
from dataclasses import dataclass
from typing import List
from langchain_core.documents import Document


@dataclass
class SearchResult:
    content: str
    url: str
    title: str
    source: str = "web"

    def to_document(self) -> Document:
        return Document(
            page_content=self.content,
            metadata={
                "source": self.url,
                "title": self.title,
                "type": "web_search",
                "engine": self.source,
            }
        )


# ── Tavily ─────────────────────────────────────────────────────────────────────

def _search_tavily(query: str, max_results: int) -> List[SearchResult]:
    try:
        from tavily import TavilyClient
        api_key = os.getenv("TAVILY_API_KEY", "")
        if not api_key:
            raise ValueError("TAVILY_API_KEY not set")
        client = TavilyClient(api_key=api_key)
        response = client.search(query=query, max_results=max_results, search_depth="basic")
        results = []
        for r in response.get("results", []):
            content = r.get("content", "").strip()
            if content:
                results.append(SearchResult(
                    content=content,
                    url=r.get("url", ""),
                    title=r.get("title", ""),
                    source="tavily",
                ))
        return results
    except Exception as e:
        print(f"[web_search] Tavily failed: {e}")
        return []


# ── DuckDuckGo (ddgs only) ─────────────────────────────────────────────────────

def _search_duckduckgo(query: str, max_results: int) -> List[SearchResult]:
    try:
        from ddgs import DDGS
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                content = r.get("body", "").strip()
                if content:
                    results.append(SearchResult(
                        content=content,
                        url=r.get("href", ""),
                        title=r.get("title", ""),
                        source="duckduckgo",
                    ))
        return results
    except ImportError:
        print("[web_search] ddgs not installed. Run: pip install ddgs")
        return []
    except Exception as e:
        print(f"[web_search] DuckDuckGo failed: {e}")
        return []


# ── Public API ─────────────────────────────────────────────────────────────────

def web_search(query: str, max_results: int = 3) -> List[Document]:
    print(f"\n🌐 Web search triggered: '{query}'")

    results = _search_tavily(query, max_results)

    if not results:
        print("[web_search] Switching to DuckDuckGo...")
        results = _search_duckduckgo(query, max_results)

    if not results:
        print("[web_search] ⚠️  No web results found.")
        return []

    engine = results[0].source
    print(f"[web_search] ✅ {len(results)} results via {engine}")

    return [r.to_document() for r in results]