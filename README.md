# 🤖 Agentic RAG Assistant

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=flat&logo=react&logoColor=black)
![Ollama](https://img.shields.io/badge/Ollama-llama3.2:3b-FF6B35?style=flat)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Store-FF4B4B?style=flat)
![HuggingFace](https://img.shields.io/badge/HuggingFace-Embeddings-FFD21E?style=flat&logo=huggingface&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-22C55E?style=flat)

> A production-grade, fully local **Multi-Agent RAG system** with dynamic routing, persistent memory, web search fallback, spell correction, and a premium dark-themed React UI. Upload any PDF — ask anything — get cited answers. No external API required.

---

## 📌 What Is This?

Agentic RAG Assistant is a full-stack **Retrieval-Augmented Generation (RAG)** system built from scratch using a **multi-agent architecture**. Unlike simple RAG demos that use a single chain, this project uses **11 specialized AI agents** that work together like a team — routing questions, planning answers, retrieving documents, writing responses, and reviewing quality.

Every question goes through a dynamic pipeline:
- **LLM-powered routing** decides whether to search documents, memory, web, or calculate
- **Decomposer** breaks complex questions into focused sub-questions
- **Retriever** finds the most relevant PDF chunks using semantic search
- **Writer** generates clean, structured answers
- **Critic** reviews quality and triggers retries if needed
- **Memory** saves every conversation to SQLite for future recall

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 **PDF / DOCX Upload** | Drag & drop any document directly from the UI — no terminal needed |
| 🤖 **11 Specialized Agents** | Supervisor, Router, Planner, Decomposer, Retriever, Writer, Critic, Web Search, Generator, Grader, Rewriter |
| 🧠 **Persistent Memory** | SQLite-backed memory survives server restarts — recalls names, past questions |
| 🌐 **Web Search Fallback** | DuckDuckGo / Tavily for real-world questions not in documents |
| 🔄 **Retrieval → Web Fallback** | If PDF has no answer, automatically searches the web |
| 🔢 **Calculator** | Handles math expressions instantly without LLM overhead |
| ✏️ **Spell Correction** | LLM auto-corrects typos before processing |
| 💬 **Multi-turn Conversation** | Context-aware follow-up questions using conversation history |
| 🔁 **Query Rewriting** | Rewrites vague follow-ups into specific retrieval queries |
| 📚 **Multi-PDF Support** | Upload and query multiple documents simultaneously |
| 📍 **Source Citations** | Every answer shows which document and section it came from |
| 🌙 **Dark / Light Mode** | One-click toggle with localStorage persistence |
| 💾 **Chat History** | All chats persist in browser across page refreshes |
| 🟢 **Backend Status** | Live health indicator pings server every 15 seconds |
| 📱 **Responsive UI** | Works on desktop and mobile |
| 🏠 **Fully Local** | Runs entirely on your machine — no data leaves your PC |

---

## 🏗️ Architecture

```
User Question
      │
      ▼
┌─────────────────────────────────────────────────────────┐
│                    SUPERVISOR AGENT                      │
│   Orchestrates pipeline · Saves memory · Handles retry  │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
              ┌─────────────────┐
              │  SPELL FIXER    │  ← LLM auto-corrects typos
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │   ROUTER AGENT  │  ← LLM-powered routing
              └────────┬────────┘
                       │
       ┌───────────────┼───────────────┐
       ▼               ▼               ▼               ▼
  CALCULATOR        MEMORY           WEB           RETRIEVE
  eval(expr)     SQLite DB      DuckDuckGo/      ChromaDB
                                  Tavily         Semantic
                                                  Search
                                                    │
                                      ┌─────────────┘
                                      ▼
                               PLANNER AGENT
                               Creates answer plan
                                      │
                                      ▼
                              DECOMPOSER AGENT
                              Breaks into sub-questions
                                      │
                                      ▼
                              RETRIEVER AGENT
                              Semantic search → top 5 chunks
                                      │
                                      ▼
                               WRITER AGENT
                               Generates clean answer
                                      │
                                      ▼
                               CRITIC AGENT
                               Reviews quality
                               yes → return · no → retry
                                      │
                                      ▼
                                FINAL ANSWER
                            + Citations + Memory Save
```

---

## 🤖 Agents — Deep Dive

| Agent | File | Role |
|---|---|---|
| **Supervisor** | `supervisor_agent.py` | Boss of the pipeline. Calls all other agents, handles retries, saves memory |
| **Router** | `router_agent.py` | LLM reads the question and routes to: calculator / memory / web / retrieve |
| **Planner** | `planner_agent.py` | Creates a structured plan (to-do list) before answering |
| **Decomposer** | `decomposer_agent.py` | Breaks complex questions into 2-3 focused sub-questions for better retrieval |
| **Retriever** | `retriever_agent.py` | Converts question to vector → finds top-K similar chunks in ChromaDB |
| **Writer** | `writer_agent.py` | Takes retrieved chunks → generates clean, bullet-pointed answer |
| **Critic** | `critic_agent.py` | Reviews answer quality. Approves or rejects (triggers retry) |
| **Web Search** | `web_search_agent.py` | Searches DuckDuckGo / Tavily for real-world and current information |
| **Generator** | `generator_agent.py` | Alternative answer generator with inline [1][2][3] citations |
| **Grader** | `grader_agent.py` | Grades each document chunk for relevance before using it |
| **Rewriter** | `rewriter_agent.py` | Rewrites vague follow-up questions using conversation history |

---

## 🗂️ Project Structure

```
AgenticRag/
│
├── backend/
│   ├── agents/
│   │   ├── supervisor_agent.py     # Main orchestrator + spell fix
│   │   ├── router_agent.py         # LLM-powered router
│   │   ├── planner_agent.py        # Plan generator
│   │   ├── decomposer_agent.py     # LLM question decomposer
│   │   ├── retriever_agent.py      # ChromaDB semantic retriever
│   │   ├── writer_agent.py         # Answer writer
│   │   ├── critic_agent.py         # Quality reviewer + retry trigger
│   │   ├── web_search_agent.py     # DuckDuckGo / Tavily search
│   │   ├── generator_agent.py      # Citation-based generator
│   │   ├── grader_agent.py         # Document relevance grader
│   │   ├── rewriter_agent.py       # Conversation-aware query rewriter
│   │   └── llm.py                  # Ollama LLM loader
│   │
│   ├── api/
│   │   ├── routes.py               # FastAPI endpoints
│   │   ├── schemas.py              # Pydantic request/response models
│   │   └── __init__.py
│   │
│   ├── ingestion/
│   │   ├── loader.py               # PDF/DOCX text extractor
│   │   └── chunker.py              # RecursiveCharacterTextSplitter
│   │
│   ├── vectorstore/
│   │   └── db.py                   # ChromaDB manager (add/load/clear)
│   │
│   ├── memory/
│   │   ├── conversation_memory.py  # In-memory deque (session)
│   │   └── persistent_memory.py    # SQLite (survives restarts)
│   │
│   ├── data/
│   │   └── chroma_db/              # Vector store files
│   │
│   ├── app.py                      # FastAPI server entry point
│   ├── main.py                     # CLI tool (ingest/query/chat)
│   └── config.py                   # All settings
│
└── frontend/
    └── src/
        ├── components/
        │   ├── Header.jsx           # Top bar + status indicator + theme toggle
        │   ├── Sidebar.jsx          # Chat history + PDF upload + doc list
        │   ├── ChatWindow.jsx       # Message area + empty state chips
        │   ├── Message.jsx          # User/assistant bubbles + citations
        │   ├── InputBox.jsx         # Auto-grow textarea + attach + send
        │   └── Loader.jsx           # Animated thinking indicator
        │
        ├── context/
        │   └── ThemeContext.jsx     # Dark/light mode with localStorage
        │
        ├── hooks/
        │   └── useChats.js          # Chat state + localStorage persistence
        │
        ├── services/
        │   └── api.js               # All HTTP calls to backend
        │
        ├── styles/                  # CSS files per component
        │   ├── app.css
        │   ├── header.css
        │   ├── sidebar.css
        │   ├── chat.css
        │   ├── message.css
        │   ├── input.css
        │   └── loader.css
        │
        ├── App.jsx                  # Root component + state management
        └── main.jsx                 # React entry point
```

---

## ⚙️ Installation

### Prerequisites

- Python 3.11+
- Node.js 18+
- [Ollama](https://ollama.com/download) installed
- Git

---

### 1. Clone the Repository

```bash
git clone https://github.com/shishir-20/AgenticRag.git
cd AgenticRag
```

---

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install all dependencies
pip install fastapi uvicorn
pip install langchain langchain-community langchain-core
pip install langchain-chroma langchain-huggingface langchain-ollama
pip install chromadb pymupdf python-docx python-multipart
pip install ddgs sentence-transformers
```

---

### 3. Ollama Setup

```bash
# Pull the LLM model (3b for better quality)
ollama pull llama3.2:3b

# Ollama starts automatically — verify it's running
ollama list
```

---

### 4. Start the Backend

```bash
# From inside the backend/ folder
uvicorn app:app --reload --port 8000
```

You should see:
```
✅ Agentic RAG API started — memory DB initialized.
INFO: Uvicorn running on http://127.0.0.1:8000
```

---

### 5. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Open your browser at:
```
http://localhost:5173
```

---

## 🚀 Running the Project

You need **2 terminals**:

**Terminal 1 — Backend:**
```bash
cd AgenticRag/backend
venv\Scripts\activate
uvicorn app:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd AgenticRag/frontend
npm run dev
```

---

## 💡 How to Use

### Upload a Document
1. Click the **"Drop PDF / DOCX or click"** zone in the sidebar
2. Select your PDF or DOCX file
3. Wait for the green success message showing chunk count
4. Start asking questions!

### Example Questions

**Document Q&A:**
```
What is Article 21?
What are the Fundamental Rights?
Compare Article 21 and Article 32
What are the rights included under Article 21?
Who was the chairman of the Drafting Committee?
```

**Multi-turn Follow-up:**
```
Explain Article 32
Tell me more                    ← automatically expands on Article 32
Elaborate on the writs          ← context-aware follow-up
```

**Web Search:**
```
Who is Virat Kohli?
Who founded Microsoft?
Who is the current Prime Minister of India?
Who is Elon Musk?
```

**Calculator:**
```
245 * 89
1024 / 32
15% of 50000
(100 + 200) * 3
```

**Memory:**
```
My name is Shishir
What is my name?
What did I ask earlier?
What was my previous question?
```

**Spell Correction (automatic):**
```
wht is artcle 21     → auto-corrected → What is Article 21?
explian fondamental  → auto-corrected → Explain fundamental rights
```

---

## 🔌 API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/health` | GET | Server health check |
| `/chat` | POST | Send question, get answer + citations |
| `/upload` | POST | Upload PDF or DOCX file |
| `/documents` | GET | List all ingested documents |
| `/documents` | DELETE | Clear entire vector store |

### Chat Request
```json
POST /chat
{
  "question": "What is Article 21?"
}
```

### Chat Response
```json
{
  "answer": "Article 21 protects life and personal liberty. It includes:\n• Right to privacy\n• Right to health\n• Right to speedy trial...",
  "status": "success",
  "citations": [
    {
      "index": 1,
      "title": "Indian_Constitution_Notes.pdf",
      "source": "Indian_Constitution_Notes.pdf",
      "snippet": "Article 21: Protection of life and personal liberty..."
    }
  ],
  "web_search_used": false
}
```

---

## ⚙️ Configuration

Edit `backend/config.py` to tune the system:

```python
# Document chunking
CHUNK_SIZE = 300          # Characters per chunk (smaller = more precise retrieval)
CHUNK_OVERLAP = 50        # Overlap between chunks (prevents boundary cuts)

# Models
EMBEDDING_MODEL = "all-MiniLM-L6-v2"   # HuggingFace embedding model
LLM_MODEL = "llama3.2:3b"              # Ollama model (use 3b or higher)

# Retrieval
TOP_K_RESULTS = 5         # Chunks retrieved per query

# Agents
MAX_RETRIES = 2           # Critic-triggered retries
```

---

## 🧠 Memory System

| Type | Storage | Survives Restart | Capacity | Use Case |
|---|---|---|---|---|
| **Conversation Memory** | RAM (deque) | ❌ No | Last 20 messages | Multi-turn context within session |
| **Persistent Memory** | SQLite DB | ✅ Yes | Unlimited | Name recall, past questions, long-term history |

Both run simultaneously. Every Q&A pair is saved to both automatically.

---

## 🔄 Routing Logic

The LLM Router reads your question and decides:

| Route | Triggers | Handler |
|---|---|---|
| `calculator` | Pure math expression: `245 * 89` | `eval()` — instant |
| `memory` | "what is my name", "what did I say" | SQLite persistent memory |
| `web` | Famous people, current events, companies | DuckDuckGo / Tavily |
| `retrieve` | Everything else | ChromaDB semantic search |

If retrieval finds nothing → automatically falls back to web search.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 18, Vite, CSS3 (glassmorphism dark theme) |
| **Backend** | FastAPI, Python 3.11, Uvicorn |
| **LLM** | Ollama — llama3.2:3b (fully local, no API key) |
| **Vector Store** | ChromaDB (persistent on disk) |
| **Embeddings** | HuggingFace all-MiniLM-L6-v2 (384-dim vectors) |
| **Memory** | SQLite (persistent) + Python deque (session) |
| **Web Search** | ddgs (DuckDuckGo) / Tavily API |
| **PDF Processing** | PyMuPDF (fitz) + LangChain document loaders |
| **Text Splitting** | LangChain RecursiveCharacterTextSplitter |



## 🚧 Known Limitations

- **Single user** — global state; multiple users would share memory
- **Small LLM** — llama3.2:3b gives good but not GPT-4 level answers
- **No streaming** — answer appears all at once after full generation
- **English focused** — spell correction and routing tuned for English
- **Local only** — requires Ollama running locally; not cloud-deployed

---

## 🔮 Future Improvements

- [ ] Upgrade to `llama3.1:8b` for richer, longer answers
- [ ] Streaming responses (word-by-word display)
- [ ] Tavily API for better web search quality
- [ ] Multi-user session isolation
- [ ] DOCX / TXT / web URL ingestion
- [ ] Export chat history as PDF
- [ ] Voice input support
- [ ] Docker containerization
- [ ] Deploy to cloud with Groq API

---

## 👨‍💻 Author

**Shishir M S**
- GitHub: [@shishir-20](https://github.com/shishir-20)
---

