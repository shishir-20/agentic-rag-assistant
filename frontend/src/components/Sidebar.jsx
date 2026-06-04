import { useRef, useState, useEffect } from "react";
import { RiRobot2Fill } from "react-icons/ri";
import { HiOutlinePencilSquare } from "react-icons/hi2";
import { FiTrash2, FiMessageSquare, FiUploadCloud, FiFileText, FiChevronDown, FiChevronUp, FiX } from "react-icons/fi";
import { TbDatabaseX } from "react-icons/tb";
import "../styles/sidebar.css";

export default function Sidebar({
  chats, activeChatId, onNewChat, onSelectChat, onDeleteChat, onClearChats,
  documents, onLoadDocs, onClearDocs, uploadStatus, onUpload, isOpen
}) {
  const fileInputRef = useRef(null);
  const [docsExpanded, setDocsExpanded] = useState(false);
  const [dragOver, setDragOver] = useState(false);

  useEffect(() => {
    if (docsExpanded) onLoadDocs();
  }, [docsExpanded]);

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file) { onUpload(file); e.target.value = ""; }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files?.[0];
    if (file) onUpload(file);
  };

  return (
    <aside className={`sidebar ${isOpen ? "sidebar--open" : "sidebar--closed"}`}>
      {/* Logo */}
      <div className="sidebar-logo">
        <div className="sidebar-logo-icon"><RiRobot2Fill /></div>
        <span className="sidebar-logo-text">Agentic RAG</span>
      </div>

      {/* New Chat */}
      <button className="sidebar-new-btn" onClick={onNewChat}>
        <HiOutlinePencilSquare className="sidebar-new-icon" />
        New Chat
      </button>

      {/* PDF Upload Zone */}
      <div className="sidebar-section-label">Upload Document</div>
      <div
        className={`upload-zone ${dragOver ? "upload-zone--drag" : ""} ${uploadStatus?.type === "loading" ? "upload-zone--loading" : ""}`}
        onClick={() => fileInputRef.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx"
          style={{ display: "none" }}
          onChange={handleFileChange}
        />
        <FiUploadCloud className="upload-zone-icon" />
        <span className="upload-zone-text">
          {uploadStatus?.type === "loading"
            ? uploadStatus.message
            : "Drop PDF / DOCX or click"}
        </span>
      </div>

      {/* Upload status */}
      {uploadStatus && uploadStatus.type !== "loading" && (
        <div className={`upload-status upload-status--${uploadStatus.type}`}>
          {uploadStatus.message}
        </div>
      )}

      {/* Ingested Documents */}
      <button className="sidebar-section-toggle" onClick={() => setDocsExpanded((v) => !v)}>
        <FiFileText />
        <span>Ingested Documents</span>
        {docsExpanded ? <FiChevronUp className="toggle-arrow" /> : <FiChevronDown className="toggle-arrow" />}
      </button>

      {docsExpanded && (
        <div className="docs-list">
          {documents.length === 0 ? (
            <p className="docs-empty">No documents ingested yet.</p>
          ) : (
            <>
              {documents.map((doc, i) => (
                <div key={i} className="doc-item">
                  <FiFileText className="doc-item-icon" />
                  <div className="doc-item-info">
                    <span className="doc-item-name">{doc.title}</span>
                    <span className="doc-item-chunks">{doc.chunks} chunks</span>
                  </div>
                </div>
              ))}
              <button className="docs-clear-btn" onClick={onClearDocs}>
                <TbDatabaseX /> Clear vector store
              </button>
            </>
          )}
        </div>
      )}

      {/* Chat History */}
      <div className="sidebar-section-label" style={{ marginTop: 12 }}>Recent Chats</div>
      <nav className="sidebar-history">
        {chats.map((chat) => (
          <div
            key={chat.id}
            className={`sidebar-chat-card ${chat.id === activeChatId ? "active" : ""}`}
            onClick={() => onSelectChat(chat.id)}
          >
            <FiMessageSquare className="sidebar-chat-icon" />
            <span className="sidebar-chat-title">{chat.title}</span>
            <button
              className="sidebar-chat-delete"
              onClick={(e) => { e.stopPropagation(); onDeleteChat(chat.id); }}
              title="Delete chat"
            >
              <FiX />
            </button>
          </div>
        ))}
      </nav>

      {/* Footer */}
      <div className="sidebar-footer">
        <button className="sidebar-clear-btn" onClick={onClearChats}>
          <FiTrash2 /> Clear All Chats
        </button>
      </div>
    </aside>
  );
}