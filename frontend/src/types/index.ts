export type Confidence = "HIGH" | "MEDIUM" | "LOW" | "NO_EVIDENCE";

export interface SourceCard {
  id: string;
  source: string;
  source_type: string;
  standard?: string | null;
  title: string;
  relevance: string;
  source_url?: string | null;
  last_verified: string;
}

export interface ChatResponse {
  answer: string;
  intent: string;
  language: "en" | "hi";
  confidence: Confidence;
  needs_clarification: boolean;
  clarifying_question?: string | null;
  sources: SourceCard[];
  disclaimer: string;
  metadata: Record<string, unknown>;
}
