"""
main.py
Agentic RAG with Persistent Memory
"""

import argparse
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from memory.persistent_memory import init_memory, save_message


def print_answer(result: dict):
    print("\n" + "=" * 60)
    print("  ANSWER")
    print("=" * 60)
    print(result["answer"])

    citations = result.get("citations", [])

    if citations:
        print("\n" + "-" * 60)
        print("  SOURCES")
        print("-" * 60)

        for c in citations:
            icon = "🌐" if c.type == "web_search" else "📄"

            print(f"  [{c.index}] {icon}  {c.title}")
            print(f"       {c.source}")

            if c.snippet:
                snippet = c.snippet[:120].replace("\n", " ")
                print(f"       \"{snippet}...\"")

        print()

    print("-" * 60)

    if "iterations" in result:
        print(f"  Iterations    : {result['iterations']}")
        print(f"  Web search    : {'Yes 🌐' if result['web_search_used'] else 'No'}")
        print(f"  Sources used  : {len(citations)}")

    if "status" in result:
        print(f"  Status        : {result['status']}")

    print("=" * 60 + "\n")


def cmd_ingest(source: str):
    from ingestion.loader import load_document
    from ingestion.chunker import chunk_document
    from vectorstore.db import create_vector_store

    print(f"\n📂 Ingesting from: {source}")

    doc = load_document(source)

    chunks = chunk_document(doc)

    create_vector_store(chunks)

    print(f"\n✅ Ingestion complete — {len(chunks)} chunks stored.\n")


def cmd_query(question: str):
    from graph.rag_graph import run_rag

    result = run_rag(question)

    save_message("user", question)
    save_message("assistant", result["answer"])

    print_answer(result)


def cmd_supervisor(question: str):
    from agents.supervisor_agent import run_supervisor

    result = run_supervisor(question)

    save_message("user", question)
    save_message("assistant", result["answer"])

    print_answer(result)


def cmd_chat():
    from graph.rag_graph import run_rag

    print("\n" + "=" * 60)
    print("  AGENTIC RAG — Persistent Memory Chat")
    print("  Type 'exit' to stop")
    print("=" * 60)

    while True:
        try:
            question = input("\nYou: ").strip()

        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not question:
            continue

        if question.lower() in ["exit", "quit", "q"]:
            print("Goodbye!")
            break

        result = run_rag(question)

        save_message("user", question)
        save_message("assistant", result["answer"])

        print_answer(result)


def main():
    init_memory()

    parser = argparse.ArgumentParser(description="Agentic RAG with Persistent Memory")

    sub = parser.add_subparsers(dest="command", required=True)

    p_ingest = sub.add_parser("ingest")
    p_ingest.add_argument("--source", required=True)

    p_query = sub.add_parser("query")
    p_query.add_argument("--question", required=True)

    p_supervisor = sub.add_parser("supervisor")
    p_supervisor.add_argument("--question", required=True)

    sub.add_parser("chat")

    args = parser.parse_args()

    if args.command == "ingest":
        cmd_ingest(args.source)

    elif args.command == "query":
        cmd_query(args.question)

    elif args.command == "supervisor":
        cmd_supervisor(args.question)

    elif args.command == "chat":
        cmd_chat()


if __name__ == "__main__":
    main()