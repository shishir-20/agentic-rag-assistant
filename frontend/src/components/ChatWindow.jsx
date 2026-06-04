import { useEffect, useRef } from "react";
import Message from "./Message";
import InputBox from "./InputBox";
import Loader from "./Loader";
import { RiRobot2Fill } from "react-icons/ri";
import "../styles/chat.css";

const HINTS = [
  "What is Article 32?",
  "Explain Fundamental Rights",
  "Compare Article 21 and 32",
  "What are Directive Principles?",
  "Summarise the key clauses",
  "What did I ask earlier?",
];

export default function ChatWindow({ messages, loading, onSend, uploadStatus, onUpload }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  return (
    <div className="chat-window">
      <div className="chat-messages">
        {messages.length === 0 && !loading && (
          <div className="chat-empty">
            <div className="chat-empty-icon"><RiRobot2Fill /></div>
            <h2 className="chat-empty-title">How can I help you today?</h2>
            <p className="chat-empty-sub">
              Ask questions about your documents, legal articles, or upload a PDF to get started.
            </p>
            <div className="chat-empty-chips">
              {HINTS.map((hint) => (
                <button key={hint} className="chip" onClick={() => onSend(hint)}>
                  {hint}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <Message key={i} message={msg} />
        ))}

        {loading && <Loader />}
        <div ref={bottomRef} />
      </div>

      <div className="chat-input-area">
        <InputBox onSend={onSend} disabled={loading} onUpload={onUpload} />
      </div>
    </div>
  );
}