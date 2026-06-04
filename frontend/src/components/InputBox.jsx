import { useState, useRef } from "react";
import { LuSendHorizontal } from "react-icons/lu";
import { FiPaperclip } from "react-icons/fi";
import "../styles/input.css";

export default function InputBox({ onSend, disabled, onUpload }) {
  const [value, setValue] = useState("");
  const textareaRef = useRef(null);
  const fileInputRef = useRef(null);

  const handleSend = () => {
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue("");
    if (textareaRef.current) textareaRef.current.style.height = "auto";
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleInput = (e) => {
    const el = e.target;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 180) + "px";
    setValue(el.value);
  };

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file) { onUpload(file); e.target.value = ""; }
  };

  return (
    <div className="inputbox">
      <div className={`inputbox-glass ${disabled ? "inputbox-glass--disabled" : ""}`}>
        {/* Attach button */}
        <button
          className="inputbox-attach"
          onClick={() => fileInputRef.current?.click()}
          title="Upload PDF or DOCX"
          type="button"
          disabled={disabled}
        >
          <FiPaperclip />
        </button>
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx"
          style={{ display: "none" }}
          onChange={handleFileChange}
        />

        <textarea
          ref={textareaRef}
          className="inputbox-textarea"
          placeholder="Ask anything about your documents…"
          value={value}
          onChange={handleInput}
          onKeyDown={handleKeyDown}
          rows={1}
          disabled={disabled}
        />

        <button
          className={`inputbox-send ${value.trim() && !disabled ? "inputbox-send--active" : ""}`}
          onClick={handleSend}
          disabled={!value.trim() || disabled}
          title="Send"
          type="button"
        >
          <LuSendHorizontal />
        </button>
      </div>
      <p className="inputbox-hint">
        <span>📎 Attach PDF/DOCX</span>
        <span>·</span>
        <span>Shift+Enter for new line</span>
        <span>·</span>
        <span>Enter to send</span>
      </p>
    </div>
  );
}