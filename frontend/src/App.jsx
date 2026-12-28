import { useState, useEffect, useRef, useCallback } from "react";
import "./App.css";

export default function App() {
  const [threadId, setThreadId] = useState(null);
  const [conversations, setConversations] = useState([]);
  const [history, setHistory] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [sidebarError, setSidebarError] = useState("");

  const bottomRef = useRef(null);

  const loadConversations = useCallback(async () => {
    try {
      setSidebarError("");

      const response = await fetch("/api/conversations");

      if (!response.ok) {
        throw new Error("Failed to load conversations");
      }

      setConversations(await response.json());
    } catch (err) {
      setSidebarError(err.message);
    }
  }, []);

  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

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
      let activeThreadId = threadId;

      if (!activeThreadId) {
        const response = await fetch("/api/conversations", {
          method: "POST",
        });

        if (!response.ok) {
          throw new Error("Failed to create conversation");
        }

        const conversation = await response.json();

        activeThreadId = conversation.id;
        setThreadId(activeThreadId);
      }

      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          thread_id: activeThreadId,
          message: content,
        }),
      });

      if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
      }

      const data = await response.json();

      setHistory([
        ...messages,
        { role: "assistant", content: data.answer },
      ]);

      await loadConversations();
    } catch (err) {
      setError(err.message);
      setHistory(history);
      setInput(content);
    } finally {
      setLoading(false);
    }
  }

  async function openConversation(id) {
    if (loading) return;

    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        `/api/conversations/${id}/messages`
      );

      if (!response.ok) {
        throw new Error("Failed to load messages");
      }

      const messages = await response.json();

      setThreadId(id);
      setHistory(messages);
      setInput("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function newChat() {
    setThreadId(null);
    setHistory([]);
    setInput("");
    setError("");
  }

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <button
          className="new-chat"
          onClick={newChat}
          disabled={loading}
        >
          + New chat
        </button>

        <h3>Chats</h3>

        <nav className="conversation-list" aria-label="Conversations">
          {conversations.map((conversation) => (
            <button
              key={conversation.id}
              className={`conversation-item ${
                threadId === conversation.id ? "active" : ""
              }`}
              onClick={() => openConversation(conversation.id)}
              disabled={loading}
              aria-current={
                threadId === conversation.id ? "page" : undefined
              }
            >
              {conversation.title}
            </button>
          ))}
        </nav>

        {sidebarError && (
          <p className="error">{sidebarError}</p>
        )}
      </aside>

      <main className="chat">
        <header className="header">
          <h2>Gatuvid</h2>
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
              key={message.id ? `db-${message.id}` : `local-${index}`}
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
            <div className="thinking">Loading...</div>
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
              disabled={loading}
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
    </div>
  );
}