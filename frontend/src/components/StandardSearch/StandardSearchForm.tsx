import { Search } from "lucide-react";
import type React from "react";
import { useState } from "react";
import { searchStandard } from "../../services/api";
import type { ChatResponse } from "../../types";
import { ConfidenceBadge } from "../Confidence/ConfidenceBadge";
import { SourceCards } from "../Sources/SourceCards";

export function StandardSearchForm() {
  const [form, setForm] = useState({ product_name: "", product_description: "", material: "", application: "", intended_use: "" });
  const [language, setLanguage] = useState<"en" | "hi">("en");
  const [result, setResult] = useState<ChatResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (!form.product_description.trim()) return;
    setLoading(true);
    setError("");
    try {
      setResult(await searchStandard({ ...form, language }));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="form-layout">
      <form className="product-form" onSubmit={submit}>
        <div className="form-head">
          <h1>Find Applicable Standards</h1>
          <div className="segmented">
            <button type="button" className={language === "en" ? "selected" : ""} onClick={() => setLanguage("en")}>English</button>
            <button type="button" className={language === "hi" ? "selected" : ""} onClick={() => setLanguage("hi")}>हिंदी</button>
          </div>
        </div>
        <label>Product name<input value={form.product_name} onChange={(e) => setForm({ ...form, product_name: e.target.value })} /></label>
        <label>What product do you manufacture/use?<textarea required value={form.product_description} onChange={(e) => setForm({ ...form, product_description: e.target.value })} /></label>
        <div className="three-fields">
          <label>Material<input value={form.material} onChange={(e) => setForm({ ...form, material: e.target.value })} /></label>
          <label>Application<input value={form.application} onChange={(e) => setForm({ ...form, application: e.target.value })} /></label>
          <label>Intended use<input value={form.intended_use} onChange={(e) => setForm({ ...form, intended_use: e.target.value })} /></label>
        </div>
        <button className="primary-action" disabled={loading}><Search size={18} /> {loading ? "Searching..." : "Find Applicable Standards"}</button>
      </form>
      <aside className="result-pane">
        {error && <div className="error">{error}</div>}
        {result ? (
          <>
            <div className="response-meta">
              <ConfidenceBadge confidence={result.confidence} />
              <span>{result.intent}</span>
            </div>
            <p className="answer-text">{result.answer}</p>
            <SourceCards sources={result.sources} />
          </>
        ) : (
          <div className="empty-state">Results will show potential standards, scope, QCO status, source, and last verified date.</div>
        )}
      </aside>
    </section>
  );
}
