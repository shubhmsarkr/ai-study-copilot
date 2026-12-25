import { useEffect, useRef, useState } from "react";
import { Bot, Loader2, RotateCcw, Send, User } from "lucide-react";
import { sendChatMessage } from "./api/client";
import "./App.css";

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [interactionId, setInteractionId] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  async function handleSubmit(e) {
     e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || isLoading) return;

    setMessages((prev) => [...prev, { role: "user", content: trimmed }]);
    setInput("");
    setError("");
    setIsLoading(true);

    try {
      const data = await sendChatMessage(trimmed, interactionId);
      setInteractionId(data.interaction_id);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.reply },
      ]);
    } catch (err) {
      const detail =
        err.response?.data?.detail ||
        "Could not reach the backend. Confirm FastAPI is running on port 8000.";
      setError(detail);
    } finally {
      setIsLoading(false);
    }
  }

  function handleNewChat() {
    setMessages([]);
    setInteractionId(null);
    setError("");
    setInput("");
  }

  return (
    <div className="app-shell">
      <header className="chat-header">
        <div className="brand">
          <Bot size={20} />
          <span>AI Study &amp; Code Copilot</span>
        </div>
        <button type="button" className="new-chat-btn" onClick={handleNewChat}>
          <RotateCcw size={15} />
          New Chat
        </button>
      </header>

      <main className="messages">
        {messages.length === 0 && (
          <div className="empty-state">
            Ask a coding question or paste a snippet to start studying.
          </div>
        )}

        {messages.map((msg, index) => (
          <div key={index} className={`message-row ${msg.role}`}>
            <div className="avatar">
              {msg.role === "user" ? <User size={16} /> : <Bot size={16} />}
            </div>
            <div className="bubble">{msg.content}</div>
          </div>
        ))}

        {isLoading && (
          <div className="message-row assistant">
            <div className="avatar">
              <Loader2 size={16} className="spin" />
            </div>
            <div className="bubble">Thinking...</div>
          </div>
        )}

        <div ref={bottomRef} />
      </main>

      {error && <div className="error-banner">{error}</div>}

      <form className="input-form" onSubmit={handleSubmit}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about Java, Python, algorithms..."
          disabled={isLoading}
        />
        <button type="submit" disabled={isLoading || !input.trim()} aria-label="Send">
          <Send size={18} />
        </button>
      </form>
    </div>
  );
}

export default App;