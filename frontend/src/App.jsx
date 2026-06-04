import { useState, useCallback } from "react";
import { ThemeProvider } from "./context/ThemeContext";
import Header from "./components/Header";
import Sidebar from "./components/Sidebar";
import ChatWindow from "./components/ChatWindow";
import { sendMessage, uploadDocument, getDocuments, clearDocuments } from "./services/api";
import { useChats } from "./hooks/useChats";
import "./styles/app.css";

export default function App() {
  return (
    <ThemeProvider>
      <AppInner />
    </ThemeProvider>
  );
}

function AppInner() {
  const { chats, activeChat, activeChatId, newChat, selectChat, deleteChat, clearAllChats, appendMessage } = useChats();
  const [loading, setLoading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState(null); // { type: "success"|"error"|"loading", message }
  const [documents, setDocuments] = useState([]);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  // ── Send message ────────────────────────────────────────────────────────────
  const handleSend = useCallback(async (text) => {
    if (!text.trim() || loading) return;
    const chatId = activeChatId;

    appendMessage(chatId, { role: "user", content: text, ts: new Date().toISOString() });
    setLoading(true);

    try {
      const data = await sendMessage(text);
      appendMessage(chatId, {
        role: "assistant",
        content: data.answer || "No response received.",
        citations: data.citations || [],
        web_search_used: data.web_search_used || false,
        ts: new Date().toISOString(),
      });
    } catch (err) {
      appendMessage(chatId, {
        role: "assistant",
        content: "⚠️ Cannot reach the server. Make sure your FastAPI backend is running on port 8000.",
        ts: new Date().toISOString(),
        isError: true,
      });
    } finally {
      setLoading(false);
    }
  }, [activeChatId, loading, appendMessage]);

  // ── Upload document ─────────────────────────────────────────────────────────
  const handleUpload = useCallback(async (file) => {
    setUploadStatus({ type: "loading", message: `Uploading ${file.name}…` });
    try {
      const result = await uploadDocument(file);
      setUploadStatus({ type: "success", message: result.message });
      // Refresh document list
      const docs = await getDocuments();
      setDocuments(docs.documents || []);
      setTimeout(() => setUploadStatus(null), 4000);
    } catch (err) {
      setUploadStatus({ type: "error", message: err.message });
      setTimeout(() => setUploadStatus(null), 5000);
    }
  }, []);

  // ── Load documents ──────────────────────────────────────────────────────────
  const handleLoadDocs = useCallback(async () => {
    try {
      const docs = await getDocuments();
      setDocuments(docs.documents || []);
    } catch { setDocuments([]); }
  }, []);

  // ── Clear documents ─────────────────────────────────────────────────────────
  const handleClearDocs = useCallback(async () => {
    try {
      await clearDocuments();
      setDocuments([]);
      setUploadStatus({ type: "success", message: "All documents cleared from vector store." });
      setTimeout(() => setUploadStatus(null), 3000);
    } catch (err) {
      setUploadStatus({ type: "error", message: err.message });
    }
  }, []);

  return (
    <div className={`app-shell ${sidebarOpen ? "sidebar-open" : "sidebar-closed"}`}>
      <Sidebar
        chats={chats}
        activeChatId={activeChatId}
        onNewChat={newChat}
        onSelectChat={selectChat}
        onDeleteChat={deleteChat}
        onClearChats={clearAllChats}
        documents={documents}
        onLoadDocs={handleLoadDocs}
        onClearDocs={handleClearDocs}
        uploadStatus={uploadStatus}
        onUpload={handleUpload}
        isOpen={sidebarOpen}
      />

      <div className="app-main">
        <Header onToggleSidebar={() => setSidebarOpen((o) => !o)} sidebarOpen={sidebarOpen} />
        <ChatWindow
          messages={activeChat?.messages || []}
          loading={loading}
          onSend={handleSend}
          uploadStatus={uploadStatus}
          onUpload={handleUpload}
        />
      </div>
    </div>
  );
}