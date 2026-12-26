import { useState, useEffect, useRef } from "react";
import "./App.css";

export default function App() {
  const [history, setHistory] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [history, loading, error]);

  async function sendMessage(e) {
    e.preventDefault();

    const content = input.trim();

    if (!content || loading) return;

    const messages = [
      ...history,
      { role: "user", content },
    ];

    setHistory(messages);
    setInput("");
    setLoading(true);
    setError("");

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ history: messages }),
      });

      if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
      }

      const data = await response.json();

      setHistory([
        ...messages,
        { role: "assistant", content: data.answer },
      ]);
    } catch (err) {
      setError(err.message);
      setHistory(history);
      setInput(content);
    } finally {
      setLoading(false);
    }
  }

  function newChat() {
    setHistory([]);
    setInput("");
    setError("");
  }

  return (
    <main className="chat">
      <header className="header">
        <h2>Gatuvid</h2>

        <button
          className="new-chat"
          onClick={newChat}
          disabled={loading}
        >
          + New chat
        </button>
      </header>

      <section className="messages" aria-live="polite">
        {history.length === 0 && (
          <div className="welcome">
            <h1>How can I help you?</h1>
            <p>Ask anything to get started.</p>
          </div>
        )}

        {history.map((message, index) => (
          <div
            key={index}
            className={`message ${message.role}`}
          >
            {message.role === "assistant" && (
              <span className="assistant-name">
                Gatuvid
              </span>
            )}

            <div>{message.content}</div>
          </div>
        ))}

        {loading && (
          <div className="thinking">Thinking...</div>
        )}

        {error && (
          <p className="error">{error}</p>
        )}

        <div ref={bottomRef} />
      </section>

      <footer className="composer">
        <form onSubmit={sendMessage}>
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask anything..."
            aria-label="Your message"
          />

          <button
            className="send-button"
            disabled={loading || !input.trim()}
            aria-label="Send message"
          >
            ↑
          </button>
        </form>

        <p className="disclaimer">
          Gatuvid can make mistakes. Verify important information.
        </p>
      </footer>
    </main>
  );
}