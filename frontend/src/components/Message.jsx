import { RiRobot2Fill } from "react-icons/ri";
import { FiUser, FiGlobe, FiAlertTriangle } from "react-icons/fi";
import "../styles/message.css";

function formatTime(ts) {
  return new Date(ts).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function Citations({ citations }) {
  if (!citations || citations.length === 0) return null;
  return (
    <div className="msg-citations">
      <span className="citations-label">Sources:</span>
      {citations.map((c) => (
        <span key={c.index} className="citation-tag" title={c.snippet}>
          [{c.index}] {c.title || c.source}
        </span>
      ))}
    </div>
  );
}

export default function Message({ message }) {
  const isUser = message.role === "user";
  const isError = message.isError;

  return (
    <div className={`msg-row ${isUser ? "msg-row--user" : "msg-row--assistant"}`}>
      {!isUser && (
        <div className={`msg-avatar msg-avatar--bot ${isError ? "msg-avatar--error" : ""}`}>
          {isError ? <FiAlertTriangle /> : <RiRobot2Fill />}
        </div>
      )}

      <div className={`msg-bubble ${isUser ? "msg-bubble--user" : isError ? "msg-bubble--error" : "msg-bubble--assistant"}`}>
        {/* Web search badge */}
        {message.web_search_used && (
          <div className="msg-web-badge">
            <FiGlobe /> Web search used
          </div>
        )}

        <p className="msg-text">{message.content}</p>

        <Citations citations={message.citations} />

        <span className="msg-time">{formatTime(message.ts)}</span>
      </div>

      {isUser && (
        <div className="msg-avatar msg-avatar--user">
          <FiUser />
        </div>
      )}
    </div>
  );
}