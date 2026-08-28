import { Send, Sparkles } from "lucide-react";
import { useState } from "react";
import { askSmartAssist } from "../../services/api";
import type { ChatResponse } from "../../types";
import { ConfidenceBadge } from "../Confidence/ConfidenceBadge";
import { SourceCards } from "../Sources/SourceCards";

const quickPrompts = [
  "I manufacture electric kettles. Which BIS standard applies and is certification mandatory?",
  "How do I get BIS certification?",
  "Hallmark wale gold ring ko asli kaise check karu?",
  "Is certification mandatory?",
  "What is IS 383?"
];

export function ChatPanel() {
  const [query, setQuery] = useState("");
  const [language, setLanguage] = useState<"en" | "hi">("en");
  const [messages, setMessages] = useState<Array<{ role: "user" | "assistant"; text: string; response?: ChatResponse }>>([]);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");

  async function submit(nextQuery = query) {
    if (!nextQuery.trim() || loading) return;
    setError("");
    setLoading(true);
    setQuery("");
    setMessages((current) => [...current, { role: "user", text: nextQuery }]);
    const statuses = ["Understanding your request...", "Searching verified BIS information...", "Checking relevant requirements...", "Preparing sourced response..."];
    let index = 0;
    setStatus(statuses[index]);
    const timer = window.setInterval(() => setStatus(statuses[Math.min(++index, statuses.length - 1)]), 450);
    try {
      const response = await askSmartAssist(nextQuery, language);
      setMessages((current) => [...current, { role: "assistant", text: response.answer, response }]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Please try again.");
    } finally {
      window.clearInterval(timer);
      setLoading(false);
      setStatus("");
    }
  }

  return (
    <section className="assistant-shell">
      <div className="chat-column">
        <div className="chat-toolbar">
          <div>
            <h1>BIS SmartAssist</h1>
            <p>Evidence-backed AI for BIS Standards & Services</p>
          </div>
          <div className="segmented" aria-label="Language">
            <button className={language === "en" ? "selected" : ""} onClick={() => setLanguage("en")}>English</button>
            <button className={language === "hi" ? "selected" : ""} onClick={() => setLanguage("hi")}>हिंदी</button>
          </div>
        </div>
        <div className="quick-prompts">
          {quickPrompts.map((prompt) => (
            <button key={prompt} onClick={() => submit(prompt)}>{prompt}</button>
          ))}
        </div>
        <div className="messages" aria-live="polite">
          {messages.length === 0 && (
            <div className="welcome-panel">
              <Sparkles size={22} />
              <strong>Ask about Indian Standards, certification, QCO, hallmarking, or consumer BIS guidance.</strong>
            </div>
          )}
          {messages.map((message, index) => (
            <article key={`${message.role}-${index}`} className={`message ${message.role}`}>
              <p>{message.text}</p>
              {message.response && (
                <>
                  <div className="response-meta">
                    <ConfidenceBadge confidence={message.response.confidence} />
                    <span>{message.response.intent}</span>
                  </div>
                  {message.response.clarifying_question && <p className="clarify">{message.response.clarifying_question}</p>}
                  <SourceCards sources={message.response.sources} />
                  <small>{message.response.disclaimer}</small>
                </>
              )}
            </article>
          ))}
          {loading && <div className="loading">{status}</div>}
          {error && <div className="error">{error}</div>}
        </div>
        <form className="composer" onSubmit={(event) => { event.preventDefault(); submit(); }}>
          <label htmlFor="query">Ask BIS SmartAssist</label>
          <textarea id="query" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Describe a product or ask a BIS question..." />
          <button type="submit" disabled={loading || !query.trim()}><Send size={18} /> Send</button>
        </form>
      </div>
    </section>
  );
}
