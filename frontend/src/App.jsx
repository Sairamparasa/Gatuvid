import { useState, useEffect, useRef, useCallback } from "react";
import "./App.css";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";

const markdownComponents = {
  img: ({ alt }) => alt || null,
  table: ({ children }) => <div className="table-scroll"><table>{children}</table></div>,
};


const DEFAULT_MODE = "knowledge";


function CitationSources({ citations }) {
  if (!Array.isArray(citations) || citations.length === 0) {
    return null;
  }

  return (
    <div className="citation-sources">
      <h4>Sources</h4>

      {citations.map((citation) => (
        <div
          key={citation.citation_id}
          className="citation-card"
        >
          <span className="citation-id">
            [{citation.citation_id}]
          </span>

          <div className="citation-details">
            <div className="citation-document">
              {citation.source_path}
            </div>

            {citation.section && (
              <div className="citation-section">
                {citation.section}
              </div>
            )}

            {citation.page_number != null && (
              <div className="citation-page">
                Page {citation.page_number}
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}


export default function App() {
  const [threadId, setThreadId] = useState(null);
  const [mode, setMode] = useState(DEFAULT_MODE);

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
      {
        role: "user",
        content,
        citations: [],
      },
    ];

    setHistory(messages);
    setInput("");
    setLoading(true);
    setError("");

    try {
      let activeThreadId = threadId;

      // Create a conversation with the selected mode
      if (!activeThreadId) {
        const response = await fetch("/api/conversations", {
          method: "POST",

          headers: {
            "Content-Type": "application/json",
          },

          body: JSON.stringify({
            mode,
          }),
        });

        if (!response.ok) {
          throw new Error("Failed to create conversation");
        }

        const conversation = await response.json();

        activeThreadId = conversation.id;

        setThreadId(activeThreadId);
        setMode(conversation.mode);

        setConversations((previous) => [
          conversation,
          ...previous.filter(
            (item) => item.id !== conversation.id
          ),
        ]);
      }


      // The backend determines the mode using thread_id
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
        const data = await response.json().catch(() => null);

        throw new Error(
          typeof data?.detail === "string"
            ? data.detail
            : `Request failed: ${response.status}`
        );
      }


      const data = await response.json();

      setHistory([
        ...messages,
        {
          role: "assistant",
          content: data.answer,
          citations: data.citations ?? [],
        },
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


  async function openConversation(conversation) {
    if (loading) return;

    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        `/api/conversations/${conversation.id}/messages`
      );

      if (!response.ok) {
        throw new Error("Failed to load messages");
      }

      const messages = await response.json();

      setThreadId(conversation.id);
      setMode(conversation.mode);
      setHistory(messages);
      setInput("");

    } catch (err) {
      setError(err.message);

    } finally {
      setLoading(false);
    }
  }


  function newChat() {
    if (loading) return;

    setThreadId(null);
    setMode(DEFAULT_MODE);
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

        <nav
          className="conversation-list"
          aria-label="Conversations"
        >
          {conversations.map((conversation) => (
            <button
              key={conversation.id}

              className={`conversation-item ${
                threadId === conversation.id
                  ? "active"
                  : ""
              }`}

              onClick={() => openConversation(conversation)}
              disabled={loading}

              aria-current={
                threadId === conversation.id
                  ? "page"
                  : undefined
              }
            >
              <span>{conversation.title}</span>

              <span className="conversation-mode">
                {conversation.mode === "knowledge"
                  ? "Knowledge"
                  : "General"}
              </span>
            </button>
          ))}
        </nav>

        {sidebarError && (
          <p className="error">
            {sidebarError}
          </p>
        )}

      </aside>


      <main className="chat">

        <header className="header">
          <h2>Gatuvid</h2>

          <div className="mode-control">

            <label htmlFor="chat-mode">
              Mode
            </label>

            <select
              id="chat-mode"
              className="mode-selector"
              value={mode}
              onChange={(e) => setMode(e.target.value)}
              disabled={loading || threadId !== null}
            >
              <option value="knowledge">
                Knowledge
              </option>

              <option value="general">
                General
              </option>
            </select>

          </div>
        </header>


        <section
          className="messages"
          aria-live="polite"
        >

          {history.length === 0 && (
            <div className="welcome">
              <h1>How can I help you?</h1>

              <p>
                {mode === "knowledge"
                  ? "Ask questions about your company knowledge base."
                  : "Ask anything to get started."}
              </p>
            </div>
          )}


          {history.map((message, index) => (
            <div
              key={
                message.id
                  ? `db-${message.id}`
                  : `local-${index}`
              }

              className={`message ${message.role}`}
            >

              {message.role === "assistant" && (
                <span className="assistant-name">
                  Gatuvid
                </span>
              )}

              <div className="message-content">
                {message.role === "assistant" ? (
                  <Markdown remarkPlugins={[remarkGfm]} components={markdownComponents} skipHtml>
                    {message.content}
                  </Markdown>
                ) : message.content}
              </div>

              {message.role === "assistant" && (
                <CitationSources
                  citations={message.citations}
                />
              )}

            </div>
          ))}


          {loading && (
            <div
              className="thinking"
              role="status"
            >
              Loading...
            </div>
          )}

          {error && (
            <p className="error" role="alert">
              {error}
            </p>
          )}

          <div ref={bottomRef} />

        </section>


        <footer className="composer">

          <form onSubmit={sendMessage}>

            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}

              placeholder={
                mode === "knowledge"
                  ? "Ask your knowledge base..."
                  : "Ask anything..."
              }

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
            Gatuvid can make mistakes.
            Verify important information.
          </p>

        </footer>

      </main>

    </div>
  );
}
