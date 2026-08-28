import { ExternalLink } from "lucide-react";
import type { SourceCard } from "../../types";

export function SourceCards({ sources }: { sources: SourceCard[] }) {
  if (!sources.length) return <div className="empty-evidence">No source cards available for this response.</div>;
  return (
    <section className="source-grid" aria-label="Evidence sources">
      {sources.map((source) => (
        <article className="source-card" key={source.id}>
          <div className="source-card-header">
            <span>{source.source_type.toUpperCase()}</span>
            <strong>{source.standard || "BIS source"}</strong>
          </div>
          <h3>{source.title}</h3>
          <dl>
            <dt>Source</dt>
            <dd>{source.source}</dd>
            <dt>Relevance</dt>
            <dd>{source.relevance}</dd>
            <dt>Last verified</dt>
            <dd>{source.last_verified}</dd>
          </dl>
          {source.source_url && (
            <a className="source-link" href={source.source_url} target="_blank" rel="noreferrer">
              <ExternalLink size={16} /> Open Official Source
            </a>
          )}
        </article>
      ))}
    </section>
  );
}
